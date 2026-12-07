#!/usr/bin/env python3
"""Compare model-tokenizer counts on aligned multilingual sentences."""
import argparse
import csv
import hashlib
import json
import platform
import statistics
import sys
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path

import regex
from transformers import AutoTokenizer

DEFAULT_MODELS = {
    "gpt2": "openai-community/gpt2",
    "indicbertv2": "ai4bharat/IndicBERTv2-MLM-only",
}
DEFAULT_REVISIONS = {
    "gpt2": "607a30d783dfa663caf39e06633721c8d4cfcd7e",
    "indicbertv2": "8598f13fe52443bc3fc054fcd665944560145b5c",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--models", nargs="*", default=None, help="Optional name=model_id pairs")
    ap.add_argument("--local-files-only", action="store_true")
    args = ap.parse_args()

    models = DEFAULT_MODELS.copy()
    if args.models:
        models = {}
        for pair in args.models:
            name, model_id = pair.split("=", 1)
            models[name] = model_id

    records = defaultdict(dict)
    languages = set()
    with Path(args.corpus).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            sid = int(row["sentence_id"])
            lang = row["language"]
            languages.add(lang)
            if lang in records[sid]:
                raise ValueError(f"Duplicate sentence_id/language: {sid}/{lang}")
            records[sid][lang] = row["text"]
    if not records or any(set(row) != languages for row in records.values()):
        raise ValueError("Corpus must contain a non-empty aligned set for every sentence_id")

    output = Path(args.out_dir)
    output.mkdir(parents=True, exist_ok=True)
    detail = []
    summary = []
    revisions = {}

    for tokenizer_name, model_id in models.items():
        revision = DEFAULT_REVISIONS.get(tokenizer_name) if DEFAULT_MODELS.get(tokenizer_name) == model_id else None
        revisions[tokenizer_name] = revision
        tokenizer = AutoTokenizer.from_pretrained(
            model_id, use_fast=True, local_files_only=args.local_files_only, revision=revision
        )
        for lang in sorted(languages):
            counts = []
            totals = [0, 0, 0, 0, 0]
            for sid in sorted(records):
                text = records[sid][lang]
                count = len(tokenizer.encode(text, add_special_tokens=False))
                words = len(text.split())
                graphemes = len(regex.findall(r"\X", text))
                codepoints = len(text)
                utf8_bytes = len(text.encode("utf-8"))
                counts.append(count)
                for i, value in enumerate((count, words, graphemes, codepoints, utf8_bytes)):
                    totals[i] += value
                detail.append({
                    "tokenizer": tokenizer_name, "model_id": model_id, "revision": revision or "",
                    "sentence_id": sid, "language": lang, "tokens": count,
                    "whitespace_words": words, "grapheme_clusters": graphemes,
                    "codepoints": codepoints, "utf8_bytes": utf8_bytes,
                })
            n_tokens, n_words, n_graphemes, n_codepoints, n_bytes = totals
            summary.append({
                "tokenizer": tokenizer_name, "model_id": model_id, "revision": revision or "",
                "language": lang, "sentence_count": len(counts),
                "mean_tokens_per_parallel_sentence": statistics.mean(counts),
                "median_tokens_per_parallel_sentence": statistics.median(counts),
                "aggregate_tokens_per_whitespace_word": n_tokens / n_words,
                "aggregate_tokens_per_grapheme_cluster": n_tokens / n_graphemes,
                "aggregate_tokens_per_codepoint": n_tokens / n_codepoints,
                "aggregate_tokens_per_utf8_byte": n_tokens / n_bytes,
                "total_tokens": n_tokens,
            })

    for filename, rows in (("summary.csv", summary), ("sentence_counts.csv", detail)):
        with (output / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    by_key = {(row["tokenizer"], row["language"]): row["mean_tokens_per_parallel_sentence"] for row in summary}
    ratios = []
    if "eng_Latn" in languages:
        for tokenizer_name in models:
            for lang in sorted(languages - {"eng_Latn"}):
                ratios.append({
                    "tokenizer": tokenizer_name, "language": lang,
                    "mean_tokens_per_parallel_sentence_ratio_to_english":
                        by_key[(tokenizer_name, lang)] / by_key[(tokenizer_name, "eng_Latn")],
                })
    (output / "sentence_ratios.json").write_text(
        json.dumps(ratios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    corpus_hash = hashlib.sha256(Path(args.corpus).read_bytes()).hexdigest()
    metadata = {
        "python": sys.version,
        "platform": platform.platform(),
        "transformers": version("transformers"),
        "tokenizers": version("tokenizers"),
        "tiktoken": version("tiktoken"),
        "regex": version("regex"),
        "corpus_sha256": corpus_hash,
        "special_tokens_added": False,
        "model_ids": models,
        "model_revisions": revisions,
    }
    (output / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(summary)} language-tokenizer summaries for {len(records)} aligned sentences to {output}")


if __name__ == "__main__":
    main()
