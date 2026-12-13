#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

from translation_fidelity_orchestration_lib import (
    AuditValidationError,
    validate_paired_audit_package,
)

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def candidate_records(path: Path) -> list[str]:
    return [line for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def strip_presentation_markers(line: str) -> tuple[str, list[str]]:
    value = line
    markers: list[str] = []
    heading = re.match(r"^#{2,3} (.*)$", value)
    if heading:
        value = heading.group(1)
        markers.append("h2_h3_headings")
    else:
        quote = re.match(r"^> (.*)$", value)
        if quote:
            value = quote.group(1)
            markers.append("blockquote")
        else:
            item = re.match(r"^(?:[-+*]|\d+[.)]) (.*)$", value)
            if item:
                value = item.group(1)
                markers.append("standard_markdown_lists")
    for marker in ("**", "__", "*", "_"):
        if value.startswith(marker) and value.endswith(marker) and len(value) > 2 * len(marker):
            value = value[len(marker):-len(marker)]
            markers.append("whole_record_emphasis")
            break
    return value, markers


def paths_alias(left: Path, right: Path) -> bool:
    """Detect lexical equality and existing aliases, including hardlinks."""
    if left == right:
        return True
    try:
        return left.exists() and right.exists() and os.path.samefile(left, right)
    except OSError:
        return False


PROJECT_ROOT = Path(__file__).resolve(strict=True).parents[1]


def absolute_output_path(path: Path, label: str) -> Path:
    """Return a lexical absolute path confined to this project, without following symlinks."""
    path = Path(path)
    if ".." in path.parts:
        raise ValueError(f"{label}_PARENT_TRAVERSAL_NOT_ALLOWED")
    absolute = path if path.is_absolute() else Path.cwd() / path
    # abspath normalizes lexical '.' components but does not resolve symlinks.
    absolute = Path(os.path.abspath(absolute))
    try:
        absolute.relative_to(PROJECT_ROOT)
    except ValueError as exc:
        raise ValueError(f"{label}_OUTSIDE_PROJECT_ROOT") from exc
    return absolute


def prepare_output_paths(
    report_arg: Path,
    manifest_arg: Path,
    input_paths: list[Path],
) -> tuple[Path, Path]:
    report_path = absolute_output_path(report_arg, "OUTPUT_REPORT")
    manifest_path = absolute_output_path(manifest_arg, "OUTPUT_MANIFEST")
    for label, output_path in (("OUTPUT_REPORT", report_path), ("OUTPUT_MANIFEST", manifest_path)):
        if output_path.is_symlink():
            raise ValueError(f"{label}_SYMLINK_NOT_ALLOWED")
        for input_path in input_paths:
            if paths_alias(output_path, input_path):
                raise ValueError(f"{label}_ALIASES_INPUT: {input_path}")
        if output_path.exists():
            raise ValueError(f"{label}_ALREADY_EXISTS")
    if paths_alias(report_path, manifest_path):
        raise ValueError("manifest/report outputs must be distinct from each other and all inputs")
    return report_path, manifest_path


def require_output_dirfd_safety() -> None:
    """Fail closed unless descriptor-relative no-follow output is supported."""
    required_flags = ("O_DIRECTORY", "O_NOFOLLOW", "O_EXCL")
    if any(not hasattr(os, name) for name in required_flags):
        raise OSError("OUTPUT_DIRFD_NOFOLLOW_UNSUPPORTED")
    if os.open not in os.supports_dir_fd or os.mkdir not in os.supports_dir_fd:
        raise OSError("OUTPUT_DIRFD_NOFOLLOW_UNSUPPORTED")


def close_descriptors(*descriptors: int) -> None:
    """Attempt every close, then surface the first close failure."""
    errors = []
    for descriptor in descriptors:
        try:
            os.close(descriptor)
        except BaseException as error:
            errors.append(error)
    if errors:
        first_error = errors[0]
        for secondary_error in errors[1:]:
            if hasattr(first_error, "add_note"):
                first_error.add_note(f"Additional descriptor close failure: {secondary_error!r}")
        raise first_error


def open_output_directory(path: Path) -> int:
    """Open/create an absolute directory component-by-component without symlinks."""
    require_output_dirfd_safety()
    if not path.is_absolute() or ".." in path.parts:
        raise OSError("OUTPUT_DIRECTORY_PATH_INVALID")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor or "/", flags)
    try:
        for component in path.parts[1:]:
            try:
                child = os.open(component, flags, dir_fd=descriptor)
            except FileNotFoundError:
                try:
                    os.mkdir(component, dir_fd=descriptor)
                except FileExistsError:
                    pass
                child = os.open(component, flags, dir_fd=descriptor)
            previous = descriptor
            descriptor = child
            os.close(previous)
        return descriptor
    except BaseException as error:
        try:
            close_descriptors(descriptor)
        except BaseException as cleanup_error:
            raise error from cleanup_error
        raise


