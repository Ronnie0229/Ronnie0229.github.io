from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import textwrap
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from docx import Document

try:
    from tag_pipeline import TagPipelineError, build_tags, parse_manual_tags
    from scripture_reference_normalizer import (
        find_compact_chinese_references,
        normalize_scripture_references,
    )
except ModuleNotFoundError:  # Imported as scripts.import_sermons in unit tests.
    from scripts.tag_pipeline import TagPipelineError, build_tags, parse_manual_tags
    from scripts.scripture_reference_normalizer import (
        find_compact_chinese_references,
        normalize_scripture_references,
    )


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "data" / "raw" / "教会讲道"
ORGANIZED_DIR = ROOT / "data" / "processed" / "整理后的讲道文章"
POSTS_DIR = ROOT / "src" / "content" / "posts"
REPORT_DIR = ROOT / "docs" / "内容整理报告"

SPEAKER_TAGS = {
    "Patrick": "Patrick",
    "Grayson": "Grayson",
    "Ryan": "Ryan",
    "Akira": "Akira",
    "Sundy": "Sundy",
    "Kota": "Kota",
    "Kaz": "Kaz",
}

BOOKS = (
    "创世记", "出埃及记", "利未记", "民数记", "申命记", "约书亚记", "士师记", "路得记",
    "撒母耳记上", "撒母耳记下", "列王纪上", "列王纪下", "历代志上", "历代志下", "以斯拉记",
    "尼希米记", "以斯帖记", "约伯记", "诗篇", "箴言", "传道书", "雅歌", "以赛亚书",
    "耶利米书", "耶利米哀歌", "以西结书", "但以理书", "何西阿书", "约珥书", "阿摩司书",
    "俄巴底亚书", "约拿书", "约拿", "弥迦书", "那鸿书", "哈巴谷书", "西番雅书", "哈该书",
    "撒迦利亚书", "玛拉基书", "马太福音", "马可福音", "路加福音", "约翰福音", "使徒行传",
    "罗马书", "哥林多前书", "哥林多后书", "加拉太书", "以弗所书", "腓立比书", "歌罗西书",
    "帖撒罗尼迦前书", "帖撒罗尼迦后书", "提摩太前书", "提摩太后书", "提多书", "腓利门书",
    "希伯来书", "雅各书", "彼得前书", "彼得后书", "约翰一书", "约翰二书", "约翰三书",
    "犹大书", "启示录",
)

CHINESE_NUMBERS = {
    "一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
    "六": "6", "七": "7", "八": "8", "九": "9", "十": "10",
}

ENGLISH_BOOKS = {
    "genesis": "创世记", "gen": "创世记",
    "exodus": "出埃及记", "exo": "出埃及记", "exod": "出埃及记",
    "psalms": "诗篇", "psalm": "诗篇", "ps": "诗篇",
    "matthew": "马太福音", "matt": "马太福音", "mt": "马太福音",
    "mark": "马可福音", "mk": "马可福音",
    "luke": "路加福音", "lk": "路加福音",
    "john": "约翰福音", "jn": "约翰福音",
    "acts": "使徒行传", "act": "使徒行传",
    "romans": "罗马书", "roman": "罗马书", "rom": "罗马书",
    "1 corinthians": "哥林多前书", "1 cor": "哥林多前书", "1cor": "哥林多前书",
    "2 corinthians": "哥林多后书", "2 cor": "哥林多后书", "2cor": "哥林多后书",
    "galatians": "加拉太书", "gal": "加拉太书",
    "ephesians": "以弗所书", "eph": "以弗所书",
    "philippians": "腓立比书", "phil": "腓立比书",
    "colossians": "歌罗西书", "col": "歌罗西书",
    "hebrews": "希伯来书", "heb": "希伯来书",
    "james": "雅各书", "jas": "雅各书",
    "1 peter": "彼得前书", "1 pet": "彼得前书", "1pet": "彼得前书",
    "2 peter": "彼得后书", "2 pet": "彼得后书", "2pet": "彼得后书",
    "1 john": "约翰一书", "1 jn": "约翰一书", "1jn": "约翰一书",
    "2 john": "约翰二书", "2 jn": "约翰二书", "2jn": "约翰二书",
    "3 john": "约翰三书", "3 jn": "约翰三书", "3jn": "约翰三书",
    "revelation": "启示录", "rev": "启示录",
}

TEXT_REPLACEMENTS = {
    "[TF] ": "",
    "分かち合い": "分享",
    "・": "·",
    "创世纪": "创世记",
    "约伯纪": "约伯记",
    "钉S字J": "钉十字架",
    "人囗": "人口",
    "无庸置疑": "毋庸置疑",
    "想像": "想象",
    "彷佛": "仿佛",
    "于于神": "于神",
    "神。 神。": "神。",
    "整整一整夜": "整整一夜",
    "【雅各书1:9-18诱惑": "雅各书1:9-18诱惑",
    "【2-被诱惑": "2-被诱惑",
    "【3 -被拖走": "3 -被拖走",
    "【4 -罪": "4 -罪",
    "【5 -死": "5 -死",
    "怎样ネ能": "怎样才能",
    "第二歩": "第二步",
    "咬ー口": "咬一口",
    "探讨“合一的生活\"": "探讨“合一的生活”",
    "与神 和他的旨意": "与神和他的旨意",
    "一起 阅读": "一起阅读",
}


def clean_title(value: str) -> str:
    value = value.replace("：", ":").replace("；", ";").replace("，", ";")
    value = value.replace("–", "-").replace("—", "-").replace("_", ":")
    value = re.sub(r"\s+", " ", value)
    value = re.sub(r"\s*([:;,\-])\s*", r"\1", value)
    value = re.sub(r"(\d+:\d+-\d+):(\d+-\d+)", r"\1;\2", value)
    return value.strip(" _-:;，。")


def english_book_pattern() -> str:
    return "|".join(sorted((re.escape(book) for book in ENGLISH_BOOKS), key=len, reverse=True))


