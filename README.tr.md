# Stratum

**Mimarinin aşınmasını commit commit izle.**

[English](README.md) · **Türkçe**

Linter'lar kodun *bugün* neresinin hatalı olduğunu söyler. Stratum ise bir Python projesinin Git
geçmişini baştan oynatır ve her mimari ihlalin **ne zaman** ortaya çıktığını, **hangi commit'te**
düzeldiğini ve geri gelip gelmediğini gösterir. Katmanları kısa bir YAML dosyasında tanımlarsın;
Stratum her commit'i denetler, her ihlali yaşam süresi boyunca izler ve kanıt olarak ilgili import
satırını gösterir.

![Stratum raporu: cosmicpython/code için aşınma eğrisi ve ihlal yaşam çizgileri](docs/screenshots/showcase-dark.png)

<sub>[cosmicpython/code](https://github.com/cosmicpython/code) deposunun 176 commit'i yaklaşık 5 saniyede
analiz edildi. Ayrıntılar [vitrin sayfasında](docs/showcase/README.md).</sub>

## Özellikler

- **Anlık görüntü değil, geçmiş.** Her ihlalin bir yaşam çizgisi vardır: *yeni → devam ediyor →
  çözüldü → yeniden açıldı*. Başladığı ve çözüldüğü commit first-parent geçmişinde bulunur.
- **İki kural türü.** Katmanlar arası yasak bağımlılık (modül bazında istisnalarla) ve import
  döngüsü (güçlü bağlı bileşenler).
- **Kanıt.** Her bulgu dosya, satır ve import ifadesini gösterir.
- **Bir dakikada başlangıç.** `stratum init` depo yapısını okuyup tüm modülleri kapsayan bir
  başlangıç kural dosyası yazar.
- **Pull request'e uygun.** `stratum check` ihlalde `1` döndürür, code scanning için SARIF ve
  Markdown iş özeti yazar; yeniden kullanılabilir bir GitHub Action olarak da gelir.
- **Gönderilebilir rapor.** Tek dosyalık çevrimdışı HTML: aşınma eğrisi, ihlal yaşam çizgileri,
  katmanlara göre bağımlılık grafı, açık/koyu tema ve TR/EN düğmesi. Ağ bağlantısı yok, sıkı CSP.
- **Hızlı ve statik.** Importlar `ast` ile okunur, analiz edilen kod çalıştırılmaz. Ham importlar blob
  SHA'sına göre önbelleğe alınır.
- **İki dilli.** Kural dosyası Türkçe veya İngilizce anahtar kabul eder; çıktı dili `--lang` veya
  `STRATUM_LANG` ile seçilir.

## Hızlı başlangıç

Python 3.11 veya üzeri ve Git gerekir.

```powershell
git clone https://github.com/zeeynepkaratas/Stratum
python -m pip install ./Stratum
```

Denetlemek istediğin depoda:

```powershell
stratum init --output stratum.yaml
stratum check --rules stratum.yaml --repo .
stratum analyze --rules stratum.yaml --repo . --format html --output stratum.html
```

`init` her alt paketi bir katman yapar ve iç katmanlardan (domain, servisler) dış katmanlara
(adaptörler, giriş noktaları) import yapılmasını yasaklar. Bu katı bir başlangıçtır; kullanmadan önce
gözden geçir.

## Kurallar

```yaml
surum: 1
paket_kokleri: ["src"]
katmanlar:
  Arayüz: ["stratum_demo.ui", "stratum_demo.ui.*"]
  Servis: ["stratum_demo.service", "stratum_demo.service.*"]
  Veri: ["stratum_demo.data", "stratum_demo.data.*"]
kurallar:
  - id: K1
    tur: yasak_bagimlilik
    kaynak_katman: Arayüz
    hedef_katman: Veri
    istisna_kaynak_moduller: []
    gerekce: "UI doğrudan veri katmanını tanımamalı."
    duzeltme: "Erişimi servis üzerinden yönlendir."
  - id: K2
    tur: dongu_yasagi
    gerekce: "Karşılıklı import değişimi zorlaştırır."
    duzeltme: "Bağımlılık yönünü değiştir."
```

Desenler `paket_kokleri` altındaki noktalı modül adlarıyla eşleştirilir. Hiç modül bulunamazsa veya
bir modül hiçbir katmanla eşleşmezse `check` temiz sonuç vermez ve `2` döndürür, çünkü hiçbir şeyle
eşleşmeyen bir kural sessizce geçer. Katmansız modüllere bilerek izin vermek için `--allow-unmatched`
kullan. İngilizce anahtarlar (`version`, `package_roots`, `layers`, `rules`, `type: forbidden_dependency | no_cycles`, …)
aynı şekilde çalışır; aynı dosyada iki dil karıştırılamaz.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `stratum analyze` | Geçmişi `--rev` revizyonuna kadar (varsayılan `HEAD`) oynatır; `--since` ve `--max-commits` ile daraltılır. Biçimler: `console`, `json`, `html`, `markdown`, `sarif`. |
| `stratum check` | Commit edilmiş `HEAD` görüntüsünü denetler. Çıkış kodu: temizse `0`, ihlal varsa `1`, hata veya eksik katman kapsamında `2`. `--sarif DOSYA`, `--summary DOSYA`. |
| `stratum init` | `HEAD` yapısından başlangıç kuralları yazar. `--output`, `--force`, `--lang`. |
| `stratum serve` | `127.0.0.1` üzerinde depo seçip kuralları düzenleyebileceğin ve raporu açabileceğin yerel form. |

Analiz komutları `--no-cache` ve `--lang tr|en` seçeneklerini destekler. Önbellek, deponun Git
dizinindeki `stratum-cache` klasöründedir. JSON çıktısı sürümlüdür (`schema_version: 1`): `history_complete`,
`commits`, `events`, `coverage` ve `warnings` alanlarını taşır.

## GitHub Action

Örnek iş akışı: [examples/workflows/stratum.yml](examples/workflows/stratum.yml). İhlal varsa iş
başarısız olur, çalıştırma sayfasında özet tablo görünür; code scanning etkinse her ihlal pull
request'te ilgili import satırında uyarı olarak görünür. Göreli `rules` yolu `repo` girdisine göre çözülür. Katman kapsamı eksikse iş `2` ile başarısız olur, özet bunu açıkça yazar ve SARIF üretilmez; böylece boş bir rapor açık uyarıları kapatmaz. Başka depoların Action'ı `zeeynepkaratas/Stratum@v1.1.2` gibi yayımlanmış
bir sürüm etiketiyle kullanabilmesi için depo herkese açık olmalıdır.

## Sekiz commit'lik demo

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --output reports/demo.html
stratum check --repo examples/demo_repo --rules demo.yaml
```

K1 yasak bağımlılığı 4. commit'te başlar ve 7. commit'te çözülür. K2 servis döngüsü 6. commit'te başlar
ve 8. commit'te çözülür. Son commit'te `check` çıkış kodu `0` döndürür. Farklı bir klasör için
`python examples/build_demo_repo.py YENI_KLASOR` kullan.

[Beklenen olaylar](examples/expected_events.json) · [Örnek konsol çıktısı](docs/demo-logs/console.txt) · [Örnek JSON raporu](docs/demo-logs/report.json) · [Örnek HTML raporu](reports/demo.html) · [Çevrimdışı tarayıcı kontrolü](docs/offline-report-check.md) · [Performans ölçümü](docs/performance.md)

![Sekiz commit'lik demo raporu](docs/screenshots/demo-html.png)

## Mimariyi kodla karşılaştırma

| UML | Kod | Kontrol |
|---|---|---|
| [Bileşen](docs/uml/component.puml) | [Portlar](src/stratum/application/ports.py), [CLI bileşimi](src/stratum/interface/main.py) | [Self-audit](tests/test_self_audit.py) |
| [Sınıf](docs/uml/class.puml) | [Domain modelleri](src/stratum/domain/models.py), [Kurallar](src/stratum/domain/rules) | [Kural motoru](tests/test_rule_engine.py) |
| [Sıra](docs/uml/sequence.puml) | [AnalysisService](src/stratum/application/analysis_service.py) | [Analiz akışı](tests/test_analysis_service.py) |
| [Durum](docs/uml/state.puml) | [ViolationTracker](src/stratum/application/violation_tracker.py) | [Olay geçişleri](tests/test_violation_tracker.py) |
| [Etkinlik](docs/uml/activity.puml) | [CommitImportReader](src/stratum/application/commit_import_reader.py), [DiskParseCache](src/stratum/infrastructure/disk_parse_cache.py) | [Önbellek ve dosya taşıma](tests/test_disk_cache.py) |
| [Kullanım durumu](docs/uml/use-case.puml) | [analyze, check, init](src/stratum/interface/main.py), [RuleScaffolder](src/stratum/application/rule_scaffold.py) | [Terminal](tests/test_cli.py), [Sekiz commit demo](tests/test_e2e_demo.py), [init](tests/test_rule_scaffold.py), [SARIF ve özet](tests/test_github_outputs.py) |

Stratum'un kendi kaynaklarını denetlemek için `stratum check --repo . --rules stratum.yaml --no-cache`
çalıştır. GitHub Actions, Linux ve Windows üzerinde testleri, bu komutu ve depodaki Action'ı çalıştırır.

[14 mimari karar](docs/adr) · [Analiz sınırları](docs/limitations.md) · [v1.0 teslim listesi](releases/v1.0/README.md) · [Sunum](docs/presentation/Stratum-v1.0-Sunum.pptx)

## Geliştirme

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -v
```

Stratum, Yazılım Tasarımı ve Mimarisi dersi için başladı; ders teslimi v1.0.2 sürümünde sabitlendi.

## Lisans

[MIT](LICENSE) © 2026 Zeynep Karataş
