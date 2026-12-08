import argparse
import sys
from collections.abc import Sequence
from contextlib import closing
from datetime import UTC, datetime
from io import TextIOWrapper
from pathlib import Path

from stratum.application.analysis_service import AnalysisService
from stratum.application.errors import AnalysisError
from stratum.application.ports import Reporter
from stratum.application.report_model import ReportModel
from stratum.application.rule_scaffold import RuleScaffolder
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.disk_parse_cache import DiskParseCache
from stratum.infrastructure.git_commit_source import GitCommitSource
from stratum.infrastructure.yaml_rule_source import YamlRuleSource, render_starter_rules
from stratum.interface.local_web import serve
from stratum.interface.reporters.console_reporter import ConsoleReporter
from stratum.interface.reporters.html_reporter import HtmlReporter
from stratum.interface.reporters.json_reporter import JsonReporter
from stratum.interface.reporters.markdown_reporter import MarkdownReporter
from stratum.interface.reporters.messages import LANGUAGES, TEXT, default_language
from stratum.interface.reporters.sarif_reporter import SarifReporter

# Composition root: the only module that connects concrete adapters to the Application services.


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper) and stream.encoding.lower() != "utf-8":
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    options = _parser().parse_args(argv)
    language = getattr(options, "lang", None) or default_language()
    try:
        if options.command == "serve":
            serve(options.port, _analyze_local, language)
            return 0
        if options.command == "init":
            return _init(options, language)
        with closing(GitCommitSource(options.repo, getattr(options, "rev", "HEAD"))) as source:
            cache = None if options.no_cache else DiskParseCache(source.git_directory / "stratum-cache")
            service = _service(source, cache)
            if options.command == "check":
                return _check(service, options, language)
            report = service.analyze(
                options.rules,
                since=options.since,
                max_commits=options.max_commits,
                include_graph=options.format == "html",
            )
        _write_output(_reporter(options.format, options.repo, language).render(report), options.output)
        return 0
    except (AnalysisError, OSError) as error:
        print(f"stratum: {error}", file=sys.stderr)
        return 2


def _check(service: AnalysisService, options: argparse.Namespace, language: str) -> int:
    report = service.analyze(options.rules, max_commits=1)
    text = TEXT[language]
    # An incomplete layer mapping silently disables rules, so it must not pass as clean.
    coverage = report.commits[-1].coverage
    issue = coverage.issue(allow_unmatched=options.allow_unmatched)
    coverage_error = None
    if issue is not None:
        detail = text["no_modules"] if issue == "no_modules" else text["unmatched_modules"].format(
            count=len(coverage.unmatched_modules), modules=", ".join(coverage.unmatched_modules)
        )
        coverage_error = f"{text['coverage_error']}: {detail}"

    _write_output(ConsoleReporter(language).render(report), None)
    # The summary is written even when the check fails, so CI shows why. SARIF is only written for a
    # trustworthy result: an empty SARIF would close every open code scanning alert as fixed.
    if options.sarif is not None:
        if coverage_error is None:
            _write_output(SarifReporter().render(report), options.sarif)
        else:
            print(f"stratum: {text['sarif_skipped']}", file=sys.stderr)
    if options.summary is not None:
        _append_output(MarkdownReporter(language, coverage_error=coverage_error).render(report), options.summary)

    if coverage_error is not None:
        raise AnalysisError(coverage_error)
    return int(report.active_count > 0)


def _init(options: argparse.Namespace, language: str) -> int:
    text = TEXT[language]
    if options.output is not None and options.output.exists() and not options.force:
        raise AnalysisError(text["init_exists"].format(path=options.output))
    with closing(GitCommitSource(options.repo)) as source:
        draft = RuleScaffolder(source).draft()
    _write_output(render_starter_rules(draft, language), options.output)
    if options.output is not None:
        rule_count = len(draft.forbidden) + 1
        print(
            text["init_written"].format(
                path=options.output, layers=len(draft.layers), rules=rule_count, repo=options.repo
            ),
            file=sys.stderr,
        )
    return 0


def _reporter(report_format: str, repo: Path, language: str) -> Reporter[ReportModel]:
    if report_format == "html":
        return HtmlReporter(repo.resolve().name, language=language)
    if report_format == "json":
        return JsonReporter()
    if report_format == "markdown":
        return MarkdownReporter(language)
    if report_format == "sarif":
        return SarifReporter()
    return ConsoleReporter(language)


