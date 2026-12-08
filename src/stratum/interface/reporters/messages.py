"""User-facing text for the text reporters and the CLI, in Turkish and English."""

import os

LANGUAGES = ("tr", "en")

TEXT: dict[str, dict[str, str]] = {
    "tr": {
        "history_complete": "tam",
        "history_partial": "eksik",
        "header": "Stratum | Geçmiş: {history} | Commit: {commits} | Son aktif ihlal: {active}",
        "commit_line": " | Aktif: {active} | Katman kapsamı: {matched}/{total}",
        "unmatched": "Katmansız",
        "reason": "Gerekçe",
        "fix": "Düzeltme",
        "evidence": "Kanıt",
        "warning": "Uyarı",
        "coverage_error": "Katman kapsamı eksik",
        "no_modules": "paket_kokleri altında hiç Python modülü bulunamadı; paket kökünü kontrol edin.",
        "unmatched_modules": (
            "{count} modül hiçbir katmanla eşleşmedi: {modules}. "
            "Katman desenlerini düzeltin veya --allow-unmatched kullanın."
        ),
        "md_title": "Stratum mimari denetimi",
        "md_commit": "Commit",
        "md_active": "Aktif ihlal",
        "md_coverage": "Katman kapsamı",
        "md_history": "Geçmiş",
        "md_clean": "Aktif mimari ihlal yok.",
        "md_findings": "Aktif ihlaller",
        "md_rule": "Kural",
        "md_status": "Durum",
        "md_modules": "Modüller",
        "md_timeline": "İhlal geçmişi",
        "md_events": "Olaylar",
        "md_not_checked": (
            "Katman eşlemesi eksikken kural sonuçlarına güvenilemez. "
            "Denetim geçmedi ve SARIF dosyası yazılmadı."
        ),
        "sarif_skipped": "SARIF yazılmadı: katman kapsamı eksik olduğu için temiz sonuç yayımlanmaz.",
        "init_exists": "{path} zaten var. Üzerine yazmak için --force kullanın.",
        "init_written": "{path} yazıldı: {layers} katman, {rules} kural. Şimdi `stratum check --repo {repo} --rules {path}` çalıştırın.",
    },
    "en": {
        "history_complete": "complete",
        "history_partial": "partial",
        "header": "Stratum | History: {history} | Commits: {commits} | Active at last commit: {active}",
        "commit_line": " | Active: {active} | Layer coverage: {matched}/{total}",
        "unmatched": "Unlayered",
        "reason": "Reason",
        "fix": "Fix",
        "evidence": "Evidence",
        "warning": "Warning",
        "coverage_error": "Incomplete layer coverage",
        "no_modules": "no Python modules were found under package_roots; check the package roots.",
        "unmatched_modules": (
            "{count} modules match no layer: {modules}. Fix the layer patterns or pass --allow-unmatched."
        ),
        "md_title": "Stratum architecture check",
        "md_commit": "Commit",
        "md_active": "Active violations",
        "md_coverage": "Layer coverage",
        "md_history": "History",
        "md_clean": "No active architecture violations.",
        "md_findings": "Active violations",
        "md_rule": "Rule",
        "md_status": "Status",
        "md_modules": "Modules",
        "md_timeline": "Violation history",
        "md_events": "Events",
        "md_not_checked": (
            "Rule results cannot be trusted while the layer mapping is incomplete. "
            "The check did not pass and no SARIF file was written."
        ),
        "sarif_skipped": "SARIF not written: layer coverage is incomplete, so no clean result is published.",
        "init_exists": "{path} already exists. Pass --force to overwrite it.",
        "init_written": "Wrote {path}: {layers} layers, {rules} rules. Now run `stratum check --repo {repo} --rules {path}`.",
    },
}


def default_language() -> str:
    language = os.environ.get("STRATUM_LANG", "tr").lower()[:2]
    return language if language in LANGUAGES else "tr"