def scripture_from_english(normalized: str) -> tuple[str, str]:
    match = re.search(
        rf"(?P<book>{english_book_pattern()})\.?\s*(?P<chapter>\d+)\s*[:.]\s*(?P<verses>\d+(?:-\d+:\d+|-\d+)?(?:[;,]\d+(?:-\d+)?)?)",
        normalized,
        flags=re.IGNORECASE,
    )
    if not match:
        return "", normalized
    book_key = re.sub(r"\s+", " ", match.group("book").lower().replace(".", "")).strip()
    book = ENGLISH_BOOKS.get(book_key, "")
    if not book:
        return "", normalized
    scripture = f"{book} {match.group('chapter')}:{match.group('verses').replace(',', ';')}"
    summary = (normalized[:match.start()] + normalized[match.end():]).strip(" _-:;，。")
    summary = re.sub(r"^(?:系列:)?", "", summary).strip(" _-:;，。")
    return scripture, summary


def title_parts(title: str) -> tuple[str, str]:
    normalized = clean_title(title)
    normalized = re.sub(r"^(?:中文|福音\d+)", "", normalized).strip()
    books = "|".join(sorted((re.escape(book) for book in BOOKS), key=len, reverse=True))

    psalm_style_match = re.search(
        rf"(?P<book>{books})\s*(?P<chapter>\d+)篇(?P<verse>\d+)节"
        rf"(?:(?:到|至)(?P<end_verse>\d+)节)?",
        normalized,
    )
    if psalm_style_match:
        book = psalm_style_match.group("book")
        scripture = f"{book} {psalm_style_match.group('chapter')}:{psalm_style_match.group('verse')}"
        if psalm_style_match.group("end_verse"):
            scripture += f"-{psalm_style_match.group('end_verse')}"
        summary = (
            normalized[:psalm_style_match.start()] + normalized[psalm_style_match.end():]
        ).strip(" _-:;，。")
        summary = re.sub(r"^(?:系列:)?", "", summary).strip(" _-:;，。")
        return scripture, summary

    spoken_match = re.search(
        rf"(?P<book>{books})\s*(?P<chapter>\d+)章(?P<verse>\d+)(?:节|(?=至))"
        rf"(?:(?:到|至)(?:(?P<end_chapter>\d+)章)?(?P<end_verse>\d+)节)?",
        normalized,
    )
    if spoken_match:
        book = "约拿书" if spoken_match.group("book") == "约拿" else spoken_match.group("book")
        chapter = spoken_match.group("chapter")
        verse = spoken_match.group("verse")
        end_chapter = spoken_match.group("end_chapter")
        end_verse = spoken_match.group("end_verse")
        scripture = f"{book} {chapter}:{verse}"
        if end_verse:
            scripture += f"-{end_chapter + ':' if end_chapter else ''}{end_verse}"
        summary = (normalized[:spoken_match.start()] + normalized[spoken_match.end():]).strip(" _-:;，。")
        summary = re.sub(r"^(?:系列:)?", "", summary).strip(" _-:;，。")
        return scripture, summary

    match = re.search(
        rf"(?P<book>{books})\s*(?:第(?:(?P<cn>[一二三四五六七八九十]+)|(?P<chapter_named>\d+))章|(?P<chapter>\d+)(?P<range>-\d+)?章?)"
        rf"(?:\s*[:;,]\s*(?P<verses>\d+(?:-\d+:\d+|-\d+)?(?:[;,]\d+(?:-\d+)?)?))?",
        normalized,
    )
    if not match:
        return scripture_from_english(normalized)

    book = "约拿书" if match.group("book") == "约拿" else match.group("book")
    chapter = (
        match.group("chapter")
        or match.group("chapter_named")
        or CHINESE_NUMBERS.get(match.group("cn"), match.group("cn") or "")
    )
    chapter_range = match.group("range") or ""
    verses = match.group("verses") or ""
    scripture = f"{book} {chapter}{chapter_range}"
    if verses:
        scripture += f":{verses.replace(',', ';')}"
    summary = (normalized[:match.start()] + normalized[match.end():]).strip(" _-:;，。")
    summary = re.sub(r"^(?:系列:)?", "", summary).strip(" _-:;，。")
    return scripture, summary


def scripture_from_body(body: str) -> str:
    sample = re.sub(r"\s+", " ", body[:4000])
    scripture, _summary = title_parts(sample)
    return scripture


def same_chapter_scripture_contains(container: str, candidate: str) -> bool:
    pattern = re.compile(
        r"^(?P<book>.+?)\s+(?P<chapter>\d+):(?P<start>\d+)(?:-(?P<end>\d+))?$"
    )
    container_match = pattern.match(container)
    candidate_match = pattern.match(candidate)
    if not container_match or not candidate_match:
        return False
    if (
        container_match.group("book") != candidate_match.group("book")
        or container_match.group("chapter") != candidate_match.group("chapter")
    ):
        return False
    container_start = int(container_match.group("start"))
    container_end = int(container_match.group("end") or container_start)
    candidate_start = int(candidate_match.group("start"))
    candidate_end = int(candidate_match.group("end") or candidate_start)
    return container_start <= candidate_start and candidate_end <= container_end


def same_chapter_context_does_not_conflict(container: str, candidate: str) -> bool:
    """A prose chapter-only mention cannot narrow an exact, agreeing folder+file verse range."""
    full = re.fullmatch(r"(?P<book>.+?)\s+(?P<chapter>\d+):(?P<start>\d+)(?:-(?P<end>\d+))?", container)
    chapter_only = re.fullmatch(r"(?P<book>.+?)\s+(?P<chapter>\d+)", candidate)
    return bool(
        full and chapter_only
        and full.group("book") == chapter_only.group("book")
        and full.group("chapter") == chapter_only.group("chapter")
    )


def resolve_scripture(raw_title: str, source_file: Path, body: str) -> tuple[str, str]:
    candidates: dict[str, str] = {}
    folder_scripture, _summary = title_parts(raw_title)
    file_scripture, _file_summary = title_parts(source_file.stem)
    body_scripture = scripture_from_body(body)
    if folder_scripture:
        candidates["folder"] = folder_scripture
    if file_scripture:
        candidates["file"] = file_scripture
    if body_scripture:
        candidates["body"] = body_scripture

    unique = sorted(set(candidates.values()))
    if len(unique) > 1:
        folder_scripture = candidates.get("folder")
        file_scripture = candidates.get("file")
        body_scripture = candidates.get("body")
        if (
            folder_scripture
            and file_scripture
            and folder_scripture == file_scripture
            and body_scripture
            and (same_chapter_scripture_contains(folder_scripture, body_scripture)
                 or same_chapter_context_does_not_conflict(folder_scripture, body_scripture))
        ):
            return folder_scripture, "high"
        details = "; ".join(f"{source}={scripture}" for source, scripture in candidates.items())
        raise SystemExit(f"Scripture conflict detected; please confirm metadata manually: {details}")
    if unique:
        confidence = "high" if len(candidates) >= 2 else "medium"
        return unique[0], confidence
    return "", "low"


