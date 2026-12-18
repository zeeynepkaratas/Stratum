# Changelog

## 1.1.2

### Fixed

- Dependency arrows that span intermediate rows now use a gutter outside the layer
  bands. Routed arrows use a separate entry point from short vertical edges.
- The HTML summary labels the active count as belonging to the last commit in both
  Turkish and English.
- The demo uses readable Turkish layer names. The Turkish README includes the full
  demo YAML, and the offline report and its screenshot were regenerated.

## 1.1.1

### Fixed
- `stratum init` no longer guesses a direction for data-access layers (`data`, `db`, `database`,
  `storage`, `persistence`, `repositories`). They are valid as the bottom layer of an n-tier design
  and as an outer layer in Clean Architecture, so the starter rules now list them as unranked
  instead of forbidding `service → data`. The bundled demo passes `init` + `check` again.
- Documentation: removed the leftover requirement for a `v1` tag (the Action is used with a release
  tag such as `@v1.1.1`) and updated the installation notes for v1.1.

### Added
- MIT license.

## 1.1.0

### Added
- `stratum init`: generates starter rules from the repository layout (layers per sub-package,
  inner-to-outer forbidden dependencies, a no-cycles rule) that pass the layer coverage check.
- English rule vocabulary (`version`, `package_roots`, `layers`, `rules`, `type: forbidden_dependency | no_cycles`, …)
  next to the Turkish one; mixing both in one file is rejected.
- `--lang tr|en` and `STRATUM_LANG` for console, Markdown, HTML and the local web form.
- SARIF 2.1.0 (`--format sarif`, `check --sarif FILE`) and Markdown (`--format markdown`,
  `check --summary FILE`) outputs for GitHub code scanning and job summaries.
- Reusable composite GitHub Action (`action.yml`) and an example workflow.
  A relative `rules` path is resolved from `repo`; the `sarif-written` output gates the SARIF upload.
- `check` with incomplete layer coverage writes no SARIF and marks the Markdown summary as not checked.
- Redesigned HTML report: erosion curve, violation lifelines, dependency graph grouped by layer,
  light/dark theme and a TR/EN switch, still a single offline file with a strict CSP.
- Showcase analysis of cosmicpython/code (`docs/showcase`).
- ADR-12 (GitHub integration), ADR-13 (bilingual vocabulary), ADR-14 (rule scaffolding).

### Changed
- `ReportModel` carries the configured layers; the HTML report receives each module's layer computed
  with the analysis engine's matcher instead of re-implementing glob matching in JavaScript.
- English README; the Turkish README moved to `README.tr.md`.

## 1.0.2

Frozen course delivery. See [releases/v1.0](releases/v1.0/README.md).
