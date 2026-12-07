# ADR-05 — Döngü ihlallerini güçlü bağlı bileşenlerle gruplamak

## Durum

Kabul edildi ve Faz 4'te uygulandı.

## Bağlam

Birbirini dolaylı olarak import eden modüller birden fazla iç içe döngü oluşturabilir. İhlal raporu, birlikte ele alınması gereken modülleri ve bunları bağlayan dosya/satır kanıtlarını göstermeli. Aynı grubun kimliği, kanıt satırları değiştiğinde korunmalı.

## Karar

Her güçlü bağlı bileşen (SCC), iki veya daha çok modül içeriyorsa ya da tek modül kendisini import ediyorsa bir ihlal üretir. `NoCyclesRule`, SCC'leri Kosaraju algoritmasıyla bulur. İlk derinlik öncelikli dolaşım bitiş sırasını çıkarır. Ters yöndeki ikinci dolaşım, bu sıra üzerinden grupları bulur. Her iki dolaşım açık yığın kullanır.

İhlal kimliğinde kural kimliği ve sıralanmış modül adları bulunur. Kanıt olarak yalnızca grubun içindeki yönlü kenarların kaynak satırları taşınır.

## Değerlendirilen alternatifler

- Her basit döngüyü ayrı raporlamak çok sayıda örtüşen bulgu üretebilir. Modülleri birlikte değerlendirmek için SCC seçildi.
- Tarjan algoritması tek DFS ile SCC bulabilir. Kosaraju'nun ileri ve ters dolaşımını ayrı ayrı açıklamak kolaydır. Bu tercih, ters komşuluk listesinin bellekte tutulmasını gerektirir.

## Sonuçlar

Bir SCC içinde birden fazla döngü varsa tek ihlal raporlanır. Üye kümesi değişirse ihlal kimliği de değişir. Dolaşımlar düğüm ve kenar sayısıyla doğrusal büyür. Kararlı rapor için gruplar ve kanıtlar ayrıca sıralanır.

## Doğrulama

`tests/test_rule_engine.py` iki ayrı SCC'yi, örtüşen döngüleri, kendisine dönen kenarı, dışarıdan gelen veya dışarıya çıkan kenarların kanıt dışında tutulmasını ve uzun döngüsüz zinciri doğrular.
