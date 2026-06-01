# oss-repo-auditor

Generate a compact maintainer report for a public GitHub repository.

This CLI is meant for maintainers who need a quick, honest snapshot of repository health: adoption signals, maintenance signals, release cadence, and obvious gaps to fix before asking for sponsorship, credits, or program access.

## Features

- Accepts `owner/repo` or a GitHub repository URL.
- Uses the public GitHub REST API; no token is required for light use.
- Produces Markdown or JSON.
- Highlights practical maintenance signals instead of inventing a score.
- Ships with zero runtime dependencies.

## Install

```powershell
python -m pip install .
```

## Usage

```powershell
python -m oss_repo_auditor openai/codex --format markdown
python -m oss_repo_auditor https://github.com/openai/codex --format json
```

## Example output

```markdown
# Repository report: openai/codex

## Public signals

| Signal | Value |
| --- | ---: |
| Stars | 12345 |
| Forks | 1234 |
| Open issues | 321 |
| Watchers | 12345 |

## Maintenance notes

- Default branch: `main`
- License: MIT
- Latest release: `v1.2.3`
```

## Notes for applications

Fresh repositories should be represented honestly. This tool helps collect evidence from real public project activity; it does not create usage, adoption, or maintainer history.

## Development

```powershell
python -m unittest discover -s tests
```

## License

MIT
