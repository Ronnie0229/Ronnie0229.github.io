from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_publication_package_v13 import (
    canonical_digest,
    schema_definition_errors,
    validate_schema_node,
    validate_v13,
)


ROOT = Path(__file__).resolve().parents[2]
PACKAGE_SCHEMA = ROOT / "contracts/website-publication-package-v1.3.schema.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PublicationPackageV13ConsumerValidationTests(unittest.TestCase):
    def build_fixture(self, root: Path, content_type: str = "share", body: str | None = None) -> tuple[Path, dict]:
        body = body if body is not None else "## Article heading\n\nA complete article paragraph with sufficient content.\n\n- First item\n- Second item\n\n> A quotation.\n"
        candidate = root / "official-chinese.txt"
        candidate.write_text("第一条正文。\n第二条正文。\n", encoding="utf-8")
        english = root / "english-source.txt"
        english.write_text("Source record one.\nSource record two.\n", encoding="utf-8")
        artifact = root / "presentation.md"
        artifact.write_text(body, encoding="utf-8")
        prepublish = root / "2026-11-17-sample-article.md"
        person_key = "author" if content_type == "share" else "author"
        category = "灵命成长" if content_type == "share" else "教会讲道"
        source = "data/raw/分享/sample.txt" if content_type == "share" else "data/raw/教会讲道/sample-sermon"
        frontmatter = (
            "---\n"
            'articleId: ""\n'
            'title: "测试文章标题"\n'
            'description: "这是一段用于验证的完整文章摘要，清楚说明文章的主要内容与重点。"\n'
            "date: 2026-11-17\n"
            'tags: ["恩典", "信心"]\n'
            f'category: "{category}"\n'
            'scripture: ""\n'
            f'author: "{ "Ronnie" if content_type == "share" else "Patrick" }"\n'
            'metadataStatus: "confirmed"\n'
            "reviewed: false\n"
            f'source: "{source}"\n'
            f'contentType: "{content_type}"\n'
            "---\n\n"
        )
        prepublish.write_text(frontmatter + body, encoding="utf-8")

        ids = ["r-001", "r-002"]
        identity = {
            "record_count": 2,
            "record_ids": ids,
            "record_order_sha256": canonical_digest(ids),
            "pair_set_sha256": "a" * 64,
        }
        paired = {
            "audit_id": "audit-2026-11-17",
            "pair_set_sha256": "a" * 64,
            "record_count": 2,
            "source": {"path": str(english), "sha256": digest(english)},
            "candidate": {"path": str(candidate), "sha256": digest(candidate)},
            "records": [{"record_id": 1}, {"record_id": 2}],
        }
        paired_path = root / "paired-package.json"
        paired_path.write_text(json.dumps(paired, ensure_ascii=False), encoding="utf-8")

        report = {
            "status": "PASS",
            "presentation_status": "mechanically_verified",
            "content_type": content_type,
            "profile": "share_article" if content_type == "share" else "sermon",
            "candidate": {"path": str(candidate), "sha256": digest(candidate)},
            "artifact": {"path": str(artifact), "sha256": digest(artifact)},
            "record_identity": identity,
            "allowed_transformations_used": ["blank_line_boundaries"],
            "restored_record_count": 2,
            "paired_package": {
                "path": str(paired_path),
                "sha256": digest(paired_path),
                "pair_set_sha256": "a" * 64,
                "audit_id": "audit-2026-11-17",
            },
        }
        report_path = root / "validator-report.json"
        report_path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")

        manifest = {
            "interface": "content-presentation",
            "version": "1.0",
            "content_type": content_type,
            "profile": "share_article" if content_type == "share" else "sermon",
            "candidate": {"path": str(candidate), "sha256": digest(candidate)},
            "artifact": {"path": str(artifact), "sha256": digest(artifact)},
            "record_identity": identity,
            "presentation_status": "mechanically_verified",
            "text_identity_status": "exact_record_order_preserved",
            "allowed_transformations": ["blank_line_boundaries"],
            "validator": {
                "name": "content-presentation-validator",
                "version": "1.0.0",
                "executed_at": "2026-11-17T12:00:00+09:00",
                "report_path": str(report_path),
                "report_sha256": digest(report_path),
            },
        }
        manifest_path = root / "presentation-manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

        metadata = {
            "slug": "2026-11-17-sample-article",
            "publish_date": "2026-11-17",
            "batch_id": "batch-2026-11-17",
            "content_type": content_type,
            "category": category,
            "author": "Ronnie",
        }
        if content_type == "sermon":
            metadata.pop("author")
            metadata["speaker"] = "Patrick"

        package = {
            "interface": "website-publication-package",
            "version": "1.3",
            "content_type": content_type,
            "prepublish": {"path": str(prepublish), "sha256": digest(prepublish)},
            "official_chinese": {"path": str(candidate), "sha256": digest(candidate)},
            "english_source": {"path": str(english), "sha256": digest(english)},
            "fidelity_status": "independently_verified",
            "translation_status": "translated",
            "metadata": metadata,
            "notification_policy": "normal_first_publish",
            "archive_status": "not_applicable" if content_type == "share" else "archived",
            "presentation": {
                "manifest": str(manifest_path),
                "artifact": str(artifact),
                "manifest_sha256": digest(manifest_path),
                "content_type": content_type,
                "profile": "share_article" if content_type == "share" else "sermon",
                "presentation_status": "mechanically_verified",
                "text_identity_status": "exact_record_order_preserved",
                "candidate_sha256": digest(candidate),
                "artifact_sha256": digest(artifact),
                "record_identity": {
                    "record_count": 2,
                    "record_order_sha256": identity["record_order_sha256"],
                    "pair_set_sha256": identity["pair_set_sha256"],
                },
            },
        }
        package_path = root / "package.json"
        package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
        return package_path, package

    def validate(self, package_path: Path, root: Path) -> dict:
        return validate_v13(package_path, PACKAGE_SCHEMA, root)

    def bind_owner_gates(
        self,
        package_path: Path,
        *,
        source_language: str = "en",
        translation_status: str = "translated",
        include_source_coverage: bool = False,
    ) -> None:
        package = json.loads(package_path.read_text(encoding="utf-8"))
        content_type = package["content_type"]
        metadata = package["metadata"]
        metadata["source_language"] = source_language
        metadata["owner_gate_binding_version"] = "1.0"
        package["translation_status"] = translation_status
        package["fidelity_status"] = "independently_verified" if translation_status == "translated" else "not_required"
        candidate_sha = package["official_chinese"]["sha256"]
        gates = {
            "intake_move": {
                "status": "PASS",
                "evidence_sha256": "a" * 64,
                "manifest_sha256": "b" * 64,
            }
        }
        if content_type == "sermon":
            gates["project_bible"] = {
                "status": "PASS",
                "evidence_sha256": "c" * 64,
                "candidate_sha256": candidate_sha,
                "project_bible_sha256": "f" * 64,
            }
        if content_type == "sermon" and source_language == "zh" and include_source_coverage:
            gates["source_coverage"] = {
                "status": "PASS",
                "evidence_sha256": "d" * 64,
                "candidate_sha256": candidate_sha,
                "source_inventory_sha256": "e" * 64,
                "source_record_count": 2,
            }
        if translation_status == "translated":
            manifest = json.loads(Path(package["presentation"]["manifest"]).read_text(encoding="utf-8"))
            report_path = Path(manifest["validator"]["report_path"])
            report = json.loads(report_path.read_text(encoding="utf-8"))
            paired_path = Path(report["paired_package"]["path"])
            paired = json.loads(paired_path.read_text(encoding="utf-8"))
            gates["translation_fidelity"] = {
                "status": "PASS",
                "evidence_sha256": digest(report_path),
                "candidate_sha256": candidate_sha,
                "source_sha256": paired["source"]["sha256"],
                "paired_package_sha256": digest(paired_path),
                "fidelity_status": package["fidelity_status"],
            }
        package["owner_gate_attestations"] = {
            "interface": "ronniecross-owner-gate-attestations",
            "version": "1.0",
            "subject": {
                "content_type": content_type,
                "source_language": source_language,
                "translation_status": translation_status,
                "candidate_sha256": candidate_sha,
                "prepublish_sha256": package["prepublish"]["sha256"],
                "package_payload_sha256": "",
            },
            "gates": gates,
        }
        package["owner_gate_attestations"]["subject"]["package_payload_sha256"] = canonical_digest({
            key: value for key, value in package.items() if key != "owner_gate_attestations"
        })
        package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")

    def test_owner_gate_binding_valid_share_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="zh", translation_status="not_translated")
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])
            self.assertTrue(report["checks"]["owner_gate_binding_present"])
            self.assertTrue(report["checks"]["owner_gate_binding_valid"])

    def test_owner_gate_binding_valid_translated_sermon_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(package_path, source_language="en", translation_status="translated")
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])
            self.assertTrue(report["checks"]["owner_gate_binding_valid"])

    def test_schema_rejects_authorized_exception_for_owner_gate_bound_v13(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(package_path, source_language="en", translation_status="translated")
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["fidelity_status"] = "authorized_exception"
            schema = json.loads(PACKAGE_SCHEMA.read_text(encoding="utf-8"))
            errors: list[str] = []
            validate_schema_node(package, schema, schema, "", errors)
            self.assertTrue(
                any("fidelity_status" in error and "not in enum" in error for error in errors),
                errors,
            )

    def test_schema_preserves_authorized_exception_for_unbound_historical_v13(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, "share")
            package["fidelity_status"] = "authorized_exception"
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            schema = json.loads(PACKAGE_SCHEMA.read_text(encoding="utf-8"))
            errors: list[str] = []
            validate_schema_node(package, schema, schema, "", errors)
            self.assertEqual(errors, [])

    def test_owner_gate_binding_valid_chinese_sermon_includes_source_coverage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(
                package_path,
                source_language="zh",
                translation_status="not_translated",
                include_source_coverage=True,
            )
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])

    def test_owner_gate_binding_requires_project_bible_for_sermon(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(package_path, source_language="en", translation_status="not_translated")
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["owner_gate_attestations"]["gates"].pop("project_bible")
            package["owner_gate_attestations"]["subject"]["package_payload_sha256"] = canonical_digest({
                key: value for key, value in package.items() if key != "owner_gate_attestations"
            })
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("project_bible" in error for error in report["errors"]))

    def test_owner_gate_binding_requires_source_coverage_for_chinese_sermon(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(package_path, source_language="zh", translation_status="not_translated")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("source_coverage" in error for error in report["errors"]))

    def test_owner_gate_binding_rejects_stale_package_payload_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path)
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["metadata"]["slug"] = "tampered-after-attestation"
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("package payload digest" in error for error in report["errors"]))

    def test_current_owner_schemas_use_only_supported_consumer_keywords(self):
        package_schema = json.loads(PACKAGE_SCHEMA.read_text(encoding="utf-8"))
        presentation_schema = json.loads((ROOT / "contracts/content-presentation-v1.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema_definition_errors(package_schema), [])
        self.assertEqual(schema_definition_errors(presentation_schema), [])
        unsupported = dict(package_schema)
        unsupported["unevaluatedProperties"] = False
        self.assertTrue(any("unsupported JSON Schema keyword" in item for item in schema_definition_errors(unsupported)))

    def test_valid_share_v13_package_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])
            self.assertTrue(report["checks"]["schema_valid"])
            self.assertTrue(report["checks"]["five_identity_paths_distinct"])
            self.assertTrue(report["checks"]["translation_fidelity_pair_valid"])
            self.assertTrue(report["checks"]["archive_semantics_valid"])

    def test_valid_sermon_v13_package_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])

    def test_isaiah_9_6_max_audit_policy_package_passes_real_owner_evidence(self):
        sermon_root = ROOT.parent / "讲道整理"
        task = "20261224-sermon-isaiah-9-6-four-names-of-the-messiah"
        package_path = sermon_root / "tasks/current" / task / "publication/website-publication-package-reference-heading-v5.v1.3.json"
        self.assertTrue(package_path.is_file(), f"task publication package missing: {package_path}")
        package = json.loads(package_path.read_text(encoding="utf-8"))
        self.assertEqual(package.get("metadata", {}).get("owner_gate_binding_version"), "1.2")
        self.assertEqual(package.get("metadata", {}).get("slug"), "four-names-of-the-messiah-isaiah-9-6")
        report = validate_v13(package_path, PACKAGE_SCHEMA, sermon_root)
        self.assertTrue(report["pass"], report["errors"])
        self.assertTrue(report["checks"]["translation_fidelity_pair_valid"])
        self.assertTrue(report["checks"]["owner_gate_binding_valid"])

    def test_rejects_unknown_top_level_and_file_ref_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            package["unapproved"] = True
            package["official_chinese"]["extra"] = "no"
            package["metadata"]["unexpected"] = "no"
            package["presentation"]["unexpected"] = "no"
            package_path.write_text(json.dumps(package), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("unknown field" in item for item in report["errors"]))

    def test_rejects_share_archive_and_category_semantics(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, "share")
            package["archive_status"] = "archived"
            package["metadata"]["category"] = "教会讲道"
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("archive_status" in item or "category" in item for item in report["errors"]))

    def test_rejects_translation_fidelity_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            package["translation_status"] = "not_translated"
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertFalse(report["checks"]["schema_valid"])

    def test_rejects_candidate_sha_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            package["official_chinese"]["sha256"] = "0" * 64
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("official_chinese: SHA-256 mismatch" in item for item in report["errors"]))

    def test_rejects_compact_chinese_scripture_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, body="正文引用（罗马书 1:15）。\n")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("scripture references" in item for item in report["errors"]))

    def test_rejects_english_scripture_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, body="Read John 3:16 carefully.\n")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("scripture references" in item for item in report["errors"]))

    def test_accepts_tts_friendly_chinese_scripture_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, body="保罗在（罗马书1章15节）这样说。\n")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertTrue(report["pass"], report["errors"])

    def test_rejects_noncontinuous_scripture_reference_list(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, body="请阅读（罗马书8:28,31）。\n")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("scripture references" in item for item in report["errors"]))

    def test_rejects_profile_mismatch_and_missing_identity_field(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, "share")
            package["presentation"]["profile"] = "sermon"
            del package["presentation"]["record_identity"]["record_count"]
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("profile" in item or "record_count" in item for item in report["errors"]))

    def test_rejects_out_of_root_file_reference(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            external = Path(outside) / "external.txt"
            external.write_text("outside", encoding="utf-8")
            package["english_source"]["path"] = str(external)
            package["english_source"]["sha256"] = digest(external)
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("escapes content root" in item for item in report["errors"]))

    def test_rejects_validator_report_sha_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            manifest = json.loads(Path(package["presentation"]["manifest"]).read_text(encoding="utf-8"))
            report_path = Path(manifest["validator"]["report_path"])
            report_path.write_text(report_path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("validator.report: SHA-256 mismatch" in item for item in report["errors"]))

    def test_rejects_identity_path_collision(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            candidate = Path(package["official_chinese"]["path"])
            package["presentation"]["artifact"] = str(candidate)
            package["presentation"]["artifact_sha256"] = digest(candidate)
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertFalse(report["checks"]["five_identity_paths_distinct"])

    def test_rejects_pair_set_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            paired_path = root / "paired-package.json"
            paired = json.loads(paired_path.read_text(encoding="utf-8"))
            paired["pair_set_sha256"] = "b" * 64
            paired_path.write_text(json.dumps(paired, ensure_ascii=False), encoding="utf-8")
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("pair_set" in item for item in report["errors"]))

    def test_rejects_prepublication_body_artifact_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root)
            prepublish = Path(package["prepublish"]["path"])
            prepublish.write_text(prepublish.read_text(encoding="utf-8") + "unbound text\n", encoding="utf-8")
            package["prepublish"]["sha256"] = digest(prepublish)
            package_path.write_text(json.dumps(package, ensure_ascii=False), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("text-identical" in item for item in report["errors"]))


    def test_owner_gate_binding_rejects_inapplicable_extra_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, package = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="en", translation_status="not_translated")
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["owner_gate_attestations"]["gates"]["project_bible"] = {
                "status": "PASS",
                "evidence_sha256": "c" * 64,
                "candidate_sha256": package["official_chinese"]["sha256"],
                "project_bible_sha256": "f" * 64,
            }
            package["owner_gate_attestations"]["subject"]["package_payload_sha256"] = canonical_digest({
                key: value for key, value in package.items() if key != "owner_gate_attestations"
            })
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("exactly match the applicable gate matrix" in error for error in report["errors"]))

    def test_owner_gate_binding_rejects_boolean_source_coverage_denominator(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "sermon")
            self.bind_owner_gates(
                package_path,
                source_language="zh",
                translation_status="not_translated",
                include_source_coverage=True,
            )
            package = json.loads(package_path.read_text(encoding="utf-8"))
            package["owner_gate_attestations"]["gates"]["source_coverage"]["source_record_count"] = True
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("source_record_count: expected integer" in error for error in report["errors"]), report["errors"])

    def test_owner_gate_binding_requires_source_language_for_share(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="en", translation_status="not_translated")
            package = json.loads(package_path.read_text(encoding="utf-8"))
            del package["metadata"]["source_language"]
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertFalse(report["checks"]["schema_valid"])
            self.assertTrue(any("source_language" in error for error in report["errors"]))

    def test_owner_gate_binding_rejects_boolean_paired_record_id(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="en", translation_status="translated")
            package = json.loads(package_path.read_text(encoding="utf-8"))
            manifest_path = Path(package["presentation"]["manifest"])
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            report_path = Path(manifest["validator"]["report_path"])
            report = json.loads(report_path.read_text(encoding="utf-8"))
            paired_path = Path(report["paired_package"]["path"])
            paired = json.loads(paired_path.read_text(encoding="utf-8"))
            paired["records"][0]["record_id"] = True
            paired_path.write_text(json.dumps(paired, ensure_ascii=False), encoding="utf-8")
            report["paired_package"]["sha256"] = digest(paired_path)
            report_path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            manifest["validator"]["report_sha256"] = digest(report_path)
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            package["presentation"]["manifest_sha256"] = digest(manifest_path)
            package["owner_gate_attestations"]["subject"]["package_payload_sha256"] = canonical_digest({
                key: value for key, value in package.items() if key != "owner_gate_attestations"
            })
            package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("record_ids do not match" in error for error in report["errors"]))

    def test_owner_gate_binding_rejects_translated_chinese_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="zh", translation_status="translated")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("source_language and translation_status combination" in error for error in report["errors"]))

    def test_owner_gate_binding_rejects_untranslated_non_chinese_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package_path, _ = self.build_fixture(root, "share")
            self.bind_owner_gates(package_path, source_language="en", translation_status="not_translated")
            report = self.validate(package_path, root)
            self.assertFalse(report["pass"])
            self.assertTrue(any("source_language and translation_status combination" in error for error in report["errors"]))


if __name__ == "__main__":
    unittest.main()
