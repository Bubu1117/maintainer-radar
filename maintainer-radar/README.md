# Maintainer Radar

[中文](#中文介绍) | [English](#english-introduction)

## 中文介绍

Maintainer Radar 是一个面向开源维护者的 issue/PR 队列整理工具。它读取 GitHub issues API 的 JSON 数据，或直接从公开仓库拉取开放事项，然后生成一份维护报告：哪些事项优先处理、哪些需要补标签、哪些可能已经长期无人跟进、哪些和安全或发布风险有关。

我做这个项目时刻意没有把它设计成黑箱打分器。每个优先级都会附带原因，例如可能是 regression、security wording、release blocker、活跃讨论或长时间 idle。维护者可以快速判断报告是否可信，也方便后续调整规则。

### 适合场景

- 每周整理开源项目 issue 和 PR 队列。
- 给新贡献者挑选需要文档、复现或小修补的任务。
- 在发版前找出 release blocker、回归问题和安全敏感事项。
- 为维护者工作流生成可归档的 Markdown triage report。

### 快速开始

```bash
python -m pip install -e .
maintainer-radar --input examples/sample_issues.json --output reports/triage.md
```

也可以直接读取 GitHub 仓库：

```bash
maintainer-radar --repo owner/repo --output reports/triage.md
```

私有仓库可设置 `GITHUB_TOKEN`。

### 输出格式

```bash
maintainer-radar --input examples/sample_issues.json --format json --output reports/triage.json
```

### 测试

```bash
python -m pip install -e ".[dev]"
pytest -q
```

## English Introduction

Maintainer Radar is a small issue and pull request triage tool for open source maintainers. It reads a GitHub issues API JSON export, or fetches open items from a repository, then produces a maintenance report: what should be handled first, what needs labels, what may be stale, and what may affect security or release readiness.

The project is intentionally explainable. Each priority score includes reasons such as regression wording, security wording, release blocker wording, active discussion, or long idle time. A maintainer can quickly decide whether the recommendation makes sense and adjust the heuristics later.

### Use Cases

- Review an open source issue and PR queue every week.
- Find documentation tasks, reproduction requests, and small contribution candidates.
- Spot release blockers, regressions, and security-sensitive reports before a release.
- Generate a Markdown triage report that can be archived or shared.

### Quick Start

```bash
python -m pip install -e .
maintainer-radar --input examples/sample_issues.json --output reports/triage.md
```

You can also fetch from GitHub directly:

```bash
maintainer-radar --repo owner/repo --output reports/triage.md
```

For private repositories, set `GITHUB_TOKEN`.

### Output Format

```bash
maintainer-radar --input examples/sample_issues.json --format json --output reports/triage.json
```

### Tests

```bash
python -m pip install -e ".[dev]"
pytest -q
```
