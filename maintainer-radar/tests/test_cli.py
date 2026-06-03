import json
from pathlib import Path

from maintainer_radar.cli import main


def test_cli_writes_markdown(tmp_path: Path):
    source = tmp_path / "issues.json"
    output = tmp_path / "report.md"
    source.write_text(
        json.dumps(
            [
                {
                    "number": 1,
                    "title": "Regression in parser",
                    "body": "worked before the last release",
                    "state": "open",
                    "html_url": "https://example.test/issues/1",
                    "created_at": "2026-01-01T00:00:00Z",
                    "updated_at": "2026-05-01T00:00:00Z",
                    "comments": 2,
                    "labels": [],
                    "user": {"login": "tester"},
                }
            ]
        ),
        encoding="utf-8",
    )

    main(["--input", str(source), "--output", str(output)])

    text = output.read_text(encoding="utf-8")
    assert "Maintainer Radar Report" in text
    assert "regression" in text
