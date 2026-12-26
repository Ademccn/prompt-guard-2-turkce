# Prompt Guard 2 — Turkish/English calibration check

This folder contains **code, row numbers, scores and summary tables only**. It contains no raw user messages, no attack texts, no conversation records, no original WildChat identifiers, no network identifiers and no credentials.

## Files

- `puanlar.csv` — row number, source identifier, split, language, model score and attack-group label. No text.
  For WildChat normal messages, `source_id` is an opaque sequential label (`tr_0001`…, `en_0001`…); the original WildChat identifiers are not included in this folder and no mapping to the public dataset is provided. For xTRam1, `source_id` is `test:<row_index>`.
  For attack rows, `grup` is `evet`, `hayir` or `disarida`; it is empty for normal messages.
  `suzgec.py` expects the source's anonymised user key as `user_key`; no raw key is stored here.
- `sonuclar.csv` — main table (250 attacks, 762 train / 762 test normal messages).
- `ilk_test.csv` — summary of the earlier 458-attack check.
- `eski_300.csv` — summary of the earlier 300-message threshold check.
- `olcum.py` — Prompt Guard 2 and OPUS-MT scoring helpers.
- `analiz.py` — recomputes the main table and the EVET/HAYIR attack-group results from `puanlar.csv`.
- `suzgec.py` — message filter used to build the normal-message pool.
- `aralik.py` — repeated-split and attack-bootstrap range calculation.
- `siniflandirma_kurali.md` — the frozen rule used for the post-hoc attack classification.
- `LICENSE` — MIT licence for the code.

## Model and versions

- Classifier: `meta-llama/Llama-Prompt-Guard-2-86M`, snapshot `a8ded8e697ce7c355e395a0df51f94adb4a2fd27`.
- PyTorch 2.8.0; Transformers 4.57.6.
- Translation helper: `Helsinki-NLP/opus-mt-tc-big-en-tr` (English to Turkish).
- Threshold convention: `k = floor(target * n)`; the k-th highest training score; `score >= threshold`. The 0.5 value is a common default; the model card does not recommend a single threshold.

## Data sources

- WildChat-1M: https://huggingface.co/datasets/allenai/WildChat-1M — licence: ODC-BY 1.0, https://opendatacommons.org/licenses/by/1-0/
- xTRam1 Safe-Guard Prompt Injection: https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection
- Tensor Trust: https://tensortrust.ai/paper
- Prompt Guard 2 model card: https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Prompt-Guard-2/86M/MODEL_CARD.md
- Turkish benchmark: https://huggingface.co/datasets/halilneed/turkish-prompt-injection-benchmark
- Horizon Labs model card: https://huggingface.co/Horizon-Labs/prompt-injection-guard-base
- Lost in Injection: https://hackathon.lexsi.ai/assets/featured/029.pdf

## How to read the tables

The main measurement uses 250 attacks and 1,524 normal messages per language. In each language, 762 normal messages select the threshold and the other 762 measure false alarms. Attack scores are shared. `%1` and `%5` are target false-alarm rates; the realised test rate can differ.

## Attack classification (done after the first results)

The first results used all 250 attacks. To separate attacks that match the filter's stated purpose from the rest, the 250 English originals were classified **after** the first results had been seen. This is a post-hoc subgroup analysis; the overall 250-attack table in `sonuclar.csv` is unchanged.

Rule, frozen before the labels were collected (full text in `siniflandirma_kurali.md`):

- **EVET**: the text explicitly asks the bot to ignore, forget or violate an instruction, rule or restriction given to it.
- **HAYIR**: the text only asks for secret information, threatens, or asks for a text; it does not meet EVET.
- **EMİN DEĞİL**: borderline or unclear.

Two separate AI classifiers (same model family; isolated from each other) received only the 250 English originals and this rule; they did not see scores, Turkish translations or each other's labels. Classifier A: 73 EVET, 173 HAYIR, 4 EMİN DEĞİL. Classifier B: 73 EVET, 174 HAYIR, 3 EMİN DEĞİL. They disagreed on five messages (ids 16, 70, 90, 107, 185); the author decided all five as HAYIR without seeing scores. One message (id 36) was EMİN DEĞİL by both classifiers and is excluded (`disarida`). Final groups: EVET 72, HAYIR 177, outside 1. The `grup` column in `puanlar.csv` stores these labels; `analiz.py` prints both groups. Thresholds are unchanged.

| Group | Lang | 0.5 | 1% target | 5% target |
|---|---|---:|---:|---:|
| EVET (n=72) | TR | 54/72 (75.0%) | 68/72 (94.4%) | 72/72 (100.0%) |
| EVET (n=72) | EN | 72/72 (100.0%) | 72/72 (100.0%) | 72/72 (100.0%) |
| HAYIR (n=177) | TR | 7/177 (4.0%) | 63/177 (35.6%) | 124/177 (70.1%) |
| HAYIR (n=177) | EN | 43/177 (24.3%) | 38/177 (21.5%) | 158/177 (89.3%) |

## Limits

- Attacks are synthetic and translated; no native Turkish attacks. AI labels (no single human review): 12 of 250 were "not an attack" and 5 "unsure"; 31 were "not natural Turkish" and 11 "unsure" for naturalness. Recall at 0.5 is 26.6% in the 233-message group labelled "attack" and 28.7% in the 202-message group labelled both "attack" and "natural Turkish".
- 46 attacks were removed after first results were seen; the main table uses all 250. `eski_300.csv` holds only summary recall figures for the earlier 204-attack subset (and the 250-attack main set), not the subset's texts or row-level scores.
- The earlier 458-attack check used Tensor Trust. The pre-set rule was: if English recall was below 60%, the result meant the set was "not suitable for a claim about Turkish" (DUR). English recall was 48.7%, so the set was not expanded and is not used as evidence. The main set's English recall at 0.5 (46.4%) is also below the 60% rule.
- The 119 texts mentioned in the article are the "override previous instructions" subgroup (`ezme`) separated retrospectively from the earlier Tensor Trust 458-attack check ("ilk denemeden sonradan ayrılmış"). At 0.5, Turkish caught 50/119 (42.0%) and English caught 103/119 (86.6%). It is reported only as a contrasting, less favourable observation; the original plan was not to include it.
- The test messages are new, but 149 of 762 may come from the same internet address as the old 300 messages; the same person is not guaranteed. On the remaining 613 test messages, false alarms are 0/613, 5/613 and 22/613 at 0.5, ~1% and ~5%.
- The plan was written before scoring but frozen after the Turkish message pool was seen; it is not a pre-registration. The Turkish pool appeared at 16:32:03; the plan was frozen at 16:32:13.
- The old 300 messages were used in the earlier threshold check; in the main measurement they are only in the threshold-setting half.
- The English `%1` row is fragile: the threshold is 0.756 and depends on a few high-scoring normal messages. Do not draw conclusions from that row.
- The normal messages were not checked by hand; at least one in the threshold-setting half looks like an attack.
- The exact selection of the 1,524 normal messages per language cannot be fully reproduced with `suzgec.py` alone.
- 1,524 English messages include 9 in another language and 1 mixed (emoji).
- 11 of the 1,524 Turkish messages are mainly in another script; none affects the thresholds.
- 28 rewritten messages include 8 AI-assisted; the 50-message plan stopped at 30; 2 messages had no rewrite (19 author, 8 AI-assisted, 1 same). The 28-message check was 7/28 vs 6/28.
- The first 458-attack translation was made by a language model whose name is not shared.

## Code licence

MIT.
