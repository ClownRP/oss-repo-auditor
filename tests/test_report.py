import json
import unittest

from oss_repo_auditor.github import parse_repo_ref
from oss_repo_auditor.report import build_report, render_json, render_markdown


class RepoParsingTests(unittest.TestCase):
    def test_parse_owner_repo(self):
        ref = parse_repo_ref("openai/codex")
        self.assertEqual(ref.owner, "openai")
        self.assertEqual(ref.name, "codex")

    def test_parse_github_url(self):
        ref = parse_repo_ref("https://github.com/openai/codex.git")
        self.assertEqual(ref.full_name, "openai/codex")


class ReportTests(unittest.TestCase):
    def test_render_markdown_contains_metrics(self):
        report = build_report(
            {
                "full_name": "owner/project",
                "description": "Useful project",
                "html_url": "https://github.com/owner/project",
                "default_branch": "main",
                "license": {"spdx_id": "MIT"},
                "stargazers_count": 10,
                "forks_count": 2,
                "open_issues_count": 3,
                "watchers_count": 10,
                "archived": False,
                "pushed_at": "2026-01-01T00:00:00Z",
            },
            {"tag_name": "v1.0.0"},
        )
        markdown = render_markdown(report)
        self.assertIn("# Repository report: owner/project", markdown)
        self.assertIn("| Stars | 10 |", markdown)
        self.assertIn("Latest release: `v1.0.0`", markdown)

    def test_render_json_is_valid(self):
        report = build_report({"full_name": "a/b"}, None)
        data = json.loads(render_json(report))
        self.assertEqual(data["full_name"], "a/b")


if __name__ == "__main__":
    unittest.main()
