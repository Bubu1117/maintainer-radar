from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List


def parse_github_time(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@dataclass(frozen=True)
class WorkItem:
    number: int
    title: str
    body: str
    state: str
    html_url: str
    created_at: datetime
    updated_at: datetime
    comments: int
    labels: List[str] = field(default_factory=list)
    author: str = ""
    is_pull_request: bool = False
    draft: bool = False

    @classmethod
    def from_github(cls, raw: Dict[str, Any]) -> "WorkItem":
        labels = []
        for label in raw.get("labels", []):
            if isinstance(label, dict):
                labels.append(str(label.get("name", "")))
            else:
                labels.append(str(label))

        return cls(
            number=int(raw.get("number", 0)),
            title=str(raw.get("title", "")),
            body=str(raw.get("body") or ""),
            state=str(raw.get("state", "")),
            html_url=str(raw.get("html_url", "")),
            created_at=parse_github_time(raw.get("created_at")),
            updated_at=parse_github_time(raw.get("updated_at")),
            comments=int(raw.get("comments", 0) or 0),
            labels=[label for label in labels if label],
            author=str(raw.get("user", {}).get("login", "")) if isinstance(raw.get("user"), dict) else "",
            is_pull_request="pull_request" in raw,
            draft=bool(raw.get("draft", False)),
        )
