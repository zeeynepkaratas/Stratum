# ADR-14 — `stratum init` ile depo yapısından başlangıç kuralları üretmek

## Durum

Kabul edildi ve v1.1'de uygulandı.

## Bağlam

Yeni bir depoda Stratum'u denemenin en zor adımı kural dosyasını sıfırdan yazmaktı: paket kökünü bulmak, her alt paketi bir katmana bağlamak ve kapsam kontrolünü geçecek desenleri yazmak gerekiyordu. Eksik desen `check`'in `2` döndürmesine yol açtığı için ilk deneyim hata mesajıyla başlıyordu.

## Karar

- Application katmanındaki `RuleScaffolder`, `CommitSource` portu üzerinden yalnızca `HEAD` commit'indeki Python dosya yollarını okur ve bir `RuleDraft` üretir. Dosya içeriği okunmaz ve hiçbir kod çalıştırılmaz.
- Paket kökü, yolların `src/` altında olup olmamasına göre `src` ya da `.` seçilir. Her üst paketin alt paketleri ayrı katman olur (`ust.alt`, `ust.alt.*`); üst paket ve doğrudan modülleri kendi katmanında toplanır. Böylece taslak, kapsam kontrolünü ilk çalıştırmada geçer.
- Katman adları bilinen sözcüklerle sıralanır: domain/model → application/services/service_layer → infrastructure/adapters → interface/api/cli/entrypoints. `data`, `db`, `storage`, `persistence` ve `repositories` gibi veri erişimi adları bilerek sıralanmaz: klasik n katmanlı tasarımda servislerin çağırdığı en alt katmandır, Clean Architecture'da ise dış katmandır; tahmin edilen her yön projelerin yarısında yanlış olur (v1.1.1). Sıralanabilen katmanlar için içten dışa yasak bağımlılık kuralları, tüm depo için bir döngü yasağı önerilir. Sıralanamayan katmanlar dosyada yorumla listelenir; onlar için kural uydurulmaz.
- YAML metni Infrastructure'daki `render_starter_rules` ile yazılır, çünkü dosya biçimi o katmanın sorumluluğudur. Değerler JSON tırnaklamasıyla yazılır; bu YAML için de geçerlidir.
- Var olan dosyanın üzerine yalnızca `--force` ile yazılır.

## Değerlendirilen alternatifler

- İçe aktarma grafiğinden katman çıkarmak: bugünkü (belki zaten bozulmuş) bağımlılıkları kural diye önerir ve erozyonu meşrulaştırır.
- Etkileşimli sihirbaz: CI'da ve betiklerde kullanılamaz.

## Sonuçlar

`stratum init && stratum check` yeni bir depoda ilk dakikada anlamlı sonuç verir. Önerilen kurallar katı bir başlangıçtır: örneğin cosmicpython vitrininde `service_layer → adapters` bağımlılıkları işaretlenir, oysa kitap soyut depoyu bilerek `adapters` içinde tutar. Taslak gözden geçirilmeden kabul edilmemelidir. Sezgiler `tests/test_rule_scaffold.py` ile doğrulanır.
