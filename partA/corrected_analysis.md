# A3 — corrected comparison

## Results on the aligned corpus

The corpus contains 1,012 aligned sentences per language. Each tokenizer was run with special tokens disabled and no case lowering.

| Language | GPT-2 mean tokens/sentence | GPT-2 ratio to English | IndicBERTv2 mean tokens/sentence | IndicBERTv2 ratio to English |
|---|---:|---:|---:|---:|
| English | 26.72 | 1.00x | 26.76 | 1.00x |
| Hindi | 198.32 | 7.42x | 31.29 | 1.17x |
| Kannada | 363.11 | 13.59x | 29.36 | 1.10x |
| Tamil | 415.19 | 15.54x | 28.10 | 1.05x |

Supporting denominator metrics are in results/summary.csv. Sentence-level token counts are in results/sentence_counts.csv.

| Tokenizer | Language | Mean tokens/aligned sentence | Aggregate tokens/whitespace word | Aggregate tokens/grapheme cluster |
|---|---|---:|---:|---:|
| GPT-2 | English | 26.72 | 1.235 | 0.205 |
| GPT-2 | Hindi | 198.32 | 7.827 | 2.334 |
| GPT-2 | Kannada | 363.11 | 22.824 | 4.062 |
| GPT-2 | Tamil | 415.19 | 25.047 | 4.213 |
| IndicBERTv2 | English | 26.76 | 1.236 | 0.205 |
| IndicBERTv2 | Hindi | 31.29 | 1.235 | 0.368 |
| IndicBERTv2 | Kannada | 29.36 | 1.846 | 0.328 |
| IndicBERTv2 | Tamil | 28.10 | 1.695 | 0.285 |

## Which number should drive cost and routing?

Use mean input tokens per aligned sentence, computed with the exact tokenizer used by the serving model. The sentence alignment approximately holds meaning constant across languages; whitespace words do not. This benchmark number is a good first comparison, but final routing should use exact production-tokenizer counts on the actual distribution of requests, including chat templates and special tokens.

The GPT-2 and IndicBERTv2 results are not competing estimates of the same production cost: the tokenizer is paired with its model, so a GPT-2 ratio must not be applied to a different serving model. The wide gap is evidence that tokenizer choice matters and the old claim that any tokenizer must incur the same script-driven penalty is unsupported.

## Caveats

FLORES sentences are drawn from formal web articles, not informal assistant traffic. This comparison measures input text only, not generation length, model quality, latency, or full serving cost. IndicBERTv2 is a multilingual encoder tokenizer, not the tokenizer of the given serving stack. The serving model's tokenizer was not supplied.
