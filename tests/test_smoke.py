
import pytest

from stratum.interface.main import main


def test_cli_help(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["stratum", "--help"])

    with pytest.raises(SystemExit) as result:
        main()

    assert result.value.code == 0
    assert "Mimari Erozyon Analiz Araci" in capsys.readouterr().out
