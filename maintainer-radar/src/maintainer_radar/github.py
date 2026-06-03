from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List


def fetch_repo_items(
    repo: str,
    token: str | None = None,
    state: str = "open",
    per_page: int = 100,
) -> List[Dict[str, Any]]:
    """Fetch issues and PRs from GitHub's issues endpoint."""

    query = urllib.parse.urlencode({"state": state, "per_page": per_page})
    url = f"https://api.github.com/repos/{repo}/issues?{query}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "maintainer-radar",
    }
    token = token or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API error {exc.code}: {body}") from exc
