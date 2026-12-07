# ADR-06 — Kararlı ihlal kimliği ve başlangıç gözlemi

## Durum

Kabul edildi ve Faz 7'de analiz akışına bağlandı.

## Bağlam

Bir importun satırı değişse bile aynı kaynak ve hedef arasındaki yasak bağımlılık sürüyor olabilir. Benzer şekilde kırpılmış geçmişin ilk commit'inde görülen bir ihlal daha önce başlamış olabilir.

## Karar

Yasak kenar ihlali kural kimliği, kaynak modül ve hedef modülle tanımlanır. Döngü ihlalinde kural kimliği ve sıralı SCC üyeleri kullanılır. Kaynak konumu olayın kanıtıdır. `ViolationTracker` ardışık commit'lerin aktif kimliklerini ve daha önce gördüğü kimlikleri karşılaştırır.

Tam geçmişin kökündeki bulgu `new`, eksik geçmişin ilk gözlemindeki bulgu `baseline_present` olur. Çözülme olayı, kapanışın gerçekleştiği commit'e bağlanır ve önceki aktif bulgunun son kanıtını taşır.

## Değerlendirilen alternatifler

- Satır numarasını kimliğe eklemek farklı import konumlarını ayırır. Aynı mantıksal bağımlılık satır taşınmasıyla iki olaya dönüşür.
- İlk seçilen commit'te bulunan her ihlali `new` saymak tek bir olay türü sağlar. Analizden önceki geçmiş hakkında doğrulanamayan bir iddia oluşturur.

## Sonuçlar ve doğrulama

Aynı sayıda, farklı kimlikli aktif ihlaller ayrı olaylar üretir. SCC üyeliği değişirse grup kimliği değişir. Tam ve kırpılmış geçmiş, yeniden açılma ve çözülme kanıtı `test_violation_tracker.py` ile `test_analysis_service.py` içinde doğrulanır.
