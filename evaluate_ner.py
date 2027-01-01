"""Score the app's entity model on the public BC5CDR test set.

Usage: python evaluate_ner.py [--data test.tsv] [--out results/ner_bc5cdr.json]

A prediction counts only if its start, end and label all match the gold entity.
Gold sentences are given to the model pre-tokenised, as they are in the dataset.
"""
import argparse
import json
import urllib.request
from pathlib import Path

import spacy
from spacy.tokens import Doc

DATA_URL = (
    "https://raw.githubusercontent.com/cambridgeltl/MTL-Bioinformatics-2016/"
    "master/data/BC5CDR-IOB/test.tsv"
)


def read_iob(text):
    """Return a list of sentences, each a list of (token, tag)."""
    sentences, current = [], []
    for line in text.splitlines():
        if line.strip():
            token, tag = line.split("\t")
            current.append((token, tag))
        elif current:
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    return sentences


def gold_spans(tags):
    """Turn IOB tags into a set of (start, end, LABEL), with end exclusive."""
    spans, start, label = set(), None, None
    for i, tag in enumerate(list(tags) + ["O"]):
        continues = tag.startswith("I-") and start is not None and tag[2:].upper() == label
        if not continues:
            if start is not None:
                spans.add((start, i, label))
            start, label = (None, None) if tag == "O" else (i, tag[2:].upper())
    return spans


def scores(tp, fp, fn):
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4),
        "tp": tp, "fp": fp, "fn": fn,
    }


def evaluate(sentences, nlp):
    counts = {"DISEASE": [0, 0, 0], "CHEMICAL": [0, 0, 0]}
    docs = (Doc(nlp.vocab, words=[t for t, _ in s]) for s in sentences)
    for sentence, doc in zip(sentences, nlp.pipe(docs)):
        gold = gold_spans([tag for _, tag in sentence])
        predicted = {(e.start, e.end, e.label_) for e in doc.ents}
        for label, c in counts.items():
            g = {s for s in gold if s[2] == label}
            p = {s for s in predicted if s[2] == label}
            c[0] += len(g & p)
            c[1] += len(p - g)
            c[2] += len(g - p)
    result = {label.lower(): scores(*c) for label, c in counts.items()}
    result["overall"] = scores(*(sum(c[i] for c in counts.values()) for i in range(3)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", help="local copy of the test file; downloaded if omitted")
    parser.add_argument("--out", default="results/ner_bc5cdr.json")
    args = parser.parse_args()

    if args.data:
        text = Path(args.data).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(DATA_URL) as response:
            text = response.read().decode("utf-8")
    sentences = read_iob(text)
    nlp = spacy.load("en_ner_bc5cdr_md")
    result = {
        "model": f"{nlp.meta['lang']}_{nlp.meta['name']} {nlp.meta['version']}",
        "dataset": "BC5CDR test (IOB)",
        "sentences": len(sentences),
        "matching": "exact span and label",
        **evaluate(sentences, nlp),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
