from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RepositoryReport:
    full_name: str
    description: str
    html_url: str
    default_branch: str
    license_name: str
    stars: int
    forks: int
    open_issues: int
    watchers: int
    archived: bool
    pushed_at: str | None
    latest_release: str | None

    def as_dict(self) -> dict[str, Any]:
        return {
            "full_name": self.full_name,
            "description": self.description,
            "html_url": self.html_url,
            "default_branch": self.default_branch,
            "license": self.license_name,
            "stars": self.stars,
            "forks": self.forks,
            "open_issues": self.open_issues,
            "watchers": self.watchers,
            "archived": self.archived,
            "pushed_at": self.pushed_at,
            "latest_release": self.latest_release,
            "maintenance_notes": maintenance_notes(self),
        }


def build_report(repo: dict[str, Any], latest_release: dict[str, Any] | None) -> RepositoryReport:
    license_info = repo.get("license") or {}
    return RepositoryReport(
        full_name=str(repo.get("full_name", "unknown/unknown")),
        description=str(repo.get("description") or ""),
        html_url=str(repo.get("html_url") or ""),
        default_branch=str(repo.get("default_branch") or ""),
        license_name=str(license_info.get("spdx_id") or license_info.get("name") or "none"),
        stars=int(repo.get("stargazers_count") or 0),
        forks=int(repo.get("forks_count") or 0),
        open_issues=int(repo.get("open_issues_count") or 0),
        watchers=int(repo.get("watchers_count") or 0),
        archived=bool(repo.get("archived")),
        pushed_at=repo.get("pushed_at"),
        latest_release=(latest_release or {}).get("tag_name"),
    )


def maintenance_notes(report: RepositoryReport) -> list[str]:
    notes: list[str] = []
    notes.append(f"Default branch: `{report.default_branch or 'unknown'}`")
    notes.append(f"License: {report.license_name}")
    notes.append(f"Latest push: {report.pushed_at or 'unknown'}")
    notes.append(f"Latest release: `{report.latest_release}`" if report.latest_release else "Latest release: none found")
    if report.archived:
        notes.append("Repository is archived.")
    if report.license_name == "none":
        notes.append("Consider adding a recognized open-source license.")
    if report.open_issues > 100 and report.stars < 100:
        notes.append("Issue volume is high relative to visible adoption; triage labels may help.")
    return notes


def render_markdown(report: RepositoryReport) -> str:
    rows = [
        ("Stars", report.stars),
        ("Forks", report.forks),
        ("Open issues", report.open_issues),
        ("Watchers", report.watchers),
    ]
    metrics = "\n".join(f"| {name} | {value} |" for name, value in rows)
    notes = "\n".join(f"- {note}" for note in maintenance_notes(report))
    description = report.description or "No description provided."
    return (
        f"# Repository report: {report.full_name}\n\n"
        f"{description}\n\n"
        f"URL: {report.html_url}\n\n"
        "## Public signals\n\n"
        "| Signal | Value |\n"
        "| --- | ---: |\n"
        f"{metrics}\n\n"
        "## Maintenance notes\n\n"
        f"{notes}\n"
    )


def render_json(report: RepositoryReport) -> str:
    return json.dumps(report.as_dict(), indent=2, sort_keys=True)
