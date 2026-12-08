from datetime import datetime
from pathlib import Path

from stratum.application.commit_import_reader import CommitImportReader
from stratum.application.errors import AnalysisError
from stratum.application.graph_builder import GraphBuilder
from stratum.application.module_resolver import ModuleResolver
from stratum.application.ports import CommitSource, ImportExtractor, ParseCache, RuleConfiguration, RuleSource
from stratum.application.report_model import CommitReport, ReportModel
from stratum.application.rule_engine import RuleEngine
from stratum.application.violation_tracker import ViolationTracker
from stratum.domain.models import CommitInfo


class AnalysisService:
    def __init__(
        self,
        source: CommitSource,
        extractor: ImportExtractor,
        rules: RuleSource,
        cache: ParseCache | None = None,
    ) -> None:
        self._source = source
        self._rules = rules
        self._imports = CommitImportReader(source, extractor, cache)

    def analyze(
        self,
        rules_path: Path,
        *,
        since: datetime | None = None,
        max_commits: int | None = None,
        include_graph: bool = False,
    ) -> ReportModel:
        configuration = self._rules.load(rules_path)
        history = self._source.history(since=since, max_commits=max_commits)
        tracker = ViolationTracker(history_complete=history.history_complete)
        engine = RuleEngine(configuration.rules)

        reports = []
        for commit in history.commits:
            try:
                reports.append(self._analyze_commit(commit, configuration, engine, tracker, include_graph=include_graph))
            except AnalysisError as error:
                raise AnalysisError(f"Commit {commit.sha}: {error}") from error
        return ReportModel(history.history_complete, tuple(reports), tuple(configuration.layer_patterns.items()))

    def _analyze_commit(
        self,
        commit: CommitInfo,
        configuration: RuleConfiguration,
        engine: RuleEngine,
        tracker: ViolationTracker,
        *,
        include_graph: bool,
    ) -> CommitReport:
        blobs = sorted(self._source.python_blobs(commit), key=lambda blob: blob.file_path)
        resolver = ModuleResolver((blob.file_path for blob in blobs), configuration.package_roots)
        coverage = configuration.coverage(resolver.modules)
        warnings = list(resolver.warnings)
        dependencies = []
        for blob in blobs:
            if resolver.is_indexed(blob.file_path):
                resolved = resolver.resolve(blob.file_path, self._imports.read(blob))
                dependencies.extend(resolved.dependencies)
                warnings.extend(resolved.warnings)

        graph = GraphBuilder().build(resolver.modules, dependencies)
        events = tracker.record(commit, engine.evaluate(graph))
        return CommitReport(commit, coverage, events, tuple(warnings), graph if include_graph else None)
