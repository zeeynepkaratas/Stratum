
# Stratum - Kurulum Notları

## Geliştirme Ortamı

- İşletim Sistemi: Windows
- Python: 3.13.5
- Git: 2.53.0
- VS Code: 1.133.0
- Terminal: PowerShell
- Sanal Ortam: .venv

## Projenin Kurulumu

Sanal ortam oluşturma:

```powershell
python -m venv .venv
```

Sanal ortamı etkinleştirme:

```powershell
.\.venv\Scripts\Activate.ps1
```

Bağımlılıkları yükleme:

```powershell
python -m pip install -e ".[dev]"
```

## Doğrulama

```powershell
stratum --help
python -m pytest -v
```

## Karşılaşılan Sorunlar

1. PowerShell ve CMD klasör oluşturma komutları farklılık gösterdi. PowerShell'de New-Item kullanıldı.
2. pyproject.toml yanlış klasöre oluşturulmuştu. Projenin ana klasörüne taşındı.
3. stratum komutu tanınmadı. pyproject.toml dosyasına project.scripts bölümü eklendi.
4. main.py bulunamadı. Giriş noktası dosyası oluşturularak sorun çözüldü.

## Mevcut Durum (v1.0.1)

- Python sanal ortamı ve Stratum paketi kurulabiliyor.
- `stratum analyze` ve `stratum check` komutları çalışıyor.
- Otomatik testlerin tamamı yerelde ve CI'da geçiyor.
- Sekiz commitlik demo ve konsol, JSON ve HTML raporları üretilebiliyor.

Kurulum sonrasında `pip show stratum-arch` sürümü `1.0.1` göstermelidir.
Eski bir sürüm görünüyorsa `python -m pip install -e ".[dev]"` komutunu yeniden çalıştırın.
