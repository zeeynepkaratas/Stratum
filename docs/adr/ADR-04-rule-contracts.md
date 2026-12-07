
# ADR-04: EdgePredicate ve GraphRule Ayrimi

## Durum

Kabul edildi (tasarim karari).

## Baglam

Stratum farkli mimari kurallari destekleyecektir.

Bazi kurallar tek bir modul bagimliligini
kontrol ederken, bazilari butun bagimlilik
grafinin incelenmesini gerektirir.

Bu iki sorumlulugun ayni sozlesmede birlestirilmesi,
kural motorunun anlasilmasini zorlastirabilir.

## Karar

Iki ayri sozlesme kullanilacaktir.

### EdgePredicate

Tek bir ModuleDependency iliskisini degerlendirir.

Temel davranis:

matches(edge, context) -> bool

Sonuc True veya False olur.

EdgePredicate icin mantiksal birlestirme
islemleri desteklenecektir:

- And
- Or
- Not

Ornek:
Kaynak katman arayuz ise
VE hedef katman veri ise
VE kaynak modul istisna degilse
kosul saglanir.

### GraphRule

Butun DependencyGraph uzerinde
mimari kural degerlendirmesi yapar.

Temel davranis:

evaluate(graph) -> ViolationCandidate koleksiyonu

GraphRule sifir veya daha fazla
ihlal adayi uretebilir.

Ilk somut GraphRule turleri:

- ForbiddenDependencyRule
- NoCyclesRule

ForbiddenDependencyRule, EdgePredicate
kosullarini kullanarak yasak bagimliliklari bulur.

NoCyclesRule, graf uzerinde SCC analiziyle
dongusel bagimlilik gruplarini tespit eder.

And, Or ve Not islemleri GraphRule icin degil,
EdgePredicate icin kullanilacaktir.

## Yeni Kural Ekleme

Yeni bir GraphRule sinifi eklendiginde,
kuralin yapilandirma turunu sinifa baglayan
kayit (Registry) adimi da yapilacaktir.

Mevcut RuleEngine ve AnalysisService
kodlarinin degistirilmemesi hedeflenir.

## Alternatifler

1. Butun kurallari tek bir sozlesmede toplamak.
   Farkli kural turlerinin anlamlarini karistirir.

2. Tek kenar kosullariyla graf kurallarini ayirmak.
   Secilen yaklasim budur.

## Sonuclar

Olumlu:
- Kural sorumluluklari netlesir.
- Mantiksal kosullar birlestirilebilir.
- Dongu kurallari dogru soyutlama ile calisir.
- Yeni kural turleri eklenebilir.

Olumsuz:
- Iki ayri sozlesme yonetilir.
- Kural siniflari icin kayit mekanizmasi gerekir.

## Dogrulama

`test_rule_engine.py` And, Or ve Not kosullarini, yasak bagimliliklari,
SCC gruplarini ve yeni bir GraphRule'un ayni kural motorunda
calistirilmasini dogrular. `test_yaml_rule_source.py` kayit ve dogrulama
adimlarini kapsar.
