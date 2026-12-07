# ADR-07 — Git geçmişini first-parent zincirinden okumak

## Durum

Kabul edildi ve Faz 6'da uygulandı.

## Bağlam

İhlal yaşam döngüsü, ardışık commit görüntülerinin karşılaştırılmasına dayanır. Bir merge, ana hatta birleştirilmiş dosya görüntüsü olarak değerlendirilmelidir. Çalışma klasöründe kaydedilmemiş değişiklikler bulunabilir.

## Karar

`GitCommitSource`, seçilen revizyondan başlayan first-parent zincirini eskiden yeniye döndürür. Python dosyalarının yolunu ve blob SHA değerini her commit'in Git ağacından, içeriği ise doğrudan blob nesnesinden okur. Boş commit'ler ve merge commit'leri zincirde tutulur.

Tarih filtresi, eşiği karşılayan en eski commit'ten seçilen revizyona kadar kesintisiz bir aralık seçer. Aradaki bir commit'in saati geri kalmış olsa bile bu commit seçime dahil edilir. Commit sayısı sınırı aralıktaki en yeni commit'leri tutar. Zincir gerçek kök commit'e ulaşırsa `history_complete` doğru olur. Boş seçim, kırpılmış aralık ve sığ depo sınırı eksik geçmiş olarak bildirilir.

## Değerlendirilen alternatifler

- Tüm Git DAG'ını dolaşmak yan dallardaki değişiklikleri gösterir. İhlal geçmişini hangi ebeveyn üzerinden sürdüreceğimizi de tanımlamayı gerektirir.
- Her commit'i checkout etmek dosyalara normal yollarla erişim sağlar. Çalışma ağacını değiştirir ve kaydedilmemiş değişikliklerle çakışabilir.

## Sonuçlar ve doğrulama

Merge sonucu ana hat üzerinde görülür. Yan dalın ara commit'leri first-parent zincirine dahil edilmez. `test_git_commit_source.py` merge, boş commit, dosya taşıma, silme, tarih sapması, sığ geçmiş ve çalışma klasörünün korunmasını doğrular.
