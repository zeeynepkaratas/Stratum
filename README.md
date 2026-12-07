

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

Faz 3 — Domain modelleri, port sözleşmeleri, Python import çıkarımı ve yerel modül çözümleme hazır. CLI yardım komutu çalışıyor.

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

### Testleri çalıştırma

```powershell
python -m pytest -v
```

Not: Mimari analiz özellikleri geliştirme aşamasındadır.

