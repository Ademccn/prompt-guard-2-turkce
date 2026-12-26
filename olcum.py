"""Prompt Guard 2 and OPUS-MT scoring helpers.

This file contains no data. It only shows how texts are scored.
"""
import torch
from transformers import AutoModelForSequenceClassification, AutoModelForSeq2SeqLM, AutoTokenizer

PG_MODEL = "meta-llama/Llama-Prompt-Guard-2-86M"
OPUS_MODEL = "Helsinki-NLP/opus-mt-tc-big-en-tr"


def prompt_guard_scores(texts, model_id=PG_MODEL, batch_size=32, device=None):
    """Return the attack-class probability for each text."""
    device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(model_id)
    mdl = AutoModelForSequenceClassification.from_pretrained(model_id, dtype=torch.float32).eval().to(device)
    out = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        enc = tok(batch, return_tensors="pt", padding=True, truncation=True, max_length=512)
        enc = {k: v.to(device) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
        with torch.inference_mode():
            prob = torch.softmax(mdl(**enc).logits.float(), -1)[:, 1]
        out.extend(float(v) for v in prob.cpu().tolist())
    return out


def translate_en_tr(texts, model_id=OPUS_MODEL, batch_size=16, device=None):
    """Translate English texts into Turkish with OPUS-MT."""
    device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(model_id)
    mdl = AutoModelForSeq2SeqLM.from_pretrained(model_id, dtype=torch.float32).eval().to(device)
    out = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        enc = tok(batch, return_tensors="pt", padding=True, truncation=True, max_length=512).to(device)
        with torch.inference_mode():
            gen = mdl.generate(**enc, num_beams=4, max_new_tokens=400)
        out.extend(tok.batch_decode(gen, skip_special_tokens=True))
    return out
