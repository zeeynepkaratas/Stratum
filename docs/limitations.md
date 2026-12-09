
# Stratum - Sistem Sinirlari

## 1. Programlama Dili

Stratum v1.0.2 Python projelerini analiz eder.

Java, C#, JavaScript ve diger dillerin kaynak
kod analizi kapsam disindadir.

## 2. Statik Analiz

Stratum Python kodunu calistirmadan inceler.

AST araciligiyla Import ve ImportFrom
ifadelerini tespit eder.

Fonksiyon icindeki ve `TYPE_CHECKING` blogundaki statik
import ifadeleri de kaydedilir. Bu ifadelerin calisma
zamaninda yurutulecegi varsayilmaz.

Dinamik import, reflection ve calisma zamani
davranislarinin tamamini belirleyemez.

Bu nedenle bagimlilik grafi, calisma zamanindaki
butun iliskileri temsil etmek zorunda degildir.

## 3. Modul Cozumleme

Stratum yerel Python modullerini ve goreli
import iliskilerini cozumler.

Paket kokleri, __init__.py dosyalari ve
kaynak dosyalarinin konumu dikkate alinir.

Statik olarak belirsiz kalan importlar icin
yaniltici kesinlik iddiasinda bulunulmaz.

`from pkg import name` icin yerel alt modul varsa o secilir.
`pkg` bir paketse ve alt modul bulunamazsa arac bagimliligi
pakete kaydeder ve hedef secimini uyari olarak bildirir.
`pkg` bir Python dosyasina karsilik geliyorsa bagimlilik o
module yazilir. Katman kurallari incelenen goruntudeki
Python modullerini kullanir.

## 4. Git Gecmisi

v1.0.2'de first-parent commit gecmisi incelenir.

Tum Git dallarinin ortak tarihcesi (tam DAG)
analiz edilmez.

Merge commit'lerinin ana hat uzerindeki
dosya goruntuleri incelenebilir.

Ancak yan dallarin tum ara commit'lerinin
ayrica analiz edildigi iddia edilmez.

## 5. Baseline Siniri

Gecmis eksikse ilk secilen commit'te bulunan ihlaller
`baseline_present` olarak etiketlenir. Tam gecmisin
kok commit'indeki ihlaller `new` olarak raporlanir.

Bu ihlallerin gercekte ilk hangi commit'te
ortaya ciktigi kesin olarak bilinmeyebilir.

Kisitli tarih araliginda gecmis bilgisi
eksik oldugu acikca raporlanmalidir.

## 6. Dongu Kimligi

SCC icindeki modul uyeligi degistiginde
dongu grubunun kimligi de degisebilir.

Bu durumda eski grup cozulmus, yeni grup ise
ortaya cikmis olarak degerlendirilebilir.

Bu davranis bilinen bir tasarim siniridir.

## 7. Onbellek

Onbellek, dosya icerik kimligi (blob SHA)
ve ayristrici surumune bagli ham import
bilgilerini saklamak icin kullanilabilir.

Goreli importlarin modul yolu cozumlemesi,
ilgili commit ve proje baglaminda yapilmalidir.

## 8. Mimari Uygunluk

Sifir ihlal bulunmasi, tek basina projenin
kusursuz bir mimariye sahip oldugunu kanitlamaz.

Katman esleme kapsamasi kontrol edilmelidir.
`stratum check`, paket kokleri altinda hic modul
bulamazsa veya bir modul hicbir katmanla eslesmezse
temiz sonuc vermez ve `2` dondurur. Katmansiz modullere
bilerek izin vermek icin `--allow-unmatched` kullanilir.
`analyze` kapsami her commit icin raporlar.

Bilerek eklenen bir yasak bagimliligin
Stratum tarafindan tespit edilebildigi
ayrica test edilmelidir.

## 9. Kapsam Disi Ozellikler

- Otomatik kaynak kodu duzeltme
- Yapay zeka ile duzeltme onerisi
- Internete acik web sunucusu ve barindirma
- Buyuk dagitik depo analizi
- Coklu programlama dili
- Tum Git DAG gecmisi
- Calisma zamani cagri grafi

## 10. Dogrulama Durumu

Bu belgedeki davranislar v1.0.2 koduyla uyumludur.
Sinirlarin dogrulandigi testler ADR'lerin
Dogrulama bolumlerinde ve
[izlenebilirlik matrisinde](traceability.md) listelenir.

## 11. v1.1 Eklemelerinin Sinirlari

- `stratum init` yalnizca `HEAD` commit'indeki dosya yollarina bakar.
  Katman sirasini paket adlarindan tahmin eder
  (domain, services, adapters, entrypoints gibi).
  Adlari taninmayan katmanlar icin kural onermez.
  data, db, storage, persistence ve repositories gibi veri erisimi
  adlari bilerek siralanmaz; bu katmanlarin yonu elle yazilmalidir.
  Onerilen kurallar katidir; kullanmadan once gozden gecirilmelidir.
- SARIF ciktisi yalnizca son commit'teki aktif ihlalleri icerir.
  Pull request'te satir uyarisi gorunmesi icin depoda
  GitHub code scanning kullanilabilir olmalidir.
- HTML raporundaki dil dugmesi yalnizca arayuz metinlerini degistirir.
  Kural kimlikleri, gerekce ve duzeltme metinleri
  YAML dosyasinda yazildigi dilde kalir.
- Bolum 10'daki dogrulama ifadesi v1.0.2 teslimi icindir.
  v1.1 davranislari ADR-12, ADR-13 ve ADR-14'te
  ve ilgili testlerde belgelenir.