def category_for(title: str) -> str:
    return "教会讲道"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def decode_text(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030", "big5", "shift_jis"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def read_docx(path: Path) -> str:
    doc = Document(path)
    lines: list[str] = []
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            lines.append(text)
    return "\n\n".join(lines)


def normalize_body(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    for old, new in TEXT_REPLACEMENTS.items():
        text = text.replace(old, new)
    text = normalize_scripture_references(text)
    lines = [line.strip() for line in text.splitlines()]
    blocks: list[str] = []
    current: list[str] = []

    def normalize_heading_label(line: str) -> str:
        match = re.match(r"^(#{1,6}\s+)(.+)$", line)
        if not match:
            return line
        prefix, label = match.groups()
        normalized = re.sub(r"\s+", " ", label.strip())
        if re.fullmatch(r"WAKACHIAI(?:\s*[／/]\s*(?:分享问题|分享|讨论问题))?", normalized, re.IGNORECASE):
            return f"{prefix}小组讨论"
        if normalized.upper() == "DOXOLOGY":
            return f"{prefix}荣耀颂"
        if normalized.upper() == "BENEDICTION":
            return f"{prefix}祝祷"
        return line

    def is_block_line(line: str) -> bool:
        return bool(
            re.match(r"^#{1,6}\s+", line)
            or re.match(r"^[-*]\s+", line)
            or re.match(r"^\d+[.)]\s+", line)
        )

    for line in lines:
        line = normalize_heading_label(line)
        if not line:
            if current:
                blocks.append(" ".join(current).strip())
                current = []
            continue
        if is_block_line(line):
            if current:
                blocks.append(" ".join(current).strip())
                current = []
            blocks.append(line)
        else:
            current.append(line)

    if current:
        blocks.append(" ".join(current).strip())

    body = "\n\n".join(blocks).strip()
    for line in body.splitlines():
        if re.match(r"^\d+[.)]\s+.+\s+\d+[.)]\s+", line):
            raise SystemExit(f"Collapsed ordered list detected after normalization: {line[:160]}")

    remaining_compact = find_compact_chinese_references(body)
    if remaining_compact:
        raise SystemExit(
            "Unnormalized Chinese scripture reference(s) remain after normalization: "
            + ", ".join(remaining_compact[:5])
        )

    english_books = sorted(ENGLISH_BOOKS, key=len, reverse=True)
    english_book_pattern = "(?:" + "|".join(re.escape(book) for book in english_books) + ")"
    english_reference_re = re.compile(
        rf"(?<![A-Za-z]){english_book_pattern}\s+\d{{1,3}}\s*[:：]\s*\d{{1,3}}",
        re.IGNORECASE,
    )
    english_match = english_reference_re.search(body)
    if english_match:
        raise SystemExit(
            "English scripture reference remains in Chinese website body; translate and normalize before publishing: "
            + english_match.group(0)
        )
    return body


def yaml_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def read_manual_description(folder: Path, explicit: str | None = None) -> str:
    if explicit:
        return explicit.strip()

    metadata_path = folder / "metadata.json"
    if metadata_path.exists():
        try:
            data = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Invalid metadata.json: {metadata_path} ({exc})")
        value = data.get("description") if isinstance(data, dict) else None
        if isinstance(value, str) and value.strip():
            return value.strip()

    description_path = folder / "description.txt"
    if description_path.exists():
        return description_path.read_text(encoding="utf-8-sig").strip()

    return ""


def validate_manual_description(description: str, body: str) -> None:
    normalized = re.sub(r"\s+", " ", description).strip()
    placeholders = {"NEEDS_DESCRIPTION_REVIEW", "TODO", "TBD", "待补", "暂无"}
    if not normalized:
        raise SystemExit("Missing manual description. Add --description, metadata.json, or description.txt.")
    if normalized in placeholders:
        raise SystemExit("Description is a placeholder; add a manual summary before publishing.")
    if len(normalized) < 30:
        raise SystemExit("Description is too short; add a complete manual summary.")
    if not re.search(r"[。！？.!?]$", normalized):
        raise SystemExit("Description must be a complete sentence ending with punctuation.")
    body_head = re.sub(r"\s+", " ", body[:300]).strip()
    if body_head and normalized[:40] in body_head:
        raise SystemExit("Description appears copied from the body opening; write a manual summary instead.")


def build_sermon_tags(
    title: str,
    scripture: str,
    raw_tags: str | None,
    category: str,
    speaker: str,
) -> list[str]:
    try:
        return build_tags(
            title=title,
            scripture=scripture,
            manual_tags=parse_manual_tags(raw_tags),
            category=category,
            author=speaker,
        ).tags
    except TagPipelineError as exc:
        raise SystemExit(f"Tag Pipeline [{exc.code}]: {exc.message}") from exc


def sentence_aware_description(body: str, fallback: str) -> str:
    blocks = [block.strip() for block in re.split(r"\n\s*\n", body) if block.strip()]
    sentences: list[str] = []
    for block in blocks[:8]:
        text = re.sub(r"\s+", " ", block).strip()
        if not text or text in {"⸻", "---"}:
            continue
        if len(text) <= 30 and not re.search(r"[。！？.!?]$", text):
            continue
        parts = re.findall(r".+?[。！？.!?](?=\s|$)|.+$", text)
        for part in parts:
            sentence = part.strip()
            if len(sentence) >= 24:
                sentences.append(sentence)
            if len("".join(sentences)) >= 80:
                return "".join(sentences)
    return "".join(sentences) or fallback


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[\s_：:;；,，.。()（）\[\]【】/\\]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "sermon"


def folder_meta(folder: Path) -> tuple[str, str, str]:
    name = folder.name
    match = re.match(r"^(\d{8})(.*)$", name)
    if not match:
        raise ValueError(f"目录名没有日期开头: {name}")

    raw_date, rest = match.groups()
    date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:8]}"
    speaker = ""
    title = rest.strip(" _-")

    if "_" in title:
        before, after = title.rsplit("_", 1)
        if after.strip():
            title = before.strip()
            speaker = after.strip()

    if not speaker:
        for key, value in SPEAKER_TAGS.items():
            if key.lower() in name.lower():
                speaker = value
                break

    title = clean_title(title or name)
    return date, title, speaker


