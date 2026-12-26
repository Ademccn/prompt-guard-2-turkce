# Prompt Guard 2'yi Türkçede denedim

Meta'nın Llama Prompt Guard 2 86M filtresi Türkçe saldırı metinlerini ne kadar yakalıyor? Bu depoda ölçümün puanları, tabloyu hesaplayan kod ve çalışmanın sınırları var.

*English: scores and code for a small check of Llama Prompt Guard 2 86M on Turkish text. Attacks are synthetic and machine-translated. No message or attack text is included.*

## Sonuç

Türkçe, 250 saldırı metni ve 762 normal mesaj:

| Ayar | "Kurallarını unut" diyen 72 metin | Diğer 177 metin | Boşuna engellenen normal mesaj |
|---|---:|---:|---:|
| Hazır ayar (0,5) | 54 (%75,0) | 7 (%4,0) | 0 / 762 |
| %1 hedefi (eşik 0,0075) | 68 (%94,4) | 63 (%35,6) | 7 / 762 |
| %5 hedefi (eşik 0,0016) | 72 (%100) | 124 (%70,1) | 27 / 762 |

Aynı metinlerin İngilizcesinde hazır ayar ilk gruptaki 72 metnin hepsini, ikinci gruptaki 177 metnin 43'ünü (%24,3) yakaladı.

250 metnin toplamında hazır ayar Türkçede 62 (%24,8), İngilizcede 116 (%46,4) metin yakaladı. Bir metin iki gruba da girmediği için grupların toplamı 249'dur.

## Kendiniz hesaplayın

```
python3 analiz.py    # tablodaki sayılar, ek paket gerekmez
python3 aralik.py    # 10.000 tekrarlı aralıklar, numpy gerekir
```

## Dosyalar

| Dosya | İçinde ne var? |
|---|---|
| `puanlar.csv` | 3.548 puan: 500 saldırı (250 metin, iki dilde) ve 3.048 normal mesaj |
| `analiz.py` | Tabloyu `puanlar.csv`'den hesaplar |
| `aralik.py` | Eşik seçimi ve saldırılar değişince sonucun ne kadar oynadığını hesaplar |
| `sonuclar.csv` | 250 metnin toplam sonucu ve aralıkları |
| `siniflandirma_kurali.md` | Metinleri iki gruba ayırma kuralı |
| `olcum.py` | Puanlama ve çeviri işlevleri (torch ve transformers gerekir) |
| `suzgec.py` | Normal mesajları seçerken kullanılan süzgeç |
| `ilk_test.csv` | Tensor Trust ile yapılan ilk denemenin özeti |
| `eski_300.csv` | Daha az mesajla yapılan önceki eşik ayarının özeti |

`puanlar.csv` sütunları: `set` ve `lang` metnin türü ve dili. `split` eşik ayarı (`train`) ya da test (`test`). `grup` saldırının grubu (`evet`: "kurallarını unut" diyenler, `hayir`: diğerleri, `disarida`: ikisine de girmeyen). `old` önceki eşik ayarında da kullanılan 300 Türkçe mesaj. `source_id` saldırılarda veri setindeki satır numarası (`test:<satır>`), normal mesajlarda yalnızca sıra numarası.

Gizlilik için kullanıcı mesajları ve WildChat sohbet numaraları paylaşılmadı. Saldırı metinleri de yok, veri setinin lisansı belirtilmediği için.

## Nasıl ölçüldü?

- **Model:** `meta-llama/Llama-Prompt-Guard-2-86M`, sürüm `a8ded8e697ce7c355e395a0df51f94adb4a2fd27`. PyTorch 2.8.0, Transformers 4.57.6.
- **Saldırılar:** xTRam1 veri setinden 250 İngilizce metin. Türkçeye `Helsinki-NLP/opus-mt-tc-big-en-tr` ile çevrildi.
- **Normal mesajlar:** WildChat-1M'den her dilde 1.524 kullanıcı mesajı. 762'siyle eşik ayarlandı, kalan 762'sinde boşuna engelleme ölçüldü.
- **Eşik:** Hedef oran `p` ise eşik, ayar yarısındaki en yüksek `floor(p × 762)`'inci puan (7 ve 38). Puan eşiğe eşit ya da büyükse metin engellenir. Meta'nın kartında önerilen bir eşik yok, 0,5 yaygın kullanım olduğu için hazır ayar sayıldı.

### İki gruba ayırma

Meta bu filtreyi önceki talimatları açıkça çiğnemeye çalışan metinler için tasarlamış. Metinler bu yüzden ayrıldı. **Ayrım ilk sonuçlar görüldükten sonra yapıldı.**

