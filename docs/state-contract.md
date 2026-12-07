# İhlal olayları

`ViolationCandidate`, bir kuralın tek commit için bulduğu ihlaldir.
`ViolationEvent`, bu bulguyu bir commit ve geçmişe bağlı bir olay türüyle ilişkilendirir.
Geçişleri `ViolationTracker` belirler.

| Olay | Tetikleyici |
|---|---|
| `new` | Kimlik ilk kez gözlendi. Tam geçmişin kök commit'inde bulunan kimlikler de buna dahildir. |
| `ongoing` | Önceki incelenen commit'te aktif olan kimlik hâlâ mevcut. |
| `resolved` | Önceki incelenen commit'te aktif olan kimlik kayboldu. Olay son gerekçeyi, öneriyi ve kaynak kanıtını taşır. |
| `reopened` | Daha önce çözülmüş bir kimlik geri geldi. |
| `baseline_present` | Analiz kırpılmış veya eksik geçmişle başladı ve kimlik ilk incelenen commit'te zaten vardı. |

Çözülmüş kimlik yok kalmaya devam ederse yeni olay üretilmez. `baseline_present` ilk gözlemin bağlamını ifade eder.

Yasak bağımlılık kimliği kural, kaynak ve hedef modülden oluşur. SCC kimliği kural ve alfabetik sıralanan üye modüllerden oluşur. Kanıtın satır numarası veya metni değiştiğinde kimlik korunur.
