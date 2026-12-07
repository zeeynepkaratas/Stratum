
# Stratum - Sistem Sinirlari

## 1. Programlama Dili

Stratum'un ilk surumu Python projelerini analiz eder.

Java, C#, JavaScript ve diger dillerin kaynak
kod analizi kapsam disindadir.

## 2. Statik Analiz

Stratum Python kodunu calistirmadan inceler.

AST araciligiyla Import ve ImportFrom
ifadelerini tespit etmeyi hedefler.

Fonksiyon icindeki ve `TYPE_CHECKING` blogundaki statik
import ifadeleri de kaydedilir. Bu ifadelerin calisma
zamaninda yurutulecegi varsayilmaz.

Dinamik import, reflection ve calisma zamani
davranislarinin tamamini belirleyemez.

Bu nedenle bagimlilik grafi, calisma zamanindaki
butun iliskileri temsil etmek zorunda degildir.

## 3. Modul Cozumleme

Stratum yerel Python modullerini ve goreli
import iliskilerini cozumlemeyi hedefler.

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

Ilk surumde first-parent commit gecmisi incelenir.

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

Bilerek eklenen bir yasak bagimliligin
Stratum tarafindan tespit edilebildigi
ayrica test edilmelidir.

## 9. Kapsam Disi Ozellikler

- Otomatik kaynak kodu duzeltme
- Yapay zeka ile duzeltme onerisi
- Canli web sunucusu
- Buyuk dagitik depo analizi
- Coklu programlama dili
- Tum Git DAG gecmisi
- Calisma zamani cagri grafi

## 10. Dogrulama Durumu

Bu belgede belirtilen davranislar tasarim
hedefleri ve bilinen sinirlardir.

Analiz motoru tamamlandikca sinirlar
ve test sonuclari yeniden gozden gecirilecektir.