def write_new_at(directory_fd: int, name: str, data: bytes) -> None:
    """Create one new output leaf exclusively; never unlink a partial/replaced entry."""
    if not name or name in (".", "..") or "/" in name:
        raise OSError("OUTPUT_FILENAME_INVALID")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    descriptor = os.open(name, flags, 0o666, dir_fd=directory_fd)
    write_error = None
    try:
        remaining = memoryview(data)
        while remaining:
            written = os.write(descriptor, remaining)
            if written <= 0:
                raise OSError("OUTPUT_WRITE_MADE_NO_PROGRESS")
            remaining = remaining[written:]
        os.fsync(descriptor)
    except BaseException as error:
        write_error = error
        raise
    finally:
        try:
            os.close(descriptor)
        except OSError as close_error:
            if write_error is None:
                raise
            raise write_error from close_error
    os.fsync(directory_fd)


def write_output_pair(
    report_path: Path,
    report_bytes: bytes,
    manifest_path: Path,
    manifest_bytes: bytes,
) -> None:
    """Pin both parent directories before creating either output leaf."""
    descriptors: list[int] = []
    try:
        report_fd = open_output_directory(report_path.parent)
        descriptors.append(report_fd)
        manifest_fd = open_output_directory(manifest_path.parent)
        descriptors.append(manifest_fd)
        write_new_at(report_fd, report_path.name, report_bytes)
        write_new_at(manifest_fd, manifest_path.name, manifest_bytes)
    except BaseException as error:
        try:
            close_descriptors(*descriptors)
        except BaseException as cleanup_error:
            raise error from cleanup_error
        raise
    else:
        close_descriptors(*descriptors)


