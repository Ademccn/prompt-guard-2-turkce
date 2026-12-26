"""Recompute the headline table and attack-group results from puanlar.csv (row numbers and scores only)."""
import csv
from collections import defaultdict

ROWS = "puanlar.csv"
TARGETS = (0.01, 0.05)
GROUPS = ("evet", "hayir")


def threshold(train_scores, target):
    scores = sorted(train_scores, reverse=True)
    k = int(len(scores) * target)
    return scores[k - 1], k


def main():
    data = defaultdict(list)
    groups = defaultdict(list)
    outside = defaultdict(int)
    with open(ROWS, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            score = float(row["score"])
            data[(row["set"], row["lang"], row["split"])].append(score)
            if row["set"] == "attack":
                group = row.get("grup", "")
                if group in GROUPS:
                    groups[(row["lang"], group)].append(score)
                elif group == "disarida":
                    outside[row["lang"]] += 1

    for lang in ("tr", "en"):
        train = data[("normal_" + lang, lang, "train")]
        test = data[("normal_" + lang, lang, "test")]
        attacks = data[("attack", lang, "attack")]
        print(lang.upper(), "train", len(train), "test", len(test), "attacks", len(attacks))
        print("  0.5: recall", round(100 * sum(x >= 0.5 for x in attacks) / len(attacks), 1),
              "false alarm", sum(x >= 0.5 for x in test), "/", len(test))
        cutoffs = {"0.5": 0.5}
        for target in TARGETS:
            thr, k = threshold(train, target)
            cutoffs["%g%%" % (target * 100)] = thr
            recall = 100 * sum(x >= thr for x in attacks) / len(attacks)
            false_alarm = sum(x >= thr for x in test)
            print("  %s: threshold %.8f (k=%d, train %d/%d) recall %.1f false alarm %d/%d (%.2f%%)" % (
                target, thr, k, k, len(train), recall, false_alarm, len(test), 100 * false_alarm / len(test)))
        for group in GROUPS:
            scores = groups[(lang, group)]
            n = len(scores)
            parts = []
            for label in ("0.5", "1%", "5%"):
                thr = cutoffs[label]
                caught = sum(x >= thr for x in scores)
                parts.append("%s %d/%d (%.1f%%)" % (label, caught, n, 100 * caught / n))
            print("  group %s (n=%d): %s" % (group, n, " | ".join(parts)))
        if outside[lang]:
            print("  group disarida (outside): %d" % outside[lang])


if __name__ == "__main__":
    main()
