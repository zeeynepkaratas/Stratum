
# Stratum - Gereksinim Izlenebilirlik Matrisi

## 1. Amac

Bu belge v1.0.2'deki islevsel gereksinimleri
onlari karsilayan yazilim bilesenleri ve
otomatik testlerle eslestirir.

## 2. Gereksinim - Bilesen - Test Matrisi

| Gereksinim | Bilesen | Test |
|---|---|---|
| F01 | GitCommitSource, CLI | test_git_commit_source.py, test_cli.py |
| F02 | GitCommitSource | test_git_commit_source.py |
| F03 | GitCommitSource | test_git_commit_source.py, test_disk_cache.py |
| F04 | AstImportExtractor | test_ast_import_extractor.py |
| F05 | ModuleResolver | test_module_resolver.py |
| F06 | ModuleResolver | test_module_resolver.py |
| F07 | YamlRuleSource, LayerCoverage | test_yaml_rule_source.py, test_cli.py |
| F08 | GraphBuilder, RuleEngine, ForbiddenDependencyRule, NoCyclesRule | test_rule_engine.py |
| F09 | ViolationTracker, AnalysisService | test_violation_tracker.py, test_analysis_service.py, test_e2e_demo.py |
| F10 | Evidence, ViolationEvent, ReportModel | test_violation_tracker.py, test_analysis_service.py |
| F11 | ConsoleReporter, JsonReporter, HtmlReporter | test_cli.py, test_e2e_demo.py, test_html_reporter.py |
| F12 | CLI check, stratum.yaml, CI | test_self_audit.py, test_cli.py, .github/workflows/ci.yml |

Tablodaki butun bilesenler `src/stratum` altinda, butun testler
`tests` altinda bulunur ve CI main push ve pull request'lerinde bu testleri calistirir.

- `test_cli.py`, terminal ciktisini, UTF-8 JSON sozlesmesini, donus
  kodlarini ve katman kapsami eksik oldugunda `check` komutunun
  temiz sonuc vermeyip `2` dondurdugunu dogrular.
- `test_e2e_demo.py`, sekiz commitin beklenen olaylarini ve son
  commit'in temiz oldugunu dogrular.
- `test_self_audit.py`, Stratum'un kendi katman kapsaminin tam
  oldugunu ve Domain'den Infrastructure'a eklenen kontrol importunun
  yakalandigini dogrular.
- HTML raporunun tarayici dogrulamasi
  `docs/offline-report-check.md` belgesinde kayitlidir.

## 3. Kullanici Hikayesi Eslesmeleri

| Hikaye | Ilgili gereksinimler |
|---|---|
| U1 | F07, F08 |
| U2 | F02, F03, F04, F08, F09 |
| U3 | F04, F10, F11 |
| U4 | F09, F11 |
| U5 | F07, F08, F12 |

Bu tablo kullanici hikayeleriyle dogrudan
iliski kurulan temel gereksinimleri gosterir.

## 4. Test Durumu

F01-F12 gereksinimlerinin her biri yukaridaki
testlerle kapsanir. Testler yerelde
`python -m pytest -q` ile, CI'da Ubuntu/Python 3.11
ve Windows/Python 3.13 uzerinde calisir.

Bu matris v1.0.2 teslimini temel alir.