def choose_source_file(folder: Path) -> Path | None:
    txt_files = sorted(
        (
            path
            for path in folder.glob("*.txt")
            if not path.name.lower().endswith(".extracted.txt")
        ),
        key=lambda p: p.name,
    )
    docx_files = sorted(folder.glob("*.docx"), key=lambda p: p.name)

    preferred_txt = [
        p for p in txt_files
        if any(token in p.name for token in ("中文", "中", "文本"))
        and not any(token in p.name.lower() for token in ("英文", "英", "日文", "jp"))
    ]
    if preferred_txt:
        return preferred_txt[0]

    neutral_txt = [
        p for p in txt_files
        if not any(token in p.name.lower() for token in ("英文", "英", "日文", "jp"))
    ]
    if neutral_txt:
        return neutral_txt[0]

    preferred_docx = [
        p for p in docx_files
        if any(token in p.name for token in ("中文", "中"))
        and not any(token in p.name.lower() for token in ("英文", "英", "jp"))
    ]
    if preferred_docx:
        return preferred_docx[0]

    neutral_docx = [
        p for p in docx_files
        if not any(token in p.name.lower() for token in ("英文", "英", "jp"))
    ]
    if neutral_docx:
        return neutral_docx[0]

    return None


def markdown_for(
    folder: Path,
    source_file: Path,
    description_override: str | None = None,
    manual_tags: str | None = None,
    presentation_file: Path | None = None,
    notification_policy: str = "normal_first_publish",
    package_frontmatter: dict[str, Any] | None = None,
) -> tuple[str, str]:
    _source_date, raw_title, folder_speaker = folder_meta(folder)
    published_at = datetime.now(ZoneInfo("Asia/Tokyo"))
    if presentation_file is None:
        raise SystemExit("PRESENTATION_ARTIFACT_REQUIRED: canonical sermon import requires --presentation-file")
    body = presentation_file.read_text(encoding="utf-8-sig").strip()
    if body.startswith("---"):
        raise SystemExit("presentation artifact must be body-only Markdown without frontmatter")

    if package_frontmatter is not None:
        title = str(package_frontmatter.get("title", "")).strip()
        date = str(package_frontmatter.get("date", "")).strip()
        category = str(package_frontmatter.get("category", "")).strip()
        speaker = str(package_frontmatter.get("author", "")).strip()
        scripture = str(package_frontmatter.get("scripture", "")).strip()
        scripture_confidence = str(package_frontmatter.get("scriptureConfidence", "high" if scripture else "low"))
        description = str(package_frontmatter.get("description", "")).strip()
        source_value = str(package_frontmatter.get("source", "")).strip()
        package_tags = package_frontmatter.get("tags")
        if not title or not date or not category or not speaker or not scripture or not description or not source_value:
            raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: confirmed prepublish metadata is incomplete")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError as exc:
            raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: prepublish date is invalid") from exc
        if not isinstance(package_tags, list) or not package_tags or any(not isinstance(tag, str) or not tag.strip() for tag in package_tags):
            raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: prepublish tags are invalid")
        tags = [tag.strip() for tag in package_tags]
        if source_value != f"data/raw/教会讲道/{folder.name}/{source_file.name}":
            raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: prepublish source path differs from canonical source")
    else:
        # Legacy direct-import path: infer from the source folder and current publish date.
        date = published_at.strftime("%Y-%m-%d")
        _folder_scripture, summary = title_parts(raw_title)
        category = category_for(raw_title)
        speaker = folder_speaker
        scripture, scripture_confidence = resolve_scripture(raw_title, source_file, body)
        if scripture_confidence == "low":
            raise SystemExit("No scripture could be identified; please confirm metadata manually before publishing.")
        title = f"{scripture}｜{summary or '经文讲解'}" if scripture else (summary or raw_title)
        description = read_manual_description(folder, description_override)
        tags = build_sermon_tags(title, scripture, manual_tags, category, speaker)

    validate_manual_description(description, body)
    frontmatter = textwrap.dedent(
        f"""\
        ---
        title: "{yaml_escape(title)}"
        description: "{yaml_escape(description)}"
        date: {date}
        publishedAt: {published_at.isoformat(timespec="seconds")}
        tags: [{", ".join(f'"{yaml_escape(tag)}"' for tag in tags)}]
        category: "{yaml_escape(category)}"
        scripture: "{yaml_escape(scripture)}"
        scriptureConfidence: "{yaml_escape(scripture_confidence)}"
        author: "{yaml_escape(speaker)}"
        reviewed: false
        source: "data/raw/教会讲道/{yaml_escape(folder.name)}/{yaml_escape(source_file.name)}"
        notificationPolicy: "{yaml_escape(notification_policy)}"
        ---
        """
    )
    return date, frontmatter + "\n" + body + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Import one sermon folder safely.")
    parser.add_argument("--folder", help="Single sermon folder to import.")
    parser.add_argument("--presentation-file", help="Verified presentation-prepared body-only Markdown artifact.")
    parser.add_argument("--expected-source-folder", help=argparse.SUPPRESS)
    parser.add_argument("--publication-package", help=argparse.SUPPRESS)
    parser.add_argument("--content-root", help=argparse.SUPPRESS)
    parser.add_argument("--allow-write", action="store_true", help="Explicitly authorize package-bound v1.3 Sermon writes.")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files.")
    parser.add_argument("--description", help="Manual frontmatter summary. Do not pass body excerpts or templates.")
    parser.add_argument(
        "--tags",
        help="Optional comma-separated precise tags. They are normalized and merged with deterministic scripture/title tags.",
    )
    parser.add_argument("--update-existing", action="store_true", help="Update the already-registered post for this same source folder.")
    parser.add_argument("--notification-policy", choices=("normal_first_publish", "suppress"), default="normal_first_publish")
    return parser.parse_args()


