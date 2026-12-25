import argparse
import tempfile
import unittest
from pathlib import Path

from scripts import import_sermons


ROOT = Path(__file__).resolve().parents[2]


class SermonV13PackageBindingTests(unittest.TestCase):
    def test_package_frontmatter_controls_title_date_and_source_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "20261224_example_sermon"
            folder.mkdir()
            source = folder / "sermon.txt"
            source.write_text("Synthetic source.", encoding="utf-8")
            presentation = root / "presentation.md"
            presentation.write_text("Body text.\n", encoding="utf-8")
            frontmatter = {
                "title": "Owner-confirmed sermon title",
                "date": "2026-12-24",
                "category": "教会讲道",
                "author": "Patrick",
                "scripture": "以赛亚书 9:6",
                "scriptureConfidence": "high",
                "description": "这是一段由正式发布包绑定的完整文章简介，明确概括讲道主题，并且与正文开头的原句保持独立。",
                "source": f"data/raw/教会讲道/{folder.name}/{source.name}",
                "tags": ["以赛亚书", "弥赛亚"],
            }

            date, markdown = import_sermons.markdown_for(
                folder,
                source,
                presentation_file=presentation,
                package_frontmatter=frontmatter,
            )

            self.assertEqual(date, "2026-12-24")
            self.assertIn('title: "Owner-confirmed sermon title"', markdown)
            self.assertIn("date: 2026-12-24\n", markdown)
            self.assertIn('category: "教会讲道"', markdown)
            self.assertIn('author: "Patrick"', markdown)
            self.assertIn('scripture: "以赛亚书 9:6"', markdown)
            self.assertIn('tags: ["以赛亚书", "弥赛亚"]', markdown)
            self.assertIn("publishedAt: 2026-12-25T", markdown)

    def test_package_slug_overrides_folder_derived_slug(self):
        slug, processed, post = import_sermons.target_paths_for(
            "2026-12-24",
            "Owner-confirmed sermon title",
            slug_override="2026-12-24-approved-package-slug",
        )
        self.assertEqual(slug, "2026-12-24-approved-package-slug")
        self.assertEqual(processed.name, "2026-12-24-approved-package-slug.md")
        self.assertEqual(post.name, "2026-12-24-approved-package-slug.md")

    def test_prepublication_targets_are_reused_only_when_identity_and_body_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            presentation = root / "presentation.md"
            body = "First paragraph.\n\n### Closing scripture reference\n\nFinal paragraph.\n"
            presentation.write_text(body, encoding="utf-8")
            exported = root / "exported.md"
            frontmatter = {
                "title": "Owner-confirmed sermon title",
                "date": "2026-12-24",
                "category": "教会讲道",
                "author": "Patrick",
                "source": "data/raw/教会讲道/source-folder/source.txt",
            }
            exported.write_text(
                "---\n"
                'articleId: ""\n'
                'title: "Owner-confirmed sermon title"\n'
                "date: 2026-12-24\n"
                'category: "教会讲道"\n'
                'author: "Patrick"\n'
                'source: "data/raw/教会讲道/source-folder/source.txt"\n'
                "---\n\n"
                + body,
                encoding="utf-8",
            )
            self.assertTrue(import_sermons.prepublication_export_matches(exported, frontmatter, presentation))
            exported.write_text(exported.read_text(encoding="utf-8").replace("Final paragraph.", "Changed paragraph."), encoding="utf-8")
            self.assertFalse(import_sermons.prepublication_export_matches(exported, frontmatter, presentation))

    def test_real_isaiah_package_binds_confirmed_title_date_and_slug(self):
        task = "20261224-sermon-isaiah-9-6-four-names-of-the-messiah"
        sermon_root = ROOT.parent / "讲道整理"
        package = sermon_root / "tasks/current" / task / "publication/website-publication-package-reference-heading-v5.v1.3.json"
        source_folder = import_sermons.SOURCE_DIR / "20261224_以赛亚书9章6节_弥赛亚的四个名字_Patrick"
        presentation = sermon_root / "tasks/current" / task / "presentation/attempt-01/presentation-body-reference-heading-v2.md"
        binding = import_sermons.validate_v13_import_identity(
            argparse.Namespace(
                publication_package=str(package),
                content_root=str(sermon_root),
                expected_source_folder=str(source_folder),
            ),
            source_folder,
            presentation,
        )
        self.assertEqual(binding["frontmatter"]["title"], "以赛亚书9章6节｜弥赛亚的四个名字")
        self.assertEqual(binding["frontmatter"]["date"], "2026-12-24")
        self.assertEqual(binding["metadata"]["slug"], "four-names-of-the-messiah-isaiah-9-6")


if __name__ == "__main__":
    unittest.main()
