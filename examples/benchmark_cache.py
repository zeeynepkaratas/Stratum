import argparse
import json
import platform
from contextlib import closing
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from build_demo_repo import PACKAGE, git, init_repository

from stratum.application.analysis_service import AnalysisService
from stratum.infrastructure.ast_import_extractor import AstImportExtractor
from stratum.infrastructure.disk_parse_cache import DiskParseCache
from stratum.infrastructure.git_commit_source import GitCommitSource
from stratum.infrastructure.yaml_rule_source import YamlRuleSource


RULES = Path(__file__).resolve().parents[1] / "demo.yaml"
HELPER_COUNT = 12


def _build_history(repository: Path, commit_count: int) -> None:
    repository.mkdir()
    init_repository(repository)
    fixed_modules = {
        f"{PACKAGE}/service/helper_{index:02}.py": f"VALUE = {index}\n".encode() for index in range(HELPER_COUNT)
    }
    fixed_modules[f"{PACKAGE}/data/db.py"] = b"VALUE = 1\n"
    lines = "".join(f"constant_{index} = {index}\n" for index in range(120))
    stream = bytearray()
    for index in range(commit_count):
        message = f"Synthetic change {index}".encode()
        stream.extend(
            f"commit refs/heads/main\ncommitter Stratum Demo <demo@example.test> {1792497600 + index} +0000\n"
            f"data {len(message)}\n".encode()
        )
        stream.extend(message + b"\n")
        files = {f"{PACKAGE}/ui/rotating.py": f"from ..data import db\nVALUE = {index}\n{lines}".encode()}
        if index == 0:
            files.update(fixed_modules)
        for name, data in files.items():
            stream.extend(f"M 100644 inline {name}\ndata {len(data)}\n".encode())
            stream.extend(data + b"\n")
        stream.extend(b"\n")
    git(repository, "fast-import", "--quiet", data=bytes(stream))


def benchmark(commit_count: int, runs: int) -> dict:
    with TemporaryDirectory(prefix="stratum-benchmark-") as scratch:
        root = Path(scratch)
        repository = root / "repo"
        _build_history(repository, commit_count)
        git_version = git(repository, "--version").decode().strip()
        cold_seconds = []
        warm_seconds = []
        for run in range(runs):
            reports = []
            caches = []
            for timings in (cold_seconds, warm_seconds):
                cache = DiskParseCache(root / f"cache-{run}")
                with closing(GitCommitSource(repository)) as source:
                    service = AnalysisService(source, AstImportExtractor(), YamlRuleSource(), cache)
                    start = perf_counter()
                    reports.append(service.analyze(RULES))
                    timings.append(perf_counter() - start)
                caches.append(cache)
            cold, warm = caches
            if reports[0] != reports[1] or len(reports[0].commits) != commit_count or warm.misses:
                raise RuntimeError("Cold and warm runs did not analyze the same complete history.")

    cold_median = median(cold_seconds)
    warm_median = median(warm_seconds)
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "git": git_version,
        "commits": commit_count,
        "python_files_per_commit": HELPER_COUNT + 2,
        "cold_seconds": [round(value, 3) for value in cold_seconds],
        "warm_seconds": [round(value, 3) for value in warm_seconds],
        "cold_median_seconds": round(cold_median, 3),
        "warm_median_seconds": round(warm_median, 3),
        "warm_time_reduction_percent": round((cold_median - warm_median) / cold_median * 100, 1),
        "cold_misses_per_run": cold.misses,
        "warm_hits_per_run": warm.hits,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure cold and warm Stratum parse caches.")
    parser.add_argument("--commits", type=int, default=200)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    if args.commits < 1 or args.runs < 1:
        parser.error("commit and run counts must be positive")
    print(json.dumps(benchmark(args.commits, args.runs), indent=2))


if __name__ == "__main__":
    main()