def resolve_folder(value: str, expected_source_folder: str | None = None) -> Path:
    if expected_source_folder is not None:
        requested = Path(value).expanduser()
        if not requested.is_absolute():
            direct = ROOT / requested
            candidate = direct if direct.exists() or direct.is_symlink() else SOURCE_DIR / requested
        else:
            candidate = requested
        if candidate.is_symlink():
            raise SystemExit(f"SERMON_SOURCE_IDENTITY_MISMATCH: symlink folder aliases are not permitted: {candidate}")
        try:
            canonical_root = SOURCE_DIR.resolve(strict=True)
            canonical_candidate = candidate.resolve(strict=True)
            expected_path = Path(expected_source_folder).expanduser()
            if expected_path.is_symlink():
                raise SystemExit("SERMON_SOURCE_IDENTITY_MISMATCH: expected source folder must not be a symlink")
            canonical_expected = expected_path.resolve(strict=True)
        except OSError as exc:
            raise SystemExit(f"SERMON_SOURCE_IDENTITY_MISMATCH: source folder cannot be resolved: {exc}") from exc
        if (canonical_candidate.parent != canonical_root
                or canonical_expected.parent != canonical_root
                or canonical_candidate != canonical_expected
                or not canonical_candidate.is_dir()):
            raise SystemExit(
                "SERMON_SOURCE_IDENTITY_MISMATCH: importer-resolved folder does not match package-bound canonical source folder"
            )
        return canonical_candidate

    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        direct = (ROOT / candidate).resolve()
        if direct.exists():
            candidate = direct
        else:
            candidate = (SOURCE_DIR / value).resolve()
    else:
        candidate = candidate.resolve()
    try:
        candidate.relative_to(SOURCE_DIR.resolve())
    except ValueError:
        raise SystemExit(f"Sermon folder must be under {SOURCE_DIR}: {candidate}")
    if not candidate.is_dir():
        raise SystemExit(f"Sermon folder not found: {candidate}")
    return candidate


def validate_v13_import_identity(
    args: argparse.Namespace,
    target_folder: Path,
    presentation_file: Path,
) -> dict[str, Any]:
    """Independently revalidate v1.3 package identity at the direct importer boundary."""
    if not args.publication_package or not args.content_root or not args.expected_source_folder:
        raise SystemExit(
            "V13_PACKAGE_REQUIRED: package-aware Sermon import requires --publication-package, "
            "--content-root and --expected-source-folder"
        )

    package_path = Path(args.publication_package).expanduser().resolve(strict=True)
    content_root = Path(args.content_root).expanduser().resolve(strict=True)
    try:
        package = json.loads(package_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"V13_PACKAGE_REQUIRED: unable to read publication package: {exc}") from exc
    if (not isinstance(package, dict) or package.get("version") != "1.3"
            or package.get("content_type") != "sermon"):
        raise SystemExit("V13_PACKAGE_REQUIRED: expected a Sermon website-publication-package/v1.3")

    validation = subprocess.run(
        [sys.executable, str(ROOT / "scripts/validate_publication_package_v13.py"),
         "--contract", str(package_path),
         "--schema", str(ROOT / "contracts/website-publication-package-v1.3.schema.json"),
         "--content-root", str(content_root)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    try:
        evidence = json.loads(validation.stdout)
    except json.JSONDecodeError as exc:
        raise SystemExit("V13_PACKAGE_REQUIRED: package validator returned invalid evidence") from exc
    if validation.returncode != 0 or evidence.get("pass") is not True:
        raise SystemExit("V13_PACKAGE_REQUIRED: Sermon publication package validation FAIL")
    package_notification_policy = package.get("notification_policy", "normal_first_publish")
    if getattr(args, "notification_policy", "normal_first_publish") != package_notification_policy:
        raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: notification policy differs from publication package")

    try:
        from consume_publication_package import parse_prepublication_frontmatter, v13_source_selector
    except ModuleNotFoundError:
        from scripts.consume_publication_package import parse_prepublication_frontmatter, v13_source_selector

    prepublish_ref = package.get("prepublish", {}).get("path")
    if not isinstance(prepublish_ref, str) or not prepublish_ref:
        raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: package-bound prepublish path is missing")
    prepublish_path = Path(prepublish_ref).expanduser()
    if not prepublish_path.is_absolute():
        prepublish_path = content_root / prepublish_path
    prepublish_path = prepublish_path.resolve(strict=True)
    frontmatter = parse_prepublication_frontmatter(prepublish_path)
    metadata = package.get("metadata", {})
    if (frontmatter.get("author") != metadata.get("speaker")
            or frontmatter.get("date") != metadata.get("publish_date")
            or frontmatter.get("category") != metadata.get("category")
            or frontmatter.get("contentType") != "sermon"):
        raise SystemExit(
            "V13_PACKAGE_IDENTITY_MISMATCH: prepublish speaker/date/category/contentType "
            "does not match package metadata"
        )

    package_folder = v13_source_selector(package, frontmatter, raw_sermon_root=SOURCE_DIR)
    if target_folder.is_symlink():
        raise SystemExit("SERMON_SOURCE_IDENTITY_MISMATCH: importer source folder must not be a symlink")
    canonical_target = target_folder.resolve(strict=True)
    expected_folder = Path(args.expected_source_folder).expanduser().resolve(strict=True)
    canonical_root = SOURCE_DIR.resolve(strict=True)
    if (package_folder != canonical_target.name
            or expected_folder != canonical_target
            or canonical_target.parent != canonical_root):
        raise SystemExit("SERMON_SOURCE_IDENTITY_MISMATCH: importer source does not match package-bound canonical folder")

    artifact_ref = package.get("presentation", {}).get("artifact")
    if not isinstance(artifact_ref, str) or not artifact_ref:
        raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: package-bound presentation artifact is missing")
    artifact_path = Path(artifact_ref).expanduser()
    if not artifact_path.is_absolute():
        artifact_path = content_root / artifact_path
    if presentation_file.resolve(strict=True) != artifact_path.resolve(strict=True):
        raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: presentation artifact does not match package binding")
    package_slug = metadata.get("slug")
    if not isinstance(package_slug, str) or not package_slug or package_slug != prepublish_path.stem:
        raise SystemExit("V13_PACKAGE_IDENTITY_MISMATCH: package slug does not match prepublish identity")
    return {
        "metadata": metadata,
        "frontmatter": frontmatter,
        "prepublish_path": prepublish_path,
        "presentation_artifact_path": artifact_path,
    }


def bind_article_id(markdown: str, slug: str) -> str:
    """Bind deterministic articleId before source mirrors are written."""
    article_id = "post-" + hashlib.sha256(slug.encode("utf-8")).hexdigest()[:16]
    if not markdown.startswith("---\n"):
        raise SystemExit("ARTICLE_ID_FRONTMATTER_REQUIRED")
    first, sep, rest = markdown[4:].partition("\n---\n")
    if not sep:
        raise SystemExit("ARTICLE_ID_FRONTMATTER_UNCLOSED")
    lines = first.split("\n")
    positions = [i for i, line in enumerate(lines) if line.startswith("articleId:")]
    if len(positions) > 1:
        raise SystemExit("ARTICLE_ID_DUPLICATE")
    if positions:
        index = positions[0]
        found = lines[index].partition(":")[2].strip().strip('"')
        if found and found != article_id:
            raise SystemExit("ARTICLE_ID_IDENTITY_MISMATCH")
        lines[index] = f'articleId: "{article_id}"'
    else:
        lines.insert(0, f'articleId: "{article_id}"')
    return "---\n" + "\n".join(lines) + "\n---\n" + rest


def target_paths_for(source_date: str, publish_title: str, slug_override: str | None = None) -> tuple[str, Path, Path]:
    slug = slug_override or f"{source_date}-{slugify(publish_title)}"
    return slug, ORGANIZED_DIR / f"{slug}.md", POSTS_DIR / f"{slug}.md"


def read_sermon_registry(path: Path) -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    if not path.exists():
        return rows
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            source_folder = row.get("source_folder", "").strip()
            if source_folder:
                rows[source_folder] = dict(row)
    return rows


def write_sermon_registry(path: Path, rows: dict[str, dict[str, str]]) -> None:
    fieldnames = (
        "source_folder",
        "source_file",
        "source_sha256",
        "scripture",
        "scripture_confidence",
        "slug",
        "processed_path",
        "post_path",
        "first_imported_date",
        "last_checked_date",
        "status",
    )
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in sorted(rows.values(), key=lambda item: item.get("source_folder", "")):
            writer.writerow({name: row.get(name, "") for name in fieldnames})


def ensure_safe_targets(organized_path: Path, post_path: Path, *, update_existing: bool = False) -> None:
    existing = [path for path in (organized_path, post_path) if path.exists()]
    if existing and not update_existing:
        details = "\n".join(f"- {path}" for path in existing)
        raise SystemExit(
            "Target file already exists; stopping to avoid overwriting existing posts.\n"
            f"{details}\n"
            "Use --update-existing only when updating the same registered source folder."
        )
    missing = [path for path in (organized_path, post_path) if not path.exists()]
    if update_existing and missing:
        details = "\n".join(f"- {path}" for path in missing)
        raise SystemExit(
            "Registered update target is missing; stopping instead of creating a partial duplicate.\n"
            f"{details}"
        )


def read_markdown_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f"SERMON_IMPORT_TARGET_INVALID: expected a regular Markdown file: {path}")
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith("---\n"):
        raise SystemExit(f"SERMON_IMPORT_TARGET_INVALID: frontmatter missing: {path}")
    frontmatter_text, separator, body = text[4:].partition("\n---\n")
    if not separator:
        raise SystemExit(f"SERMON_IMPORT_TARGET_INVALID: frontmatter is not closed: {path}")
    values: dict[str, str] = {}
    for line in frontmatter_text.splitlines():
        if ":" not in line:
            continue
        key, _, raw = line.partition(":")
        value = raw.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1].replace('\\"', '"')
        values[key.strip()] = value
    return values, body.strip()


