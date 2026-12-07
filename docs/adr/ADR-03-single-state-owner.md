
# ADR-03: Ihlal Gecmisinin Tek Sorumlusu

## Durum

Kabul edildi (tasarim karari).

## Baglam

Stratum, mimari ihlalleri Git commit'leri boyunca
takip edecektir.

Bir ihlal farkli commit'lerde:
- Baslangicta mevcut
- Yeni
- Devam eden
- Cozuldu
- Yeniden acildi

olarak siniflandirilabilir.

Bu durumlarin belirlenmesi icin onceki commit'lerde
gorulen ihlallerin hatirlanmasi gerekir.

Birden fazla bilesenin ayni gecmisi yonetmesi,
tutarsiz sonuclara neden olabilir.

## Karar

Ihlal yasam dongusunun tek sorumlusu
ViolationTracker olacaktir.

ViolationTracker su bilgileri yonetecektir:

- Onceki incelenen commit'teki aktif bulgular ve kaynak kanitlari
- Daha once gorulmus ihlal kimlikleri
- Ilk gozlemin eksik gecmise ait olup olmadigi

Tracker her commit icin olaylari uretir. AnalysisService bu
olaylari ilgili CommitReport'a ekler.

RuleEngine yalnizca mevcut commit'in
bagimlilik grafini degerlendirecek ve
ViolationCandidate sonuclari uretecektir.

RuleEngine, onceki commit'lerin ihlal gecmisini
tutmayacaktir.

AnalysisService, commit'leri sirayla analiz ettirecek
ancak ihlal yasam dongusunun sahibi olmayacaktir.

## Temel Durum Kurallari

Mevcut commit'te ilk kez gorulen ihlal:
Yeni

Tam gecmisin kok commit'inde bulunan ihlal:
Yeni (`new`)

Kisitli gecmisin ilk incelenen commit'inde bulunan ihlal:
Baslangicta mevcut (`baseline_present`)

Onceki commit'te de aktif olan ihlal:
Devam eden

Onceki commit'te aktif olup artik bulunmayan ihlal:
Cozuldu

Daha once gorulup cozulmus ve yeniden ortaya
cikmis ihlal:
Yeniden acildi

## Kararli Ihlal Kimlikleri

Ayni mantiksal ihlalin farkli commit'lerde
taninabilmesi icin kararli kimlikler kullanilacaktir.

Yasak bagimliliklarin kimligi kural, kaynak modul
ve hedef modul bilgilerine dayanacaktir.

Dongu ihlallerinin kimligi kural ve SCC grubundaki
modul adlarina dayanacaktir.

## Alternatifler

1. Ihlal gecmisini RuleEngine icinde tutmak.
   Kural degerlendirmesiyle tarihsel izlemeyi
   gereksiz yere birlestirir.

2. Ihlal gecmisini farkli bilesenlere dagitmak.
   Tutarsizlik riskini artirir.

3. Gecmisi yalnizca ViolationTracker'da tutmak.
   Secilen yaklasim budur.

## Sonuclar

Olumlu:
- Ihlal yasam dongusu merkezi olarak yonetilir.
- RuleEngine bagimsiz test edilebilir.
- Yeniden acilan ihlaller tespit edilebilir.
- Cozulmus ihlallerin son kanitlari korunabilir.

Olumsuz:
- ViolationTracker daha fazla sorumluluk tasir.
- Commit'lerin dogru sirayla islenmesi gerekir.
- Kimlik tasarimi dikkatli yapilmalidir.

## Dogrulama

`test_violation_tracker.py` ve `test_analysis_service.py` yeni, devam eden,
cozuldu, yeniden acildi ve baseline olaylarini dogrular.
