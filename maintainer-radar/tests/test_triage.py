from datetime import datetime, timezone

from maintainer_radar.models import WorkItem
from maintainer_radar.triage import analyze_items


def item(title, body="", number=1, updated="2026-05-01T00:00:00Z", pull=False):
    raw = {
        "number": number,
        "title": title,
        "body": body,
        "state": "open",
        "html_url": f"https://example.test/{number}",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": updated,
        "comments": 4,
        "labels": [],
        "user": {"login": "tester"},
    }
    if pull:
        raw["pull_request"] = {"url": f"https://example.test/pulls/{number}"}
    return WorkItem.from_github(raw)


def test_security_item_ranks_first():
    results = analyze_items(
        [
            item("Update README", "documentation task", number=1),
            item("Potential token leak", "secret appears in debug logs", number=2),
        ],
        now=datetime(2026, 6, 3, tzinfo=timezone.utc),
    )

    assert results[0].item.number == 2
    assert "security" in results[0].suggested_labels


def test_stale_detection():
    result = analyze_items(
        [item("Old enhancement", "feature request", updated="2026-01-15T00:00:00Z")],
        now=datetime(2026, 6, 3, tzinfo=timezone.utc),
    )[0]

    assert result.stale is True
    assert "enhancement" in result.suggested_labels
