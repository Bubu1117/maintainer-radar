from __future__ import annotations

import json
from typing import Iterable, List

from .triage import TriageResult, summary_counts


def result_to_dict(result: TriageResult) -> dict:
    item = result.item
    return {
        "number": item.number,
        "kind": result.kind,
        "title": item.title,
        "url": item.html_url,
        "score": result.score,
        "suggested_labels": result.suggested_labels,
        "reasons": result.reasons,
        "stale": result.stale,
        "comments": item.comments,
        "updated_at": item.updated_at.isoformat(),
    }


def render_json(results: Iterable[TriageResult]) -> str:
    return json.dumps([result_to_dict(result) for result in results], indent=2, ensure_ascii=False)


def render_markdown(results: List[TriageResult], limit: int = 20) -> str:
    counts = summary_counts(results)
    lines = [
        "# Maintainer Radar Report",
        "",
        "## Summary",
        "",
        f"- Issues: {counts['issues']}",
        f"- Pull requests: {counts['pull_requests']}",
        f"- Items with label suggestions: {counts['needs_label']}",
        f"- Stale candidates: {counts['stale']}",
        f"- Security or release-sensitive items: {counts['security_or_release']}",
        "",
        "## Priority Queue",
        "",
    ]

    for result in results[:limit]:
        labels = ", ".join(result.suggested_labels) if result.suggested_labels else "none"
        reasons = "; ".join(result.reasons) if result.reasons else "routine triage"
        stale = "yes" if result.stale else "no"
        url = result.item.html_url or f"#{result.item.number}"
        lines.extend(
            [
                f"### {result.kind} #{result.item.number}: {result.item.title}",
                "",
                f"- Score: {result.score}",
                f"- Suggested labels: {labels}",
                f"- Stale candidate: {stale}",
                f"- Reasons: {reasons}",
                f"- Link: {url}",
                "",
            ]
        )

    return "\n".join(lines).strip() + "\n"
