# Part A — tokenizer audit

## Corpus and preprocessing

The evaluation set is the full FLORES-200 devtest split: 1,012 aligned sentences per language, or 4,048 language-sentence rows for English, Hindi, Kannada, and Tamil. Tamil and Kannada are the two Dravidian languages. FLORES-200 describes 3,001 sentences across splits from 842 web articles, averaging about 21 words per sentence. See the [NLLB/FLORES paper](https://arxiv.org/abs/2207.04672) and [official data repository and license](https://github.com/facebookresearch/flores/blob/main/flores200/README.md).

The four source files are included under data/flores200_dataset/devtest/. prepare_corpus.py aligns them by line number, applies NFC normalization, removes line endings, preserves case and internal spacing, rejects blank or misaligned records, and writes sentence IDs plus SHA-256 hashes. See DATA_ATTRIBUTION.md for reuse information.

**What this corpus cannot tell us.** Although 1,012 aligned sentences are enough to compare token counts on equivalent content, the set is narrow formal, informational web prose. It does not represent casual assistant prompts, code-mixing, names, numbers, templates, multi-sentence context, or the production request-length mix. It cannot by itself establish per-request cost or whether a routing change improves product quality.

## Tokenizers

The analysis uses the GPT-2 tokenizer and the public AI4Bharat IndicBERTv2-MLM-only tokenizer ([model card](https://huggingface.co/ai4bharat/IndicBERTv2-MLM-only)), which supports Hindi, Kannada, and Tamil. Both are run without added special tokens. The text is case-preserving. Exact Hugging Face revisions are pinned in analyze_tokenizers.py and results/run_metadata.json. These are diagnostic arms; neither is confirmed as the tokenizer used by FLM-4B-Instruct.

The GPT-2 tokenizer may emit a warning for a FLORES sentence longer than its nominal model context. This script only encodes text; it does not run the model or truncate the sentence, so the complete token count is retained.

## Results

The primary measure is mean tokenizer tokens per aligned sentence. Ratios below divide each language's mean by English's mean using the same tokenizer.

| Tokenizer | English | Hindi | Kannada | Tamil |
|---|---:|---:|---:|---:|
| GPT-2 mean tokens/sentence | 26.72 | 198.32 | 363.11 | 415.19 |
| GPT-2 ratio to English | 1.00x | 7.42x | 13.59x | 15.54x |
| IndicBERTv2 mean tokens/sentence | 26.76 | 31.29 | 29.36 | 28.10 |
| IndicBERTv2 ratio to English | 1.00x | 1.17x | 1.10x | 1.05x |

Full aggregate denominator results and sentence-level counts are in results/summary.csv and results/sentence_counts.csv. The primary cost unit is mean tokens per aligned sentence because each row represents the same translated content. For production, rerun with the serving model's exact tokenizer and a representative prompt/request sample. The large spread between these two tokenizers shows why their figures cannot be treated as interchangeable production-cost estimates.

## Reproduction

The four FLORES devtest files are included. Rebuild the prepared CSV with: python partA/prepare_corpus.py --flores-root partA/data/flores200_dataset --split devtest --out partA/corpus/flores_devtest.csv

Then run: python partA/analyze_tokenizers.py --corpus partA/corpus/flores_devtest.csv --out-dir partA/results

The model tokenizer files can be fetched by Transformers on first run; default model revisions are pinned. To reproduce the starter figures: python partA/fertility_v0.py --corpus eng=partA/corpus_sample/eng_sample.txt --corpus hin=partA/corpus_sample/hin_sample.txt --tokenizer gpt2

Run partA/audit_v0.py on the same sample to compare literal-space splitting with whitespace splitting and macro with aggregate averages.

The numeric outputs in this package were produced from the included FLORES files and tokenizer versions available in the environment on 2026-12-08.
