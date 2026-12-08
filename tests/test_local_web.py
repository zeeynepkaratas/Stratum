from contextlib import closing
from http.client import HTTPConnection
from threading import Thread
from urllib.parse import urlencode

from stratum.interface.local_web import LocalAnalysisServer
from stratum.interface.main import _analyze_local


RULES = """surum: 1
paket_kokleri: ["."]
katmanlar:
  app: ["app"]
kurallar:
  - id: K1
    tur: dongu_yasagi
    gerekce: Döngü
    duzeltme: Sorumlulukları ayır
"""


def test_local_form_runs_an_analysis_with_edited_rules(git_repo, tmp_path):
    repo, git = git_repo
    (repo / "app.py").write_text("import app\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "add self dependency")

    with LocalAnalysisServer(0, tmp_path, _analyze_local) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with closing(HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as client:
                client.request("GET", "/")
                form = client.getresponse()
                assert form.status == 200 and server.token.encode() in form.read()

                fields = {"token": server.token, "repo": str(repo), "rules": RULES, "limit": "8"}
                headers = {"Content-Type": "application/x-www-form-urlencoded", "Origin": server.origin}
                client.request("POST", "/analyze", urlencode(fields), headers)
                result = client.getresponse()
                assert result.status == 200
                assert b"K1|scc|app" in result.read()

                client.request("POST", "/analyze", urlencode({**fields, "rules": "surum: 2"}), headers)
                result = client.getresponse()
                assert result.status == 400 and b"schema version 1" in result.read()
        finally:
            server.shutdown()
            thread.join(timeout=5)


def test_local_form_speaks_english_with_an_english_starter(tmp_path):
    with LocalAnalysisServer(0, tmp_path, _analyze_local, "en") as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with closing(HTTPConnection("127.0.0.1", server.server_port, timeout=5)) as client:
                client.request("GET", "/")
                page = client.getresponse().read().decode("utf-8")
            assert '<html lang="en">' in page
            assert "Analyze a Git repository" in page
            assert "package_roots:" in page and "paket_kokleri" not in page
        finally:
            server.shutdown()
            thread.join(timeout=5)
