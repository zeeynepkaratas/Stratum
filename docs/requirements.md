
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
| F11 | Konsol, JSON ve planlı HTML raporu üretme |
| F12 | Stratum'un kendi mimarisini denetleme |

## 3. Kapsam Dışı Özellikler

İlk sürümde aşağıdakiler geliştirilmeyecektir:

- Python dışındaki programlama dillerinin analizi
- Dinamik import ve çalışma zamanı çağrı analizi
- Otomatik kod düzeltme
- Tüm Git dallarının ortak geçmişini analiz etme
- Yapay zekâ ile öneri oluşturma
- Flask veya başka bir canlı web sunucusu
- Çok büyük ve dağıtık depoların analizi

## 4. Başarı Ölçütleri

- Mimari ihlal doğru commit'te tespit edilmelidir.
- Çözülen ihlal doğru commit'te kapanmalıdır.
- Her ihlalde gerekçe ve düzeltme önerisi bulunmalıdır.
- Hatalı yapılandırmalar anlaşılır hata vermelidir.
- Otomatik testler başarıyla geçmelidir.
- Stratum'un kendi mimarisi de denetlenebilmelidir.

## 5. Geliştirme Durumu

Bu belge hedeflenen davranışları tanımlar.
Mimari analiz motoru henüz geliştirilmemiştir.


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
```

`Ctrl + S` ile kaydet.

## 4. Burada aslında ne yaptık?

Stratum için beş gerçek kullanım amacı belirledik.

Bunları ileride oluşturacağımız UML **Use Case (Kullanım Durumu) diyagramında** da kullanacağız.

Şu bağlantıyı aklında tut:

<box border radius="lg" padding={3} gap={2} align="center">
  <box background="surface-secondary" padding={3} radius="md" width="100%" align="center">
    **U2 — Kullanıcı Hikâyesi**

    <text color="secondary" size="xs">İhlalin ortaya çıktığı commit'i bulmak</text>
  </box>
  <icon name="arrow-down" color="tertiary"/>
  <box background="surface-secondary" padding={3} radius="md" width="100%" align="center">
    **F02, F03, F04, F08, F09 — Gereksinimler**

    <text color="secondary" size="xs">Bu özelliği gerçekleştirmek için gereken davranışlar</text>
  </box>
  <icon name="arrow-down" color="tertiary"/>
  <box background="surface-secondary" padding={3} radius="md" width="100%" align="center">
    **Kod ve otomatik testler**

    <text color="secondary" size="xs">İleriki fazlarda yazılacak ve doğrulanacak</text>
  </box>
</box>

Bu ilişkiye **gereksinim izlenebilirliği** deniyor. Yani geliştirdiğimiz her önemli özelliğin bir ihtiyaca dayanmasını ve testle doğrulanabilmesini sağlıyoruz.

Şimdilik kabul kriterleri hedeflerimizdir; program henüz bu analizleri yapamıyor.

