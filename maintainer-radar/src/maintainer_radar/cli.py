from __future__ import annotations

import argparse
import json
from pathlib import Path

from .github import fetch_repo_items
from .models import WorkItem
from .report import render_json, render_markdown
from .triage import analyze_items


def load_items_from_file(path: Path) -> list[WorkItem]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "items" in raw:
        raw = raw["items"]
    if not isinstance(raw, list):
        raise ValueError("Input JSON must be a GitHub issues list or an object with an 'items' list.")
    return [WorkItem.from_github(item) for item in raw]


def write_output(text: str, output: Path | None) -> None:
    if output is None:
        print(text)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prioritize open issues and pull requests.")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=int, default=20)

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="Path to a GitHub issues API JSON export.")
    source.add_argument("--repo", help="GitHub repo, for example owner/name.")
    parser.add_argument("--token", help="GitHub token. Defaults to GITHUB_TOKEN if present.")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.input:
        items = load_items_from_file(args.input)
    else:
        items = [WorkItem.from_github(item) for item in fetch_repo_items(args.repo, token=args.token)]

    results = analyze_items(items)
    if args.format == "json":
        output = render_json(results)
    else:
        output = render_markdown(results, limit=args.limit)
    write_output(output, args.output)


if __name__ == "__main__":
    main()
