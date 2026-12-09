import subprocess
import sys

import pytest

from stratum.application.errors import AnalysisError
from stratum.application.rule_scaffold import draft_rules
from stratum.infrastructure.yaml_rule_source import YamlRuleSource, render_starter_rules


def test_clean_architecture_names_get_rules_from_stable_to_concrete_layers():
    draft = draft_rules([
        "src/shop/__init__.py",
        "src/shop/settings.py",
        "src/shop/domain/model.py",
        "src/shop/service_layer/services.py",
        "src/shop/adapters/repository.py",
        "src/shop/entrypoints/api.py",
        "src/shop/plugins/extra.py",
        "tests/test_shop.py",
    ])

    assert draft.package_roots == ("src",)
    assert [(layer.name, layer.patterns) for layer in draft.layers] == [
        ("domain", ("shop.domain", "shop.domain.*")),
        ("service_layer", ("shop.service_layer", "shop.service_layer.*")),
        ("adapters", ("shop.adapters", "shop.adapters.*")),
        ("entrypoints", ("shop.entrypoints", "shop.entrypoints.*")),
        ("plugins", ("shop.plugins", "shop.plugins.*")),
        ("shop", ("shop", "shop.settings")),
    ]
    assert draft.forbidden == (
        ("domain", "service_layer"), ("domain", "adapters"), ("domain", "entrypoints"),
        ("service_layer", "adapters"), ("service_layer", "entrypoints"), ("adapters", "entrypoints"),
    )


def test_data_access_names_get_no_guessed_direction():
    # ui -> service -> data is a valid n-tier design; init must not flag service -> data.
    draft = draft_rules([
        "src/shop/ui/view.py",
        "src/shop/service/orders.py",
        "src/shop/data/db.py",
        "src/shop/persistence/store.py",
    ])

    ranks = {layer.name: layer.rank for layer in draft.layers}
    assert ranks["data"] is None and ranks["persistence"] is None
    assert draft.forbidden == (("service", "ui"),)


def test_flat_repositories_keep_support_packages_whole_and_collect_loose_modules():
    draft = draft_rules(["app.py", "setup.py", "tests/unit/test_app.py", "tests/conftest.py"])

    assert draft.package_roots == (".",)
    assert {layer.name: layer.patterns for layer in draft.layers} == {
        "tests": ("tests", "tests.*"),
        "root_modules": ("app", "setup"),
    }
    assert draft.forbidden == ()


def test_repository_without_python_modules_is_an_error():
    with pytest.raises(AnalysisError, match="No Python modules"):
        draft_rules(["README.md"])


@pytest.mark.parametrize("language", ["tr", "en"])
def test_generated_rules_load_and_cover_every_module(tmp_path, language):
    paths = ["src/shop/domain/model.py", "src/shop/adapters/db.py", "src/shop/cli.py"]
    draft = draft_rules(paths)
    path = tmp_path / "rules.yaml"
    path.write_text(render_starter_rules(draft, language), encoding="utf-8")

    configuration = YamlRuleSource().load(path)

    assert len(configuration.rules) == len(draft.forbidden) + 1
    assert configuration.coverage(("shop.domain.model", "shop.adapters.db", "shop.cli")).unmatched_modules == ()


def test_init_command_writes_rules_that_check_accepts(git_repo):
    path, git = git_repo
    for name, content in {
        "src/shop/domain/model.py": "",
        "src/shop/adapters/db.py": "from shop.domain import model\n",
    }.items():
        file = path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "initial")
    rules = path.parent / "stratum.yaml"

    def stratum(*args):
        return subprocess.run(
            (sys.executable, "-m", "stratum.interface.main", *map(str, args)), capture_output=True, text=True,
            encoding="utf-8",
        )

    created = stratum("init", "--repo", path, "--output", rules, "--lang", "en")
    assert created.returncode == 0, created.stderr
    assert "version: 1" in rules.read_text(encoding="utf-8")
    assert stratum("check", "--repo", path, "--rules", rules).returncode == 0

    refused = stratum("init", "--repo", path, "--output", rules)
    assert refused.returncode == 2 and "--force" in refused.stderr
    assert stratum("init", "--repo", path, "--output", rules, "--force").returncode == 0

    (path / "src/shop/domain/model.py").write_text("from shop.adapters import db\n", encoding="utf-8")
    git("commit", "-am", "domain reaches into an adapter")
    broken = stratum("check", "--repo", path, "--rules", rules)
    assert broken.returncode == 1 and "no-domain-to-adapters" in broken.stdout
