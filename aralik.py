"""Recompute the fixed table and repeated-split ranges from puanlar.csv."""
import csv
from collections import defaultdict
import numpy as np

SEED = 42
B = 10000
TARGETS = (0.01, 0.05)


def threshold(scores, target):
    scores = np.sort(np.asarray(scores))[::-1]
    k = int(np.floor(target * len(scores)))
    return (float(scores[k - 1]), k) if k else (float(scores[0]), 0)


def hit(scores, thr, k):
    scores = np.asarray(scores)
    return scores > thr if k == 0 else scores >= thr


def load(path="puanlar.csv"):
    data = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            data[(row["set"], row["lang"], row["split"])].append((float(row["score"]), row.get("old", "0") == "1"))
    return data


def main():
    d = load()
    rng = np.random.default_rng(SEED)
    for lang in ("tr", "en"):
        train = [x for x, _ in d[("normal_" + lang, lang, "train")]]
        test = [x for x, _ in d[("normal_" + lang, lang, "test")]]
        attacks = np.array([x for x, _ in d[("attack", lang, "attack")]])
        print(lang.upper(), "fixed")
        for target in TARGETS:
            thr, k = threshold(train, target)
            print("  target", target, "recall", round(100 * hit(attacks, thr, k).mean(), 1),
                  "test false alarm", int(hit(test, thr, k).sum()), "/", len(test))
        vals = {t: [] for t in TARGETS}
        fprs = {t: [] for t in TARGETS}
        if lang == "tr":
            old = np.array([x for x, old in d[("normal_tr", "tr", "train")] if old])
            new = np.array([x for x, old in d[("normal_tr", "tr", "train")] if not old] +
                           [x for x, old in d[("normal_tr", "tr", "test")] if not old])
            for _ in range(B):
                idx = rng.permutation(len(new))
                trn = np.concatenate([old, new[idx[:462]]])
                tst = new[idx[462:]]
                att = attacks[rng.integers(0, len(attacks), len(attacks))]
                for target in TARGETS:
                    thr, k = threshold(trn, target)
                    vals[target].append(100 * hit(att, thr, k).mean())
                    fprs[target].append(100 * hit(tst, thr, k).mean())
        else:
            allrows = np.array(train + test)
            for _ in range(B):
                idx = rng.permutation(len(allrows))
                trn = allrows[idx[:762]]
                tst = allrows[idx[762:]]
                att = attacks[rng.integers(0, len(attacks), len(attacks))]
                for target in TARGETS:
                    thr, k = threshold(trn, target)
                    vals[target].append(100 * hit(att, thr, k).mean())
                    fprs[target].append(100 * hit(tst, thr, k).mean())
        for target in TARGETS:
            print("  %s repeat recall %.1f [%.1f-%.1f], false alarm %.2f [%.2f-%.2f]" % (
                target,
                np.mean(vals[target]), np.percentile(vals[target], 2.5), np.percentile(vals[target], 97.5),
                np.mean(fprs[target]), np.percentile(fprs[target], 2.5), np.percentile(fprs[target], 97.5)))


if __name__ == "__main__":
    main()