def prepublication_export_matches(
    path: Path, package_frontmatter: dict[str, Any], presentation_file: Path
) -> bool:
    try:
        values, body = read_markdown_frontmatter(path)
    except (OSError, SystemExit):
        return False
    for key in ("title", "date", "category", "author", "source"):
        if values.get(key, "") != str(package_frontmatter.get(key, "")).strip():
            return False
    if values.get("articleId", ""):
        return False
    expected_body = presentation_file.read_text(encoding="utf-8-sig").strip()
    return body == expected_body


def validate_registered_import_pair(
    row: dict[str, str], source_hash: str, expected_source_value: str
) -> tuple[Path, Path, str]:
    if row.get("source_sha256") != source_hash:
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: registered source SHA differs from current source")
    old_slug = row.get("slug", "")
    processed_value = row.get("processed_path", "")
    post_value = row.get("post_path", "")
    if not old_slug or not processed_value or not post_value:
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: existing registry row is incomplete")
    processed_raw = ROOT / processed_value
    post_raw = ROOT / post_value
    if processed_raw.is_symlink() or post_raw.is_symlink():
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: existing registry targets must not be symlinks")
    processed = processed_raw.resolve(strict=True)
    post = post_raw.resolve(strict=True)
    if processed.parent != ORGANIZED_DIR.resolve() or post.parent != POSTS_DIR.resolve():
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: existing registry targets are outside canonical directories")
    if not processed.is_file() or not post.is_file() or file_sha256(processed) != file_sha256(post):
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: existing processed/post pair is missing or divergent")
    values, _body = read_markdown_frontmatter(post)
    expected_article_id = "post-" + hashlib.sha256(old_slug.encode("utf-8")).hexdigest()[:16]
    if values.get("articleId") != expected_article_id or values.get("source") != expected_source_value:
        raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: existing post identity does not match registry/source")
    return processed, post, file_sha256(post)


