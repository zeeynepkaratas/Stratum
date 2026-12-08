# ADR-13 — YAML ve raporlarda iki dilli sözlük

## Durum

Kabul edildi ve v1.1'de uygulandı.

## Bağlam

v1.0 kural dosyası yalnızca Türkçe anahtarlar (`surum`, `katmanlar`, `kurallar`, `tur` …) kabul ediyordu ve tüm çıktılar Türkçeydi. Proje ders teslimi dışında GitHub'da da kullanılacağı için İngilizce okuyan geliştiricilerin aynı aracı kural dosyasını çevirmeden kullanabilmesi gerekiyor. Mevcut Türkçe dosyalar da bozulmamalı.

## Karar

- `YamlRuleSource`, iki anahtar sözlüğü tanır: `tr` (`surum`, `paket_kokleri`, `katmanlar`, `kurallar`, `id`, `tur`, `gerekce`, `duzeltme`, `kaynak_katman`, `hedef_katman`, `istisna_kaynak_moduller`) ve `en` (`version`, `package_roots`, `layers`, `rules`, `id`, `type`, `reason`, `fix`, `source_layer`, `target_layer`, `except_source_modules`). Kural türleri de iki adla kayıtlıdır: `yasak_bagimlilik` / `forbidden_dependency`, `dongu_yasagi` / `no_cycles`.
- Sözlük, kök anahtarlardan belirlenir. Aynı belgede iki dili karıştırmak yükleme hatasıdır; böylece yazım hatası yüzünden bir alanın sessizce yok sayılması engellenir.
- Arayüz metinleri `interface/reporters/messages.py` içinde toplanır. `--lang tr|en` seçeneği veya `STRATUM_LANG` ortam değişkeni dili seçer; varsayılan Türkçedir.
- HTML raporu iki dilin metinlerini birlikte taşır ve TR/EN düğmesiyle çevrimdışı olarak değişir. Seçim `localStorage` içinde saklanır.
- Kural kimlikleri, gerekçe ve düzeltme metinleri kullanıcı verisidir; çevrilmez.

## Değerlendirilen alternatifler

- Yalnızca İngilizceye geçmek: v1.0 teslim dosyalarını ve testlerini bozar.
- gettext katalogları: iki dil ve birkaç düzine metin için ek araç zinciri gerektirir.
- Anahtar karıştırmaya izin vermek: `reason` yerine `gerekçe` gibi yazım hataları sessizce kaybolur.

## Sonuçlar

Var olan Türkçe kural dosyaları değişmeden çalışır. İngilizce dosyalar aynı doğrulamadan geçer ve hata mesajları hangi sözlüğün beklendiğini belirtir. Konsol çıktısının Türkçe biçimi testlerle sabitlenmiştir; İngilizce çıktı `tests/test_github_outputs.py` içinde ayrıca doğrulanır.
