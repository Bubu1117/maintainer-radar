from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, Iterable, List

from .models import WorkItem


KEYWORDS = {
    "bug": ("bug", "broken", "crash", "traceback", "error", "failed", "failure"),
    "regression": ("regression", "worked before", "since last release", "after upgrade"),
    "security": ("security", "vulnerability", "cve", "secret", "token leak", "rce"),
    "documentation": ("docs", "documentation", "readme", "tutorial", "example"),
    "enhancement": ("feature", "enhancement", "proposal", "support", "add "),
    "needs-reproduction": ("can't reproduce", "cannot reproduce", "no repro", "minimal example"),
    "release-blocker": ("release blocker", "blocking release", "hotfix", "critical"),
}


@dataclass
class TriageResult:
    item: WorkItem
    score: int
    suggested_labels: List[str] = field(default_factory=list)
    reasons: List[str] = field(default_factory=list)
    stale: bool = False

    @property
    def kind(self) -> str:
        return "PR" if self.item.is_pull_request else "Issue"


def _contains_any(text: str, words: Iterable[str]) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in words)


def suggest_labels(item: WorkItem) -> List[str]:
    text = f"{item.title}\n{item.body}"
    labels = []
    for label, words in KEYWORDS.items():
        if _contains_any(text, words):
            labels.append(label)
    if item.is_pull_request and item.draft:
        labels.append("draft")
    if not item.is_pull_request and len(item.body.strip()) < 80:
        labels.append("needs-details")
    return sorted(set(labels) - set(item.labels))


def score_item(item: WorkItem, now: datetime) -> tuple[int, List[str], bool]:
    text = f"{item.title}\n{item.body}"
    age_days = (now - item.created_at).days
    idle_days = (now - item.updated_at).days
    score = 0
    reasons: List[str] = []

    if item.is_pull_request:
        score += 18
        reasons.append("open pull request")
        if item.draft:
            score -= 10
            reasons.append("draft PR")
    else:
        score += 10

    if _contains_any(text, KEYWORDS["security"]):
        score += 45
        reasons.append("security-related wording")
    if _contains_any(text, KEYWORDS["regression"]):
        score += 30
        reasons.append("possible regression")
    if _contains_any(text, KEYWORDS["release-blocker"]):
        score += 35
        reasons.append("release blocker wording")
    if _contains_any(text, KEYWORDS["bug"]):
        score += 18
        reasons.append("bug report wording")

    if item.comments >= 8:
        score += 12
        reasons.append("active discussion")
    elif item.comments >= 3:
        score += 6
        reasons.append("some discussion")

    if idle_days >= 30:
        score += 8
        reasons.append(f"idle for {idle_days} days")
    if age_days >= 90:
        score += 5
        reasons.append(f"open for {age_days} days")

    stale = idle_days >= 60 and not any(
        label in {"security", "release-blocker"} for label in item.labels
    )
    return max(score, 0), reasons, stale


def analyze_items(items: Iterable[WorkItem], now: datetime | None = None) -> List[TriageResult]:
    now = now or datetime.now(timezone.utc)
    results: List[TriageResult] = []
    for item in items:
        score, reasons, stale = score_item(item, now)
        results.append(
            TriageResult(
                item=item,
                score=score,
                suggested_labels=suggest_labels(item),
                reasons=reasons,
                stale=stale,
            )
        )
    return sorted(results, key=lambda result: (-result.score, result.item.updated_at))


def summary_counts(results: Iterable[TriageResult]) -> Dict[str, int]:
    counts = {
        "issues": 0,
        "pull_requests": 0,
        "stale": 0,
        "needs_label": 0,
        "security_or_release": 0,
    }
    for result in results:
        if result.item.is_pull_request:
            counts["pull_requests"] += 1
        else:
            counts["issues"] += 1
        if result.stale:
            counts["stale"] += 1
        if result.suggested_labels:
            counts["needs_label"] += 1
        if any(label in {"security", "release-blocker"} for label in result.suggested_labels + result.item.labels):
            counts["security_or_release"] += 1
    return counts