def _service(source: GitCommitSource, cache: DiskParseCache | None = None) -> AnalysisService:
    return AnalysisService(source, AstImportExtractor(), YamlRuleSource(), cache)


def _analyze_local(repo: Path, rules: Path, limit: int) -> ReportModel:
    with closing(GitCommitSource(repo)) as source:
        return _service(source).analyze(rules, max_commits=limit, include_graph=True)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stratum",
        description="Stratum - Mimari Erozyon Analiz Araci / architecture erosion analysis for Git history",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    analyze = commands.add_parser("analyze", help="Git geçmişinde mimari ihlalleri izle / track violations over history")
    _add_common_arguments(analyze)
    analyze.add_argument("--rev", default="HEAD", help="analizin biteceği Git revizyonu (varsayılan: HEAD)")
    analyze.add_argument(
        "--since", type=_parse_since, metavar="ISO-8601", help="başlangıç tarihi veya saati (ofset yoksa UTC)"
    )
    analyze.add_argument("--max-commits", type=_positive_int, help="en yeni N commit'i analiz et")
    analyze.add_argument(
        "--format", choices=("console", "json", "html", "markdown", "sarif"), default="console", help="rapor biçimi"
    )
    analyze.add_argument("--output", type=Path, help="raporu UTF-8 dosyasına yaz")

    check = commands.add_parser("check", help="HEAD commit'indeki aktif ihlalleri denetle / check HEAD")
    _add_common_arguments(check)
    check.add_argument(
        "--allow-unmatched",
        action="store_true",
        help="katmansız modüller varken de denetimi geçerli say (modül hiç yoksa yine hata verir)",
    )
    check.add_argument("--sarif", type=Path, metavar="FILE", help="GitHub code scanning için SARIF dosyası yaz")
    check.add_argument("--summary", type=Path, metavar="FILE", help="Markdown özetini dosyaya ekle (ör. $GITHUB_STEP_SUMMARY)")

    init = commands.add_parser("init", help="depo yapısından başlangıç kural dosyası üret / generate starter rules")
    init.add_argument("--repo", type=Path, default=Path("."), help="yerel Git deposu (varsayılan: .)")
    init.add_argument("--output", type=Path, help="kuralları dosyaya yaz (verilmezse ekrana yazar)")
    init.add_argument("--force", action="store_true", help="var olan dosyanın üzerine yaz")
    init.add_argument("--lang", choices=LANGUAGES, help="YAML anahtar ve açıklama dili (tr/en)")

    web = commands.add_parser("serve", help="yerel tarayıcıda depo ve kural seç / local web UI")
    web.add_argument("--port", type=int, metavar="PORT", default=0)
    web.add_argument("--lang", choices=LANGUAGES, help="arayüz dili / interface language (tr/en)")
    return parser


def _add_common_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--repo", required=True, type=Path, help="yerel Git deposu")
    parser.add_argument("--rules", required=True, type=Path, help="YAML kural dosyası")
    parser.add_argument("--no-cache", action="store_true", help="ham import önbelleğini devre dışı bırak")
    parser.add_argument("--lang", choices=LANGUAGES, help="çıktı dili; varsayılan STRATUM_LANG veya tr")


def _parse_since(value: str) -> datetime:
    try:
        instant = datetime.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("ISO-8601 tarih veya saat girin, örneğin 2026-12-07") from error
    return instant if instant.tzinfo is not None else instant.replace(tzinfo=UTC)


def _positive_int(value: str) -> int:
    try:
        result = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("pozitif bir tam sayı girin") from error
    if result < 1:
        raise argparse.ArgumentTypeError("pozitif bir tam sayı girin")
    return result


def _write_output(text: str, path: Path | None) -> None:
    if path is not None:
        path.write_text(text, encoding="utf-8", newline="\n")
        return
    stream = getattr(sys.stdout, "buffer", None)
    if stream is None:
        sys.stdout.write(text)
    else:
        stream.write(text.encode("utf-8"))


def _append_output(text: str, path: Path) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as output:
        output.write(text)


if __name__ == "__main__":
    raise SystemExit(main())
