

# Stratum

Python projelerinde mimari erozyonu analiz eden bir araç.

## Projenin Amacı

Stratum, Python projelerinin Git geçmişini inceleyerek mimari kural ihlallerinin ne zaman ortaya çıktığını, nasıl değiştiğini ve nasıl düzeltilebileceğini gösterir.

## Planlanan Özellikler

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

Faz 10 — Sekiz commitlik demonun konsol, JSON ve çevrimdışı HTML raporları hazır. HTML raporunda commit seçerek bağımlılık grafı ve kaynak kanıtı incelenebilir.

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

```powershell
stratum analyze --repo DEPO_YOLU --rules KURALLAR.yaml
stratum analyze --repo DEPO_YOLU --rules KURALLAR.yaml --format json --output rapor.json
stratum check --repo DEPO_YOLU --rules KURALLAR.yaml
```

Katman ve kural tanımları için [demo.yaml](demo.yaml) dosyasını kullan. Desenleri hedef deponun Python paketlerine göre düzenle.

- `analyze` seçilen Git revizyonuna kadar first-parent geçmişini okur. `--rev`, `--since` ve `--max-commits` ile aralığı daraltabilirsin. `--since` için ISO-8601 tarih veya saat gir. Saat dilimi belirtilmezse UTC kullanılır.
- `check` deponun commit edilmiş `HEAD` görüntüsünü inceler. Çıkış kodu temizse `0`, aktif ihlal varsa `1`, hata varsa `2` olur.
- Her iki komut da `--no-cache` seçeneğini destekler. Varsayılan önbellek, deponun Git meta veri dizinindeki `stratum-cache` klasörüdür.
- JSON şeması sürüm `1` ile `schema_version`, `history_complete`, `commits`, `events`, `coverage` ve `warnings` alanlarını taşır. Olay ve kapsam kayıtları `commit_sha` ile commit'e bağlanır.

### Sekiz commitlik demo

Projenin kök dizininde çalıştır:

```powershell
python examples/build_demo_repo.py
stratum analyze --repo examples/demo_repo --rules demo.yaml
stratum analyze --repo examples/demo_repo --rules demo.yaml --format json --output rapor.json
stratum analyze --repo examples/demo_repo --rules demo.yaml --format html --output reports/demo.html
stratum check --repo examples/demo_repo --rules demo.yaml
```

K1 yasak bağımlılığı 4. commit'te başlar ve 7. commit'te çözülür. K2 servis döngüsü 6. commit'te başlar ve 8. commit'te çözülür. Son commit'te `check` çıkış kodu `0` döndürür. Farklı bir klasör için `python examples/build_demo_repo.py YENI_KLASOR` kullan.

[Beklenen olaylar](examples/expected_events.json) · [Örnek konsol çıktısı](docs/demo-logs/console.txt) · [Örnek JSON raporu](docs/demo-logs/report.json) · [Örnek HTML raporu](reports/demo.html) · [Çevrimdışı tarayıcı kontrolü](docs/offline-report-check.md) · [Performans ölçümü](docs/performance.md)

### Testleri çalıştırma

```powershell
python -m pytest -v
```