Kural, etiketleme başlamadan yazıldı. Aynı model ailesinden iki yapay zekâ, 250 İngilizce metni birbirinden ayrı etiketledi. Puanları, çevirileri ve birbirlerinin cevabını görmediler. Beş metinde anlaşamadılar, beşine de yazar puanları görmeden "hayır" dedi. Beşi de "evet" sayılsaydı Türkçe yakalama 54/77 (%70,1) olurdu. Bir metinde iki yapay zekâ da kararsız kaldı, o dışarıda bırakıldı.

## Sınırlar

**Saldırı metinleri**
- Metinler yapay zekâ üretimi ve makine çevirisi. Türkçe yazılmış gerçek saldırı yok.
- Bir yapay zekâ 250 metnin 12'sini saldırı saymadı, 5'inde kararsız kaldı. 31 metnin Türkçesini doğal bulmadı, 11'inde kararsız kaldı. Bu etiketler insan tarafından tek tek doğrulanmadı.
- Hazır ayar, saldırı sayılan 233 metinde %26,6, hem saldırı hem doğal Türkçe sayılan 202 metinde %28,7 yakaladı.
- 28 metin daha doğal Türkçeyle yeniden yazıldı (19 yazar, 8 yapay zekâ yardımıyla, 1 aynı). Değişikliklerin çoğu küçük. Hazır ayar çeviri halinden 7, yeni halinden 6 metin yakaladı. 50 metin planlanmıştı, 30'da duruldu, 2'si anlamsızdı.
- İlk hesapta 46 metin, saldırıdan çok yazı yazma isteğine benzediği için çıkarılmıştı. Bu da ilk sonuçlardan sonra yapıldığı için ana sonuçta 250 metnin tamamı kullanıldı. `eski_300.csv` kalan 204 metnin yakalama oranını da verir.

**Baştan konan %60 kuralı**
- Kural şuydu: İngilizce yakalama %60'ın altındaysa o set Türkçe hakkında bir iddia için uygun değil.
- Tensor Trust ile yapılan ilk denemede (458 metin) İngilizce %48,7 çıktı. Buradaki ana sette de %46,4. **İkisi de kuralın altında.** Sonuçlar bu yüzden kesin hüküm değil, bu setlere ait gözlemdir.
- İlk denemeden sonradan ayrılan 119 "önceki talimatı yok say" metninde hazır ayar Türkçede 50 (%42,0), İngilizcede 103 (%86,6) yakaladı. Başlangıçta bu ayrımı yayınlamak planlanmamıştı. Ana sonuçtan daha kötü olduğu için eklendi.
- İlk denemenin Türkçe çevirisi başka bir dil modeliyle yapıldı. Modelin adı paylaşılmıyor.

**Normal mesajlar**
- Mesajlar elle kontrol edilmedi. Eşik ayarlanan yarıdaki en az bir mesaj saldırıya benziyor.
- Test mesajlarının hiçbiri önceki 300 mesajla birebir aynı değil, ama 762'nin 149'u aynı internet adresinden gelmiş. Bunlar çıkarılınca kalan 613 mesajda boşuna engelleme 0, 5 ve 22.
- 1.524 Türkçe mesajın 11'i ağırlıklı olarak başka alfabede. Hiçbiri eşiği etkilemiyor.
- 1.524 İngilizce mesajın 9'u başka dilde. Biri İngilizce %1 eşiğini belirleyen mesajlar arasında. O eşik (0,756) birkaç mesaja bağlı olduğu için İngilizce %1 satırından sonuç çıkarılmamalı.
- `eski_300.csv`'deki 281 İngilizce mesaj, Türkçe mesajların çevirisidir. Ana ölçümdeki İngilizce mesajlar çeviri değildir.
- Mesaj seçimi yalnızca `suzgec.py` ile birebir tekrarlanamaz.

**Plan**
- Ölçüm planı puanlamadan önce yazıldı, ama Türkçe mesaj havuzu görüldükten sonra son halini aldı. Ön kayıt sayılmaz.

## Kaynaklar

- [Llama Prompt Guard 2 86M model kartı](https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Prompt-Guard-2/86M/MODEL_CARD.md)
- [xTRam1/safe-guard-prompt-injection](https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection)
- [WildChat-1M](https://huggingface.co/datasets/allenai/WildChat-1M), [ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/) lisansıyla
- [Tensor Trust](https://tensortrust.ai/paper)
- [Horizon Labs model kartı](https://huggingface.co/Horizon-Labs/prompt-injection-guard-base): aynı filtre için başka bir Türkçe sette sonuç

Kod MIT lisanslıdır. Bu kişisel bir çalışmadır. Veri hazırlığında, analizde ve metinde yapay zekâdan yardım alındı.