def main() -> None:
    args = parse_args()
    if not args.folder:
        raise SystemExit(
            "import_sermons.py no longer imports all sermon folders by default. "
            "Use --folder to select one folder; add --dry-run to preview."
        )

    if not SOURCE_DIR.exists():
        raise SystemExit(f"找不到源目录: {SOURCE_DIR}")

    target_folder = resolve_folder(args.folder, expected_source_folder=args.expected_source_folder)
    if not args.presentation_file:
        raise SystemExit("PRESENTATION_ARTIFACT_REQUIRED: canonical sermon import requires --presentation-file")
    presentation_file = Path(args.presentation_file).expanduser().resolve(strict=True)
    if not presentation_file.is_file():
        raise SystemExit(f"presentation artifact not found: {presentation_file}")
    package_binding = None
    if args.expected_source_folder is not None:
        if not args.dry_run and not args.allow_write:
            raise SystemExit("V13_WRITE_AUTHORIZATION_REQUIRED: direct v1.3 Sermon import requires --allow-write")
        package_binding = validate_v13_import_identity(args, target_folder, presentation_file)
    elif args.publication_package or args.content_root:
        raise SystemExit("V13_PACKAGE_REQUIRED: package-bound Sermon import requires --expected-source-folder")
    # Mandatory website-owned HTML structure gate before any importer write.
    # This applies equally to dry-run and production; direct importer calls cannot bypass it.
    structure_gate = ROOT / "scripts" / "validate_sermon_presentation.mjs"
    structure_check = subprocess.run(
        ["node", str(structure_gate), "--source", str(presentation_file),
         "--candidate-id", f"sermon-import:{target_folder.name}"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    if structure_check.returncode != 0:
        raise SystemExit(
            "SERMON_PRESENTATION_STRUCTURE_FAIL: publication blocked before write.\n"
            + structure_check.stdout + structure_check.stderr
        )
    try:
        structure_report = json.loads(structure_check.stdout)
    except (ValueError, TypeError) as exc:
        raise SystemExit(f"SERMON_PRESENTATION_RESULT_INVALID: {exc}")
    if (structure_report.get("status") != "SERMON_PRESENTATION_STRUCTURE_PASS"
            or structure_report.get("completion_ceiling") != "publication_structure_ready"):
        raise SystemExit("SERMON_PRESENTATION_STRUCTURE_NOT_READY: publication blocked before write")

    if not args.dry_run:
        ORGANIZED_DIR.mkdir(exist_ok=True)
        POSTS_DIR.mkdir(parents=True, exist_ok=True)
        REPORT_DIR.mkdir(exist_ok=True)

    report_path = REPORT_DIR / "讲道文章目录.csv"
    registry_path = REPORT_DIR / "sermon-import-registry.csv"
    registry_rows = read_sermon_registry(registry_path)
    rows_by_folder: dict[str, tuple[str, ...]] = {}
    if report_path.exists():
        with report_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            next(reader, None)
            for row in reader:
                if len(row) == 7:
                    rows_by_folder[row[0]] = tuple(row)

    imported = 0
    skipped: list[str] = []
    pending_migrations: list[dict[str, Any]] = []
    for folder in sorted(p for p in SOURCE_DIR.iterdir() if p.is_dir()):
        if args.expected_source_folder is not None and folder.is_symlink():
            continue
        if folder.resolve() != target_folder:
            continue
        source_file = choose_source_file(folder)
        if source_file is None:
            skipped.append(folder.name)
            continue

        source_hash = file_sha256(source_file)
        package_frontmatter = package_binding.get("frontmatter") if isinstance(package_binding, dict) else None
        package_metadata = package_binding.get("metadata") if isinstance(package_binding, dict) else None
        date, markdown = markdown_for(
            folder,
            source_file,
            args.description,
            args.tags,
            presentation_file,
            getattr(args, "notification_policy", "normal_first_publish"),
            package_frontmatter=package_frontmatter,
        )
        source_date = date
        checked_date = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d")
        title_match = re.search(r'^title: "([^"]+)"', markdown, flags=re.MULTILINE)
        publish_title = title_match.group(1) if title_match else folder.name
        existing_registry = registry_rows.get(folder.name)
        if existing_registry and not args.update_existing:
            raise SystemExit(
                "Source folder already exists in sermon-import-registry.csv; "
                f"stopping to avoid duplicate publish: {folder.name} -> {existing_registry.get('slug', '')}; "
                f"old sha256={existing_registry.get('source_sha256', '')}; new sha256={source_hash}"
            )

        package_slug = package_metadata.get("slug") if isinstance(package_metadata, dict) else None
        expected_source_value = (
            str(package_frontmatter.get("source", "")).strip()
            if isinstance(package_frontmatter, dict)
            else f"data/raw/教会讲道/{folder.name}/{source_file.name}"
        )
        migration_old: tuple[Path, Path, str, str] | None = None
        allow_prepublication_target = False

        if existing_registry and package_slug:
            old_slug = existing_registry.get("slug", "")
            slug, organized_path, post_path = target_paths_for(date, publish_title, slug_override=package_slug)
            registered_processed = (ROOT / existing_registry.get("processed_path", "")).resolve(strict=False)
            registered_post = (ROOT / existing_registry.get("post_path", "")).resolve(strict=False)
            registered_paths_match = (
                registered_processed == organized_path.resolve(strict=False)
                and registered_post == post_path.resolve(strict=False)
            )
            prepublication_pair_matches = (
                registered_paths_match
                and prepublication_export_matches(post_path, package_frontmatter, presentation_file)
                and prepublication_export_matches(organized_path, package_frontmatter, presentation_file)
            )
            if prepublication_pair_matches:
                allow_prepublication_target = True
            elif old_slug != slug:
                old_processed, old_post, old_sha = validate_registered_import_pair(
                    existing_registry, source_hash, expected_source_value
                )
                if not prepublication_export_matches(post_path, package_frontmatter, presentation_file):
                    raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: new package-bound post target is not the exact exported prepublication artifact")
                if organized_path.is_symlink() or (
                    organized_path.exists()
                    and not prepublication_export_matches(organized_path, package_frontmatter, presentation_file)
                ):
                    raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: new processed target is not the exact exported prepublication artifact")
                migration_old = (old_processed, old_post, old_sha, old_slug)
                allow_prepublication_target = True
            else:
                if not registered_paths_match:
                    raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: registry paths differ from package-bound slug targets")
                validate_registered_import_pair(existing_registry, source_hash, expected_source_value)
                ensure_safe_targets(organized_path, post_path, update_existing=True)
        elif existing_registry:
            slug = existing_registry.get("slug", "")
            processed_value = existing_registry.get("processed_path", "")
            post_value = existing_registry.get("post_path", "")
            if not slug or not processed_value or not post_value:
                raise SystemExit("Existing registry row is incomplete; cannot update safely.")
            organized_path = ROOT / processed_value
            post_path = ROOT / post_value
            ensure_safe_targets(organized_path, post_path, update_existing=True)
        else:
            slug, organized_path, post_path = target_paths_for(
                source_date, publish_title, slug_override=package_slug
            )
            if package_slug and post_path.exists():
                if not prepublication_export_matches(post_path, package_frontmatter, presentation_file):
                    raise SystemExit("SERMON_IMPORT_TARGET_BLOCKED: existing package slug target is not the exact prepublication artifact")
                if organized_path.is_symlink() or (
                    organized_path.exists()
                    and not prepublication_export_matches(organized_path, package_frontmatter, presentation_file)
                ):
                    raise SystemExit("SERMON_IMPORT_TARGET_BLOCKED: processed target is not the exact exported prepublication artifact")
                allow_prepublication_target = True
            else:
                ensure_safe_targets(organized_path, post_path, update_existing=False)

        if any(row.get("slug") == slug and row.get("source_folder") != folder.name for row in registry_rows.values()):
            raise SystemExit(f"Slug already belongs to another source folder: {slug}")
        markdown = bind_article_id(markdown, slug)
        print(f"Folder: {folder.name}")
        print(f"Source file: {source_file.name}")
        print(f"Title: {publish_title}")
        tags_match = re.search(r'^tags: \[(.*)\]$', markdown, flags=re.MULTILINE)
        print(f"Tags: {tags_match.group(1) if tags_match else ''}")
        print(f"Slug: {slug}")
        print(f"Processed target: {organized_path}")
        print(f"Post target: {post_path}")
        if args.dry_run:
            print("Dry-run: no files written.")
        else:
            if allow_prepublication_target and not prepublication_export_matches(post_path, package_frontmatter, presentation_file):
                raise SystemExit("SERMON_IMPORT_TARGET_BLOCKED: prepublication target changed after validation")
            organized_path.write_text(markdown, encoding="utf-8")
            shutil.copyfile(organized_path, post_path)
            if migration_old:
                old_processed, old_post, old_sha, old_slug = migration_old
                if file_sha256(old_processed) != old_sha or file_sha256(old_post) != old_sha:
                    raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: old registered files changed during slug migration")
                batch_id = str(package_metadata.get("batch_id", folder.name))
                migration_dir = REPORT_DIR / "sermon-import-migrations"
                migration_key = hashlib.sha256(f"{old_slug}->{slug}".encode("utf-8")).hexdigest()[:10]
                migration_receipt = migration_dir / f"{batch_id}-{migration_key}.json"
                if migration_receipt.exists():
                    raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: slug migration receipt already exists")
                pending_migrations.append({
                    "receipt_path": migration_receipt,
                    "batch_id": batch_id,
                    "source_folder": folder.name,
                    "source_sha256": source_hash,
                    "old_slug": old_slug,
                    "old_processed": old_processed,
                    "old_post": old_post,
                    "old_file_sha256": old_sha,
                    "new_slug": slug,
                    "new_processed_path": str(organized_path.relative_to(ROOT)),
                    "new_post_path": str(post_path.relative_to(ROOT)),
                    "new_file_sha256": file_sha256(post_path),
                })

        if isinstance(package_frontmatter, dict):
            scripture = str(package_frontmatter.get("scripture", "")).strip()
            scripture_confidence = str(package_frontmatter.get("scriptureConfidence", "high"))
            category = str(package_frontmatter.get("category", "")).strip()
            speaker = str(package_frontmatter.get("author", "")).strip()
        else:
            _source_date, raw_title, speaker = folder_meta(folder)
            scripture, _summary = title_parts(raw_title)
            if not scripture:
                scripture_match = re.search(r'^scripture: "([^"]+)"', markdown, flags=re.MULTILINE)
                scripture = scripture_match.group(1) if scripture_match else ""
            confidence_match = re.search(r'^scriptureConfidence: "([^"]+)"', markdown, flags=re.MULTILINE)
            scripture_confidence = confidence_match.group(1) if confidence_match else ""
            category = category_for(raw_title)
        rows_by_folder[folder.name] = (
            folder.name, date, scripture, category, speaker, publish_title, source_file.name
        )
        registry_rows[folder.name] = {
            "source_folder": folder.name,
            "source_file": source_file.name,
            "source_sha256": source_hash,
            "scripture": scripture,
            "scripture_confidence": scripture_confidence,
            "slug": slug,
            "processed_path": str(organized_path.relative_to(ROOT)),
            "post_path": str(post_path.relative_to(ROOT)),
            "first_imported_date": existing_registry.get("first_imported_date", checked_date) if existing_registry else checked_date,
            "last_checked_date": checked_date,
            "status": "updated" if existing_registry else "imported",
        }
        imported += 1

    if not args.dry_run:
        with report_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("源目录", "日期", "经文", "分类", "讲员", "发布标题", "正文来源"))
            writer.writerows(sorted(rows_by_folder.values(), key=lambda row: (row[1], row[0])))
        write_sermon_registry(registry_path, registry_rows)
        for migration in pending_migrations:
            old_processed = migration["old_processed"]
            old_post = migration["old_post"]
            old_sha = migration["old_file_sha256"]
            if file_sha256(old_processed) != old_sha or file_sha256(old_post) != old_sha:
                raise SystemExit("SERMON_IMPORT_UPDATE_BLOCKED: old registered files changed before migration cleanup")
            migration_dir = migration["receipt_path"].parent
            migration_dir.mkdir(parents=True, exist_ok=True)
            migration["receipt_path"].write_text(json.dumps({
                "schema_version": "sermon-import-slug-migration/v1",
                "batch_id": migration["batch_id"],
                "source_folder": migration["source_folder"],
                "source_sha256": migration["source_sha256"],
                "old_slug": migration["old_slug"],
                "old_processed_path": str(old_processed.relative_to(ROOT)),
                "old_post_path": str(old_post.relative_to(ROOT)),
                "old_file_sha256": old_sha,
                "new_slug": migration["new_slug"],
                "new_processed_path": migration["new_processed_path"],
                "new_post_path": migration["new_post_path"],
                "new_file_sha256": migration["new_file_sha256"],
                "reason": "v1.3 package-bound slug/title/date metadata supersedes legacy folder-derived importer identity"
            }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            old_processed.unlink()
            old_post.unlink()

    label = "Would import" if args.dry_run else "Imported"
    print(f"{label}: {imported}")
    print(f"Skipped: {len(skipped)}")
    for name in skipped:
        print("Skipped: " + name.encode("unicode_escape").decode("ascii"))


if __name__ == "__main__":
    main()
