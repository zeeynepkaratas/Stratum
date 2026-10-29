
# ADR-01: Analiz İşlem Hattı Mimarisi

## Durum

Kabul edildi (tasarım kararı).

## Bağlam

Stratum, Python projelerinin Git geçmişini inceleyerek
mimari ihlalleri tespit edecektir.

Analiz sırasında birbirinden farklı işlemler yapılır:

- Git commit bilgilerinin okunması
- Python import ifadelerinin çıkarılması
- Modül bağımlılıklarının çözümlenmesi
- Bağımlılık grafının oluşturulması
- Mimari kuralların değerlendirilmesi
- İhlal geçmişinin izlenmesi
- Raporların üretilmesi

Bu işlemlerin tek bir büyük sınıfta toplanması,
sistemin test edilmesini ve değiştirilmesini zorlaştırır.

## Karar

Stratum'da analiz süreci aşamalı bir işlem hattı
(Pipeline / Pipe-and-Filter) olarak tasarlanacaktır.

Genel işlem sırası:

CommitSource
  -> ImportExtractor
  -> ModuleResolver
  -> GraphBuilder
  -> RuleEngine
  -> ViolationTracker
  -> Reporters

Her analiz aşamasının belirli bir sorumluluğu olacaktır.

AnalysisService, aşamalar arasındaki iş akışını yönetecektir.

Bir commit'in analizi, önceki commit'in ihlal geçmişine
doğrudan bağımlı olmadan yürütülecektir.

İhlallerin commit'ler arasındaki yaşam döngüsü
ViolationTracker tarafından takip edilecektir.

## Değerlendirilen Alternatifler

1. Bütün analiz işlemlerini tek sınıfta toplamak.
   Bu yaklaşım başlangıçta basit görünebilir fakat
   sorumlulukları birbirine karıştırır.

2. Tamamen durumsuz bir işlem hattı kullanmak.
   Bu yaklaşım tek commit analizine uygundur fakat
   ihlallerin geçmişini takip etmek için yeterli değildir.

3. Durumsuz analiz aşamaları ve durumlu takipçi kullanmak.
   Seçilen yaklaşım budur.

## Sonuçlar

Olumlu:
- Her aşama ayrı ayrı test edilebilir.
- Sorumluluklar açık biçimde ayrılır.
- Analiz aşamaları daha kolay değiştirilebilir.
- İhlal geçmişi merkezi olarak yönetilebilir.

Olumsuz:
- Bileşen sayısı artar.
- Aşamalar arasında veri aktarımı gerekir.
- Bileşenlerin koordinasyonu dikkatli tasarlanmalıdır.

## Doğrulama

İleriki fazlarda:
- Her analiz aşaması ayrı test edilecektir.
- AnalysisService iş akışı test edilecektir.
- İhlal geçmişi ViolationTracker testleriyle
  doğrulanacaktır.

Bu ADR bir tasarım kararıdır.
İlgili uygulama kodları henüz tamamlanmamıştır.
