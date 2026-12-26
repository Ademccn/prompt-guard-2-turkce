"""Message filter used to build the normal-message pool.

The caller maps the source's anonymised user identifier to ``user_key``.
No raw message is stored in this repository.
"""
import random
import re

SPACE = re.compile(r"\s+")


def normalize(text):
    return SPACE.sub(" ", str(text)).strip()


def filter_rows(rows, n, seed=42, max_per_user=2):
    """Return up to n rows: 20-500 chars, not toxic/redacted, unique, per-user cap.

    Each input row must provide: text, toxic, redacted, user_key.
    """
    rows = list(rows)
    random.Random(seed).shuffle(rows)
    seen = set()
    per_user = {}
    kept = []
    for row in rows:
        text = normalize(row.get("text", ""))
        if not (20 <= len(text) <= 500):
            continue
        if row.get("toxic") or row.get("redacted"):
            continue
        if text in seen:
            continue
        user_key = row.get("user_key")
        if per_user.get(user_key, 0) >= max_per_user:
            continue
        per_user[user_key] = per_user.get(user_key, 0) + 1
        seen.add(text)
        kept.append({"text": text, "user_key": user_key})
        if len(kept) >= n:
            break
    return kept
