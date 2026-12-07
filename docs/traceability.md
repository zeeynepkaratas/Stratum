
# Stratum - Gereksinim Izlenebilirlik Matrisi

## 1. Amac

Bu belge islevsel gereksinimlerin planlanan
yazilim bilesenleri ve otomatik testlerle
eslestirilmesini saglar.

## 2. Gereksinim - Bilesen - Test Matrisi

| Gereksinim | Planlanan bilesen | Planlanan test |
|---|---|---|
| F01 | GitCommitSource, CLI | test_git_commit_source.py, test_cli.py |
| F02 | GitCommitSource | test_git_commit_source.py |
| F03 | GitCommitSource | test_git_commit_source.py, test_disk_cache.py |
| F04 | AstImportExtractor | test_ast_import_extractor.py |
| F05 | ModuleResolver | test_module_resolver.py |
| F06 | ModuleResolver | test_module_resolver.py |
| F07 | YamlRuleSource, katman kapsamasi | test_yaml_rule_source.py |
| F08 | GraphBuilder, RuleEngine, ForbiddenDependencyRule, NoCyclesRule | test_rule_engine.py |
| F09 | ViolationTracker, AnalysisService | test_violation_tracker.py, test_analysis_service.py, test_e2e_demo.py |
| F10 | Evidence, ViolationEvent, ReportModel | test_violation_tracker.py, test_analysis_service.py |
| F11 | ConsoleReporter, JsonReporter, HtmlReporter | test_cli.py, test_e2e_demo.py, test_html_reporter.py |
| F12 | CLI check, stratum.yaml, CI | test_self_audit.py, .github/workflows/ci.yml |

HTML raporu F11 kapsaminda Faz 10'da eklendi. Tarayici dogrulamasi
`docs/offline-report-check.md` belgesinde kayitlidir.

Tablodaki dosya ve sinif isimleri hedeflenen
tasarimi gostermektedir.

F04-F06 satirlarindaki dosyalar Faz 3 testleridir.
F08 satirindaki dosya Faz 4 graf ve kural testlerini icerir.
F07 satirindaki dosya Faz 5 YAML dogrulama ve kapsam testlerini icerir.
F01-F03 satirlarindaki dosyalar Faz 6 Git ve onbellek testlerini icerir.
F09-F10 satirlarindaki dosyalar Faz 7 olay, kanit ve analiz servisi testlerini icerir.
`test_cli.py` Faz 8'de F01 ve F11 icin terminal cikisini, UTF-8 JSON sozlesmesini ve donus kodlarini dogrular.
`test_e2e_demo.py` Faz 9'da sekiz commitin beklenen olaylarini ve son commitin temiz oldugunu dogrular.
`test_self_audit.py` Faz 11'de katman kapsamini ve Domain'den Infrastructure'a eklenen kontrol importunun yakalandigini dogrular.
Diger satirlar planlanan testleri gosterir.

## 3. Kullanici Hikayesi Eslesmeleri

| Hikaye | Ilgili gereksinimler |
|---|---|
| U1 | F07, F08 |
| U2 | F02, F03, F04, F08, F09 |
| U3 | F04, F10, F11 |
| U4 | F09, F11 |
| U5 | F08, F12 |

Bu tablo kullanici hikayeleriyle dogrudan
iliski kurulan temel gereksinimleri gosterir.

## 4. Mevcut Test Durumu

Faz 0'da tests/test_smoke.py olusturulmustur.

Bu test CLI yardim komutunun calistigini
dogrulamak icindir.

F01-F12 ozelliklerinin tamamlandigini
kanitlamaz.

## 5. Guncelleme Kurali

Her gelistirme fazinin sonunda:

1. Yeni yazilan siniflar matrise islenecektir.
2. Gercek test dosyalari eklenecektir.
3. Degisen gereksinimler kontrol edilecektir.
4. UML diyagramlari kodla karsilastirilacaktir.
5. Test edilmemis ozellikler tamamlandi olarak
   isaretlenmeyecektir.

Bu matris v1.0 teslimini temel alir.
