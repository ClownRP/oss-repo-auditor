from __future__ import annotations

import argparse
import sys

from .github import GitHubClient, GitHubError, parse_repo_ref
from .report import build_report, render_json, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a public GitHub repository maintainer report.")
    parser.add_argument("repository", help="GitHub repository as owner/name or URL.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--timeout", type=float, default=10.0, help="GitHub API timeout in seconds.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        ref = parse_repo_ref(args.repository)
        client = GitHubClient(timeout=args.timeout)
        report = build_report(client.repository(ref), client.latest_release(ref))
    except (ValueError, GitHubError) as exc:
        parser.exit(2, f"oss-repo-auditor: {exc}\n")

    output = render_json(report) if args.format == "json" else render_markdown(report)
    sys.stdout.write(output)
    if not output.endswith("\n"):
        sys.stdout.write("\n")
    return 0
