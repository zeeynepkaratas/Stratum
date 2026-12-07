import argparse
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEMO_ROOT = PROJECT_ROOT / "examples" / "demo_repo"
PACKAGE = "src/stratum_demo"
DATA = 'def read():\n    return "Stratum demo"\n'
SERVICE = "from ..data import db\n\n\ndef load():\n    return db.read()\n"
FORMATTER = "def format_value(value):\n    return str(value)\n"
CYCLIC_SERVICE = (
    "from ..data import db\nfrom . import b\n\n\ndef load():\n    return b.format_value(db.read())\n"
)
VIEW = "from ..service import a\n\n\ndef show():\n    return a.load()\n"
DIRECT_VIEW = "from ..data import db\n\n\ndef show():\n    return db.read()\n"

SNAPSHOTS = (
    ("Add clean layer packages", {
        f"{PACKAGE}/ui/__init__.py": "",
        f"{PACKAGE}/service/__init__.py": "",
        f"{PACKAGE}/data/__init__.py": "",
        f"{PACKAGE}/data/db.py": DATA,
    }),
    ("Add service helpers", {f"{PACKAGE}/service/a.py": SERVICE, f"{PACKAGE}/service/b.py": FORMATTER}),
    ("Add UI through the service", {f"{PACKAGE}/ui/view.py": VIEW}),
    ("Introduce direct UI to data dependency", {f"{PACKAGE}/ui/view.py": DIRECT_VIEW}),
    ("Add unrelated demo notes", {"README.md": "# Stratum demo\n\nEight commits illustrate dependency erosion.\n"}),
    ("Introduce a service cycle", {
        f"{PACKAGE}/service/a.py": CYCLIC_SERVICE,
        f"{PACKAGE}/service/b.py": "from . import a\n\n\n" + FORMATTER + "\n\ndef retry():\n    return a.load()\n",
    }),
    ("Route UI through the service again", {f"{PACKAGE}/ui/view.py": VIEW}),
    ("Break the service cycle", {f"{PACKAGE}/service/b.py": FORMATTER}),
)


def git(repository: Path, *args: str, data: bytes | None = None, date: str | None = None) -> bytes:
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_AUTHOR_NAME="Stratum Demo",
        GIT_AUTHOR_EMAIL="demo@example.test",
        GIT_COMMITTER_NAME="Stratum Demo",
        GIT_COMMITTER_EMAIL="demo@example.test",
    )
    if date is not None:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    result = subprocess.run(("git", "-C", str(repository), *args), env=env, input=data, capture_output=True)
    if result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(message or f"Git command failed: {args[0]}")
    return result.stdout


def init_repository(path: Path) -> None:
    git(path, "init", "--initial-branch=main", "--object-format=sha1", "--template=")
    git(path, "config", "core.autocrlf", "false")
    if os.name == "nt":
        git(path, "config", "core.longpaths", "true")


def build_demo(target: Path) -> Path:
    target = target.absolute()
    if target.is_symlink() or (target.exists() and not (target / ".git").exists()):
        raise FileExistsError(f"Choose a new demo folder: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=target.parent, prefix="stratum-demo-") as scratch:
        repository = Path(scratch) / "repo"
        repository.mkdir()
        init_repository(repository)
        for index, (message, files) in enumerate(SNAPSHOTS, start=1):
            for name, contents in files.items():
                file = repository / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(contents.encode("utf-8"))
            git(repository, "add", "--all")
            git(repository, "commit", "--no-gpg-sign", "-m", message, date=f"2026-10-20T12:{index:02}:00+00:00")

        if target.exists():
            if git(target, "rev-parse", "HEAD") != git(repository, "rev-parse", "HEAD"):
                raise FileExistsError(f"Choose a new demo folder: {target}")
        else:
            repository.rename(target)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the eight-commit Stratum demo repository.")
    parser.add_argument("target", type=Path, nargs="?", default=DEMO_ROOT)
    parser.add_argument("--report-dir", type=Path, help="Analyze the demo and save console, JSON and HTML reports")
    args = parser.parse_args()
    try:
        repository = build_demo(args.target)
        print(repository)
        if args.report_dir is not None:
            write_reports(repository, args.report_dir)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"stratum demo: {error}", file=sys.stderr)
        return 2
    return 0


def write_reports(repository: Path, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    rules = PROJECT_ROOT / "demo.yaml"
    formats = {"console": "demo-console.txt", "json": "demo.json", "html": "demo.html"}
    for report_format, filename in formats.items():
        subprocess.run(
            (sys.executable, "-m", "stratum.interface.main", "analyze", "--repo", str(repository),
             "--rules", str(rules), "--no-cache", "--format", report_format, "--output", str(directory / filename)),
            check=True,
        )


if __name__ == "__main__":
    raise SystemExit(main())
