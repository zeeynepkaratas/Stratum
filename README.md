# Stratum

Python projelerinde mimari erozyonu analiz eden bir araç.

## Projenin Amacı

Stratum, Python projelerinin Git geçmişini inceleyerek mimari kural ihlallerinin ne zaman ortaya çıktığını, nasıl değiştiğini ve nasıl düzeltilebileceğini gösterir.

## Özellikler

- Python import bağımlılıklarını analiz etme

- YAML ile mimari kurallar tanımlama

- Git geçmişini commit bazında inceleme

- Mimari ihlalleri takip etme

- Konsol, JSON ve HTML raporları oluşturma

## Kullanılan Teknolojiler

- Python

- Git

- PyYAML

- pytest

- GitPython

## Proje Durumu

v1.0.2 — Sekiz commitlik demo, konsol/JSON/çevrimdışı HTML raporları ve Stratum'un kendi mimarisini denetleyen kurallar hazır.

Analiz statiktir. Fonksiyon içindeki ve `TYPE_CHECKING` altındaki import ifadeleri görülür. Dinamik import çağrıları kapsam dışıdır.

## Kurulum

Python 3.11 veya üzeri ve Git gereklidir.

### Sanal ortam oluşturma

```powershell
python -m venv .venv
```

### Sanal ortamı etkinleştirme

```powershell
.\.venv\Scripts\Activate.ps1
```

### Gerekli paketleri yükleme

```powershell
python -m pip install -e ".[dev]"
```

### Stratum'u çalıştırma

```powershell
stratum --help
```

### Bir Git deposunu analiz etme

Yerel analiz ekranını `stratum serve` ile başlat ve terminalde yazan bağlantıyı aç. Ekranda depo yolunu ve commit sınırını girip YAML kurallarını düzenleyebilirsin. Örnek depo hazırsa **Demoyu aç** seçeneğini kullan. Rapor en çok aktif ihlalin göründüğü commit’te açılır ve zaman çizelgesinden diğer commit’lere geçilir. Arayüz `127.0.0.1` adresinde çalışır ve formdaki YAML’ı geçici dosyada kullanır.

```powershell
stratum analyze --repo DEPO_YOLU --rules KURALLAR.yaml
stratum analyze --repo DEPO_YOLU --rules KURALLAR.yaml --format json --output rapor.json
stratum check --repo DEPO_YOLU --rules KURALLAR.yaml
```

Katman ve kural tanımları için [demo.yaml](demo.yaml) dosyasını kullan. Desenleri hedef deponun Python paketlerine göre düzenle.

- `analyze` seçilen Git revizyonuna kadar first-parent geçmişini okur. `--rev`, `--since` ve `--max-commits` ile aralığı daraltabilirsin. `--since` için ISO-8601 tarih veya saat gir. Saat dilimi belirtilmezse UTC kullanılır.
- `check` deponun commit edilmiş `HEAD` görüntüsünü inceler. Çıkış kodu temizse `0`, aktif ihlal varsa `1`, hata varsa `2` olur. Paket kökleri altında hiç modül bulunamazsa veya bir modül hiçbir katmanla eşleşmezse kurallar sessizce devre dışı kalabileceği için `check` temiz sonuç vermez ve `2` döndürür. Katmansız modüllere bilerek izin vermek için `--allow-unmatched` kullan.
- Her iki komut da `--no-cache` seçeneğini destekler. Varsayılan önbellek, deponun Git meta veri dizinindeki `stratum-cache` klasörüdür.
- JSON şeması sürüm `1` ile `schema_version`, `history_complete`, `commits`, `events`, `coverage` ve `warnings` alanlarını taşır. Olay ve kapsam kayıtları `commit_sha` ile commit'e bağlanır.

### Sekiz commitlik demo

Projenin kök dizininde çalıştır:

```powershell
python examples/build_demo_repo.py --report-dir examples/demo_repo/reports
```

Bu komut depoyu ve üç raporu üretir. Komutları ayrı ayrı çalıştırmak için:

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml
stratum analyze --repo examples/demo_repo --rules demo.yaml --format json --output rapor.json
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --output reports/demo.html
stratum check --repo examples/demo_repo --rules demo.yaml
```

K1 yasak bağımlılığı 4. commit'te başlar ve 7. commit'te çözülür. K2 servis döngüsü 6. commit'te başlar ve 8. commit'te çözülür. Son commit'te `check` çıkış kodu `0` döndürür. Farklı bir klasör için `python examples/build_demo_repo.py YENI_KLASOR` kullan.

[Beklenen olaylar](examples/expected_events.json) · [Örnek konsol çıktısı](docs/demo-logs/console.txt) · [Örnek JSON raporu](docs/demo-logs/report.json) · [Örnek HTML raporu](reports/demo.html) · [Çevrimdışı tarayıcı kontrolü](docs/offline-report-check.md) · [Performans ölçümü](docs/performance.md)

### Mimariyi kodla karşılaştırma

| UML | Kod | Kontrol |
|---|---|---|
| [Bileşen](docs/uml/component.puml) | [Portlar](src/stratum/application/ports.py), [CLI bileşimi](src/stratum/interface/main.py) | [Self-audit](tests/test_self_audit.py) |
| [Sınıf](docs/uml/class.puml) | [Domain modelleri](src/stratum/domain/models.py), [Kurallar](src/stratum/domain/rules) | [Kural motoru](tests/test_rule_engine.py) |
| [Sıra](docs/uml/sequence.puml) | [AnalysisService](src/stratum/application/analysis_service.py) | [Analiz akışı](tests/test_analysis_service.py) |
| [Durum](docs/uml/state.puml) | [ViolationTracker](src/stratum/application/violation_tracker.py) | [Olay geçişleri](tests/test_violation_tracker.py) |
| [Etkinlik](docs/uml/activity.puml) | [CommitImportReader](src/stratum/application/commit_import_reader.py), [DiskParseCache](src/stratum/infrastructure/disk_parse_cache.py) | [Önbellek ve dosya taşıma](tests/test_disk_cache.py) |
| [Kullanım durumu](docs/uml/use-case.puml) | [analyze ve check](src/stratum/interface/main.py) | [Terminal](tests/test_cli.py), [Sekiz commit demo](tests/test_e2e_demo.py) |

Stratum'un kendi kaynaklarını denetlemek için `stratum check --repo . --rules stratum.yaml --no-cache` çalıştır. GitHub Actions, Linux ve Windows üzerinde testleri ve bu komutu çalıştırır. Testte oluşturulan geçici dalda kasıtlı Domain → Infrastructure importu `SA02` kuralını ve çıkış kodu `1`i tetikler. Temiz depoda kapsamın tam olduğu ayrıca doğrulanır.

[11 mimari karar](docs/adr) · [Analiz sınırları](docs/limitations.md) · [Teslim listesi](releases/v1.0/README.md) · [Sunum](docs/presentation/Stratum-v1.0-Sunum.pptx)

### Testleri çalıştırma

```powershell
python -m pytest -v
```
