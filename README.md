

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

Faz 8 — `stratum analyze` ve `stratum check` çalışıyor. Analiz, Git geçmişinde YAML kurallarını uygular ve ihlal olaylarını konsol veya JSON olarak raporlar.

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

### Testleri çalıştırma

```powershell
python -m pytest -v
```
