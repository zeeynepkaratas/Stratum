
# ADR-02: Portlar ve Bagimliliklarin Tersine Cevrilmesi

## Durum

Kabul edildi (tasarim karari).

## Baglam

Stratum, Git depolarini ve Python kaynak kodlarini
incelemek icin dis teknolojiler kullanacaktir.

Bu teknolojiler arasinda GitPython, Python AST
ve PyYAML bulunmaktadir.

Analiz mantiginin bu teknolojilerin somut
uygulamalarina dogrudan bagimli olmasi,
test edilebilirligi ve degistirilebilirligi azaltir.

## Karar

Stratum'da Dependency Inversion Principle (DIP)
uygulanacaktir.

Application katmani dis sistemlerle iletisim
kurarken somut altyapi siniflari yerine
port sozlesmelerini kullanacaktir.

Portlar application/ports.py dosyasinda
tanimlanacaktir.

Temel portlar:

- CommitSource
- ImportExtractor
- RuleSource
- ParseCache
- Reporter

Infrastructure katmanindaki adaptorler,
ilgili port sozlesmelerini uygulayacaktir.

Ornek:

CommitSource portu, Git gecmisinden veri
alinmasini tanimlar.

GitCommitSource adaptoru, bu islemi
GitPython kullanarak gerceklestirir.

AnalysisService, GitPython siniflarini
dogrudan kullanmak yerine CommitSource
sozlesmesiyle calisir.

CLI icindeki Composition Root, gercek
adaptor nesnelerini olusturur ve gerekli
bilesenlere baglar.

## Bagimlilik Kurallari

- Application, Domain modellerini kullanabilir.
- Application, kendi port sozlesmelerine dayanir.
- Application, somut Infrastructure siniflarini
  dogrudan kullanmaz.
- Infrastructure, Application portlarini uygulayabilir.
- Infrastructure, Domain modellerini kullanabilir.
- Domain, Application ve Infrastructure'a bagimli olmaz.
- CLI, nesnelerin olusturulup baglanmasini yonetebilir.

## Degerlendirilen Alternatifler

1. AnalysisService icinde dogrudan GitPython kullanmak.

   Daha az baslangic kodu gerektirir ancak
   teknolojik bagimliligi artirir.

2. Port ve adaptor yaklasimi kullanmak.

   Daha fazla soyutlama gerektirir fakat
   test edilebilirligi ve degistirilebilirligi
   destekler.

Secilen yaklasim ikinci secenektir.

## Sonuclar

Olumlu:
- Git erisim teknolojisi degistirilebilir.
- Analiz mantigi altyapidan ayrilabilir.
- Testlerde gercek Git deposu yerine
  test uyarlamalari kullanilabilir.
- Temel is kurallari korunabilir.

Olumsuz:
- Ek sozlesmeler ve adaptorler gerekir.
- Bilesenleri birbirine baglama islemi gerekir.
- Yanlis soyutlama tasarimi gereksiz karmasiklik
  olusturabilir.

## Dogrulama

Ileriki fazlarda:

- AnalysisService gercek Git deposu olmadan
  test edilebilmelidir.
- CommitSource icin alternatif test uygulamasi
  kullanilabilmelidir.
- Git erisim uygulamasi degistirildiginde
  Domain ve Application kodlari degismemelidir.

Bu belge uygulama oncesi mimari tasarimi tanimlar.