def build_manifest(
    *,
    content_type: str,
    candidate: Path,
    artifact: Path,
    paired_package_path: Path,
    report_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], bytes]:
    profile = {"share": "share_article", "sermon": "sermon"}[content_type]
    candidate = candidate.resolve(strict=True)
    artifact = artifact.resolve(strict=True)
    paired_package_path = paired_package_path.resolve(strict=True)
    if not report_path.is_absolute():
        raise ValueError("report output path must be absolute and lexical")

    if len({candidate, artifact, paired_package_path}) != 3:
        raise ValueError("candidate, presentation artifact and paired package must be distinct files")

    package = read_json(paired_package_path)
    validate_paired_audit_package(package, verify_current_files=True)

    candidate_identity = package.get("candidate")
    if not isinstance(candidate_identity, dict):
        raise ValueError("paired package candidate identity missing")
    paired_candidate_path = Path(str(candidate_identity.get("path", ""))).resolve(strict=True)
    candidate_sha = sha256(candidate)
    if paired_candidate_path != candidate or candidate_identity.get("sha256") != candidate_sha:
        raise ValueError("paired package candidate path/SHA does not match --candidate")

    records = package.get("records")
    if not isinstance(records, list):
        raise ValueError("paired package records missing")
    paired_candidate_records = [record.get("candidate_text") for record in records]
    if any(not isinstance(record_text, str) for record_text in paired_candidate_records):
        raise ValueError("paired package candidate records must contain text")
    record_line_counts = [
        sum(1 for line in record_text.splitlines() if line.strip())
        for record_text in paired_candidate_records
    ]
    if any(line_count == 0 for line_count in record_line_counts):
        raise ValueError("paired package candidate records must contain at least one non-empty line each")
    paired_candidate_lines = [
        line
        for record_text in paired_candidate_records
        for line in record_text.splitlines()
        if line.strip()
    ]
    actual_candidate_records = candidate_records(candidate)
    if paired_candidate_lines != actual_candidate_records:
        raise ValueError("paired package candidate record lines do not exactly match candidate non-empty lines")

    expected = actual_candidate_records
    restored: list[str] = []
    used_transformations: set[str] = set()
    forbidden: list[dict[str, Any]] = []
    first_mismatch: dict[str, Any] | None = None
    counts = {"heading": 0, "paragraph": 0, "list_item": 0, "blockquote": 0, "emphasis": 0}

    blank_boundary_used = False
    artifact_lines = artifact.read_text(encoding="utf-8-sig").splitlines()
    for line_number, raw in enumerate(artifact_lines, start=1):
        if raw == "":
            blank_boundary_used = True
            if line_number == 1 or line_number == len(artifact_lines):
                forbidden.append({"line": line_number, "reason": "leading_or_trailing_blank_line"})
            continue
        if not raw.strip():
            forbidden.append({"line": line_number, "reason": "whitespace_only_line"})
            continue
        if raw.lstrip().startswith("```"):
            forbidden.append({"line": line_number, "reason": "code_fence_not_allowed"})
            continue
        normalized, markers = strip_presentation_markers(raw)
        expected_record = expected[len(restored)] if len(restored) < len(expected) else None
        if raw == expected_record:
            restored.append(raw)
            counts["paragraph"] += 1
            continue
        if normalized == expected_record and markers:
            restored.append(normalized)
            used_transformations.update(markers)
            kind = "heading" if "h2_h3_headings" in markers else (
                "blockquote" if "blockquote" in markers else (
                    "list_item" if "standard_markdown_lists" in markers else "emphasis"
                )
            )
            counts[kind] += 1
            continue
        if first_mismatch is None:
            first_mismatch = {
                "line": line_number,
                "record": len(restored) + 1,
                "candidate": expected_record,
                "presentation": raw,
            }
        restored.append(normalized)

    if first_mismatch is None and len(restored) != len(expected):
        first_mismatch = {
            "record": min(len(restored), len(expected)) + 1,
            "candidate": expected[len(restored)] if len(restored) < len(expected) else None,
            "presentation": None,
        }

    if blank_boundary_used:
        used_transformations.add("blank_line_boundaries")
    identity_pass = restored == expected and not forbidden and first_mismatch is None
    restored_record_count = 0
    restored_line_cursor = 0
    for record_line_count in record_line_counts:
        record_end = restored_line_cursor + record_line_count
        if (
            record_line_count > 0
            and len(restored) >= record_end
            and restored[restored_line_cursor:record_end] == expected[restored_line_cursor:record_end]
        ):
            restored_record_count += 1
            restored_line_cursor = record_end
        else:
            break
    record_ids = [f"r-{record['record_id']:03d}" for record in records]
    record_identity = {
        "record_count": len(record_ids),
        "record_ids": record_ids,
        "record_order_sha256": canonical_sha256(record_ids),
        "pair_set_sha256": package["pair_set_sha256"],
    }

    report = {
        "validator": "content-presentation-validator",
        "version": "1.0.0",
        "content_type": content_type,
        "profile": profile,
        "status": "PASS" if identity_pass else "FAIL",
        "presentation_status": "mechanically_verified" if identity_pass else "failed",
        "text_identity_status": "exact_record_order_preserved" if identity_pass else "mismatch",
        "candidate": {"path": str(candidate), "sha256": candidate_sha},
        "artifact": {"path": str(artifact), "sha256": sha256(artifact)},
        "paired_package": {
            "path": str(paired_package_path),
            "sha256": sha256(paired_package_path),
            "audit_id": package.get("audit_id"),
            "pair_set_sha256": package["pair_set_sha256"],
        },
        "record_identity": record_identity,
        "restored_record_count": restored_record_count,
        "restored_line_count": len(restored),
        "allowed_transformations_used": sorted(used_transformations),
        "counts": counts,
        "forbidden_constructs": forbidden,
        "first_mismatch": first_mismatch,
    }

    report_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    report_sha = hashlib.sha256(report_bytes).hexdigest()
    manifest = {
        "interface": "content-presentation",
        "version": "1.0",
        "content_type": content_type,
        "profile": profile,
        "candidate": {"path": str(candidate), "sha256": candidate_sha},
        "artifact": {"path": str(artifact), "sha256": sha256(artifact)},
        "record_identity": record_identity,
        "presentation_status": "mechanically_verified" if identity_pass else "failed",
        "text_identity_status": "exact_record_order_preserved" if identity_pass else "mismatch",
        "allowed_transformations": sorted(used_transformations),
        "validator": {
            "name": "content-presentation-validator",
            "version": "1.0.0",
            "executed_at": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
            "report_path": str(report_path),
            "report_sha256": report_sha,
        },
    }
    return manifest, report, report_bytes


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate share/sermon presentation identity against a frozen paired fidelity package.")
    parser.add_argument("--content-type", choices=("share", "sermon"), required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--paired-package", type=Path, required=True)
    parser.add_argument("--output-manifest", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    try:
        input_paths = [
            args.candidate.resolve(strict=True),
            args.artifact.resolve(strict=True),
            args.paired_package.resolve(strict=True),
        ]
        report_path, manifest_path = prepare_output_paths(args.report, args.output_manifest, input_paths)
        manifest, report, report_bytes = build_manifest(
            content_type=args.content_type,
            candidate=args.candidate,
            artifact=args.artifact,
            paired_package_path=args.paired_package,
            report_path=report_path,
        )
        manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        write_output_pair(report_path, report_bytes, manifest_path, manifest_bytes)
    except (OSError, ValueError, KeyError, AuditValidationError) as exc:
        raise SystemExit(f"CONTENT_PRESENTATION_IDENTITY_FAIL: {exc}") from exc
    print(json.dumps({"manifest": str(manifest_path), "report": str(report_path), "status": report["status"], "record_count": report["record_identity"]["record_count"]}, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
