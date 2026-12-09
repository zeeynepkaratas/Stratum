# Stratum

**Watch your architecture erode — commit by commit.**

[![CI](https://github.com/zeeynepkaratas/Stratum/actions/workflows/ci.yml/badge.svg)](https://github.com/zeeynepkaratas/Stratum/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies: GitPython, PyYAML](https://img.shields.io/badge/deps-GitPython%20%C2%B7%20PyYAML-lightgrey)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**English** · [Türkçe](README.tr.md)

Linters tell you what is wrong *today*. Stratum replays the Git history of a Python project and
tells you **when** each architecture violation appeared, **which commit** fixed it, and whether it
came back. You describe your layers in a short YAML file; Stratum checks every commit, follows each
violation through its lifetime and shows the exact import line as evidence.

![Stratum report: erosion curve and violation lifelines for cosmicpython/code](docs/screenshots/showcase-light.png)

<sub>176 commits of [cosmicpython/code](https://github.com/cosmicpython/code) analysed in ~5 s.
Read the story in the [showcase](docs/showcase/README.md).</sub>

## Features

- **History, not snapshots.** Each violation gets a lifeline: *new → ongoing → resolved → reopened*,
  over first-parent history, with the commit that introduced and the one that fixed it.
- **Two rule types that cover most layered designs.** Forbidden dependencies between layers (with
  per-module exceptions) and import cycles (strongly connected components).
- **Evidence you can click.** Every finding points to the file, line and import statement.
- **Starts in a minute.** `stratum init` reads the repository layout and writes a starter rule file
  that already covers every module.
- **Fits pull requests.** `stratum check` exits `1` on violations, writes SARIF for code scanning
  and a Markdown job summary, and ships as a reusable GitHub Action.
- **A report you can send.** A single offline HTML file with an erosion curve, violation lifelines,
  a layered dependency graph, light/dark themes and a TR/EN switch. No network, strict CSP.
- **Fast and static.** Imports are read with `ast`; the analysed code is never executed. Parsed
  imports are cached by blob SHA, so re-analysing a long history takes seconds.
- **Bilingual.** Rule files accept English or Turkish keys; output follows `--lang` or `STRATUM_LANG`.

## Quick start

Requires Python 3.11+ and Git.

```powershell
git clone https://github.com/zeeynepkaratas/Stratum
python -m pip install ./Stratum
```

In the repository you want to check:

```powershell
stratum init --output stratum.yaml --lang en
stratum check --rules stratum.yaml --repo . --lang en
stratum analyze --rules stratum.yaml --repo . --format html --output stratum.html --lang en
```

`init` proposes one layer per sub-package and forbids imports from inner layers (domain, services)
to outer ones (adapters, entrypoints). It is a strict starting point: review it before you rely on it.

## Rules

```yaml
version: 1
package_roots: ["src"]
layers:
  domain: ["shop.domain", "shop.domain.*"]
  service_layer: ["shop.service_layer", "shop.service_layer.*"]
  adapters: ["shop.adapters", "shop.adapters.*"]
rules:
  - id: no-domain-to-adapters
    type: forbidden_dependency
    source_layer: domain
    target_layer: adapters
    reason: "The domain must not know how data is stored."
    fix: "Define a port in the domain and implement it in adapters."
  - id: no-cycles
    type: no_cycles
    reason: "Import cycles force modules to change together."
    fix: "Move the shared part into its own module."
```

Patterns are matched against dotted module names under `package_roots`. `check` refuses to report a
clean result when no module is found or a module matches no layer, because a rule that matches
nothing passes silently; use `--allow-unmatched` to accept unlayered modules on purpose. Turkish keys
(`surum`, `paket_kokleri`, `katmanlar`, `kurallar`, `tur: yasak_bagimlilik | dongu_yasagi`, …) work
the same way; see [demo.yaml](demo.yaml).

## Commands

| Command | What it does |
|---|---|
| `stratum analyze` | Replays history up to `--rev` (default `HEAD`); narrow it with `--since` and `--max-commits`. Formats: `console`, `json`, `html`, `markdown`, `sarif`. |
| `stratum check` | Checks the committed `HEAD`. Exit code `0` clean, `1` violations, `2` error or incomplete layer coverage. `--sarif FILE`, `--summary FILE`. |
| `stratum init` | Writes starter rules from the `HEAD` layout. `--output`, `--force`, `--lang`. |
| `stratum serve` | Local web form on `127.0.0.1` to pick a repository, edit rules and open the report. |

All analysis commands accept `--no-cache` and `--lang tr|en`. The cache lives in the repository's Git
directory (`stratum-cache`). JSON output is versioned (`schema_version: 1`).

## GitHub Action

```yaml
# .github/workflows/architecture.yml
permissions:
  contents: read
  security-events: write
jobs:
  stratum:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - id: stratum
        uses: zeeynepkaratas/Stratum@v1.1.1
        with:
          rules: stratum.yaml
      - if: ${{ !cancelled() && steps.stratum.outputs.sarif-written == 'true' }}
        uses: github/codeql-action/upload-sarif@v4
        with:
          sarif_file: ${{ steps.stratum.outputs.sarif-file }}
          category: stratum
```

The job fails on violations, the run page shows a summary table, and with code scanning enabled
each violation appears on the offending import line of the pull request. A relative `rules` path is
resolved from the `repo` input. When layer coverage is incomplete the job fails with exit code `2`,
the summary says so, and no SARIF is written, so an empty report never closes open alerts. Full example:
[examples/workflows/stratum.yml](examples/workflows/stratum.yml).

## Try the demo

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --output reports/demo.html
```

An eight-commit repository where a forbidden UI → data import appears in commit 4 and is fixed in
commit 7, and a service cycle appears in commit 6 and is fixed in commit 8.
[Pre-rendered report](reports/demo.html) · [expected events](examples/expected_events.json).

## How it works

```
CommitSource ─► ImportExtractor ─► ModuleResolver ─► GraphBuilder ─► RuleEngine ─► ViolationTracker ─► Reporters
   (Git)            (ast)            (per commit)      (imports)      (rules)        (lifelines)       (console/json/html/md/sarif)
```

Stratum is built the way it asks you to build: Domain, Application (ports), Infrastructure
(adapters) and Interface layers, with [its own rules](stratum.yaml) checked in CI on every push.
Design decisions are recorded in [14 ADRs](docs/adr); diagrams are in [docs/uml](docs/uml).
Known limits — dynamic imports are not seen, and side-branch commits are only visible through
their merge (first-parent history) — are listed in
[docs/limitations.md](docs/limitations.md).

## Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
stratum check --repo . --rules stratum.yaml --no-cache
```

Stratum started as a project for a software design and architecture course; v1.0.2 is the frozen
course delivery ([releases/v1.0](releases/v1.0/README.md)).

## License

[MIT](LICENSE) © 2026 Zeynep Karataş
