
# Stratum - Yazılım Gereksinimleri

## 1. Projenin Amacı

Stratum, Python projelerinin Git geçmişini inceleyerek
mimari kural ihlallerini tespit eden, bu ihlallerin
zaman içindeki değişimini izleyen ve anlaşılır
raporlar üreten bir yazılım analiz aracıdır.

## 2. İşlevsel Gereksinimler

| Kod | Gereksinim |
|---|---|
| F01 | Git deposunu ve revizyon aralığını doğrulama |
| F02 | First-parent commit geçmişini sıralama |
| F03 | Python dosyalarını ve blob SHA bilgilerini okuma |
| F04 | AST ile import ifadelerini çıkarma |
| F05 | Python modül adlarını ve göreli importları çözme |
| F06 | Harici bağımlılıkları analiz dışında bırakma |
| F07 | YAML kurallarıyla katman eşleştirme |
| F08 | Yasak bağımlılıkları ve SCC döngülerini bulma |
| F09 | İhlallerin yaşam döngüsünü takip etme |
| F10 | Gerekçe, kanıt ve düzeltme önerisi sunma |
| F11 | Konsol, JSON ve çevrimdışı HTML raporu üretme |
| F12 | Stratum'un kendi mimarisini denetleme |

## 3. Kapsam Dışı Özellikler

İlk sürümde aşağıdakiler geliştirilmeyecektir:

- Python dışındaki programlama dillerinin analizi
- Dinamik import ve çalışma zamanı çağrı analizi
- Otomatik kod düzeltme
- Tüm Git dallarının ortak geçmişini analiz etme
- Yapay zekâ ile öneri oluşturma
- İnternete açık web sunucusu veya barındırma
- Çok büyük ve dağıtık depoların analizi

## 4. Başarı Ölçütleri

- Mimari ihlal doğru commit'te tespit edilmelidir.
- Çözülen ihlal doğru commit'te kapanmalıdır.
- Her ihlalde gerekçe ve düzeltme önerisi bulunmalıdır.
- Hatalı yapılandırmalar anlaşılır hata vermelidir.
- Otomatik testler başarıyla geçmelidir.
- Stratum'un kendi mimarisi de denetlenebilmelidir.

## 5. Geliştirme Durumu

v1.0.2 sürümünde F01-F12 gereksinimlerinin tamamı
uygulanmış ve otomatik testlerle doğrulanmıştır.
Gereksinim, bileşen ve test eşleşmeleri
[izlenebilirlik matrisinde](traceability.md) yer alır.


## 6. Kullanıcı Hikâyeleri

### U1 - Mimari Kural Tanımlama

Bir geliştirici olarak YAML dosyasında mimari kurallar
tanımlamak istiyorum. Böylece projemin hangi bağımlılık
kurallarına uyması gerektiğini belirleyebilirim.

İlgili gereksinimler: F07, F08

Kabul kriterleri:
- Geçerli YAML kuralları okunabilmelidir.
- Eksik veya hatalı kural anlaşılır hata vermelidir.

### U2 - İhlalin Ortaya Çıktığı Commit'i Bulma

Bir geliştirici olarak mimari ihlallerin hangi commit'te
ortaya çıktığını görmek istiyorum. Böylece mimarinin
ne zaman bozulduğunu anlayabilirim.

İlgili gereksinimler: F02, F03, F04, F08, F09

Kabul kriterleri:
- Demo deposunda K1 ihlali 4. commit'te bulunmalıdır.
- K2 döngü ihlali 6. commit'te bulunmalıdır.

### U3 - İhlali Anlama

Bir geliştirici olarak mimari ihlalin neden yanlış
olduğunu öğrenmek istiyorum. Böylece sorunu
nasıl düzelteceğimi anlayabilirim.

İlgili gereksinimler: F04, F10, F11

Kabul kriterleri:
- İhlalin nedeni açıklanmalıdır.
- Düzeltme önerisi gösterilmelidir.
- Kaynak dosya ve satır bilgisi bulunmalıdır.

### U4 - İhlalin Çözülmesini Takip Etme

Bir geliştirici olarak yaptığım düzeltmeden sonra
ihlalin durumunu görmek istiyorum. Böylece
mimari sorunun çözülüp çözülmediğini doğrulayabilirim.

İlgili gereksinimler: F09, F11

Kabul kriterleri:
- K1 ihlali 7. commit'te çözülmüş görünmelidir.
- K2 ihlali 8. commit'te çözülmüş görünmelidir.
- Yeniden ortaya çıkan ihlal ayırt edilmelidir.

### U5 - Otomatik Mimari Kontrol

Bir geliştirici olarak projemin mimarisini otomatik
kontrol etmek istiyorum. Böylece yeni değişikliklerin
mimari kuralları bozup bozmadığını öğrenebilirim.

İlgili gereksinimler: F08, F12

Kabul kriterleri:
- Temiz projede kontrol başarılı olmalıdır.
- Aktif ihlal varsa kontrol başarısız olmalıdır.
- Hatalı yapılandırma ayrı bir hata olarak bildirilmelidir.

## 7. Kalite senaryoları

| Nitelik | Senaryo ve hedef |
|---|---|
| Test edilebilirlik | Bellek içi bir `CommitSource` verilen `AnalysisService`, Git deposu açmadan iki commit'i işler ve beklenen olayları üretir. |
| Genişletilebilirlik | Yeni bir kural türü, bir `GraphRule` uygulaması ve yapılandırma kaydı eklenerek çalıştırılır. `RuleEngine` ve `AnalysisService` kaynak dosyalarında değişiklik gerekmez. |
| Tekrar üretilebilirlik | Aynı commit'ler ve kurallarla önbellek açık ve kapalı çalıştırıldığında JSON raporları eşit olur. |
| Açıklanabilirlik | Demodaki her ihlal olayı kural kimliği, gerekçe, düzeltme önerisi ve en az bir dosya/satır kanıtı taşır. Çözülme olayı son kanıtı korur. |
| Performans | 200 commitlik örnekte aynı ortamda üç soğuk ve üç sıcak çalıştırmanın medyanı ölçülür. Sıcak önbellek için hedef en az %20 hızlanmadır. |

