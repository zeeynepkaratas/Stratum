# ADR-11 — YAML kural türlerini açık kayıtla oluşturmak

## Durum

Kabul edildi ve Faz 5'te uygulandı.

## Bağlam

YAML dosyası hem katmanları hem de çalıştırılacak kural türlerini tanımlar. Kural motoru, dosya biçiminden ve kural nesnelerinin nasıl oluşturulduğundan bağımsız çalışır.

## Karar

`YamlRuleSource` şema sürümünü, zorunlu alanları, kural kimliklerini ve katman adlarını doğrular. Adaptördeki açık kayıt, `tur` değerini bir fabrika fonksiyonuna bağlar. Fabrika alanları kontrol eder ve bir `GraphRule` nesnesi döndürür. Kural motoru, bu nesneleri ortak `evaluate()` sözleşmesiyle çalıştırır.

Katman desenleri harf duyarlı eşleştirilir. Aynı desen iki katmanda tanımlanırsa yükleme hata verir. Farklı desenler aynı yerel modülle eşleşirse kapsam kontrolü hata verir ve katman isimlerini gösterir. Tek bir katmana bağlanamayan, hiçbir desenle eşleşmemiş modüller kapsam sonucunda listelenir.

## Değerlendirilen alternatifler

- Kural türlerini `RuleEngine` içinde koşullarla oluşturmak, YAML şemasını uygulama akışına bağlar.
- Modülleri otomatik keşfetmek, iki kural için ek kurulum ve hata ayıklama maliyeti getirir.

## Sonuçlar

Yeni tür için bir kural uygulaması ve bir fabrika kaydı eklenir. Yapılandırma hataları analiz başlamadan bildirilir. Katman kuralları yalnızca eşleşen modüllere uygulandığı için eksik kapsam bir kuralı sessizce devre dışı bırakabilir. Bu nedenle `check`, hiç modül bulunamadığında veya katmansız modül kaldığında temiz sonuç vermez ve `2` döndürür. Bu davranış `test_cli.py` içinde yanlış paket kökü, desen yazım hatası ve katmansız modül üzerinden kurulan dolaylı bağımlılık ile doğrulanır. Farklı desenlerin aynı modüle denk geldiği durum, ilgili commit'in modül listesiyle belirlenir.
