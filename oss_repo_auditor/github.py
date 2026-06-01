from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


class GitHubError(RuntimeError):
    """Raised when GitHub returns an error or an unexpected response."""


@dataclass(frozen=True)
class RepoRef:
    owner: str
    name: str

    @property
    def full_name(self) -> str:
        return f"{self.owner}/{self.name}"


def parse_repo_ref(value: str) -> RepoRef:
    cleaned = value.strip().removesuffix(".git")
    match = re.search(r"github\.com[:/](?P<owner>[^/\s]+)/(?P<repo>[^/\s?#]+)", cleaned)
    if match:
        return RepoRef(match.group("owner"), match.group("repo"))

    if re.fullmatch(r"[^/\s]+/[^/\s]+", cleaned):
        owner, name = cleaned.split("/", 1)
        return RepoRef(owner, name)

    raise ValueError("Repository must be an owner/name pair or a GitHub repository URL.")


class GitHubClient:
    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    def fetch_json(self, path: str) -> Any:
        url = f"https://api.github.com{path}"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "oss-repo-auditor/0.1",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise GitHubError(f"GitHub API returned {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise GitHubError(f"Could not reach GitHub: {exc.reason}") from exc

    def repository(self, ref: RepoRef) -> dict[str, Any]:
        return self.fetch_json(f"/repos/{ref.owner}/{ref.name}")

    def latest_release(self, ref: RepoRef) -> dict[str, Any] | None:
        try:
            return self.fetch_json(f"/repos/{ref.owner}/{ref.name}/releases/latest")
        except GitHubError as exc:
            if "404" in str(exc):
                return None
            raise
