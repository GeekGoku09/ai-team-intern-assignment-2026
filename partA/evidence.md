# Part A evidence

## Reproduce the supplied GPT-2 smoke-test values

Command:

~~~powershell
python partA/fertility_v0.py --corpus eng=partA/corpus_sample/eng_sample.txt --corpus hin=partA/corpus_sample/hin_sample.txt --tokenizer gpt2
~~~

The original starter script prints English fertility 1.27 and tok/char 0.226; Hindi fertility 7.45 and tok/char 1.579. These reproduce the rounded numbers in REPORT_v0.md.

## Code bug: literal-space word split

Command:

~~~powershell
python partA/audit_v0.py --corpus eng=partA/corpus_sample/eng_sample.txt --corpus hin=partA/corpus_sample/hin_sample.txt --tokenizer gpt2
~~~

Measured output (same GPT-2 encoding, same 10-line starter samples):

| Language | v0 macro tokens/literal-split word | after split() | Absolute change | Relative change |
|---|---:|---:|---:|---:|
| English | 1.265206 | 1.283063 | +0.017857 | +1.41% |
| Hindi | 7.448452 | 7.598452 | +0.150000 | +2.01% |

Each sample has one line with two consecutive internal spaces. The English row has 7 words but 8 fields under split(" "); the Hindi row has 5 words but 6 fields. This proves the direction and size of the bug on the reported sample. The original report values were rounded and still match before correction.

## Conceptual flaw: words are not a constant-content unit

One parallel starter row compares “The train arrived exactly on time.” (6 whitespace words) with “ट्रेन ठीक समय पर पहुँची।” (5 whitespace words). Both represent one aligned sentence. The word denominator changes despite equivalent content, so tokens/word does not directly estimate tokens needed to serve equivalent requests. The corrected analysis uses mean tokens per aligned sentence.

On FLORES, the GPT-2 mean is 26.72 English tokens/sentence versus 198.32 Hindi, 363.11 Kannada, and 415.19 Tamil. IndicBERTv2 gives 26.76, 31.29, 29.36, and 28.10. That difference demonstrates tokenizer dependence; the script-specific cost claim does not generalize to any tokenizer.

## Character denominator

On the starter samples, English has 448 code points, 448 grapheme clusters, and 448 UTF-8 bytes; Hindi has 290 code points, 188 grapheme clusters, and 764 bytes. len(line) counts Python code points. Therefore the tok/char column is not an independent confirmation across scripts.

## Harmless suspicious line

random.seed(1337) appears suspicious, but the script never calls a random function. The included offline_probe.py confirms identical deterministic outputs after seeds 1337 and 7. The seed is dead code and does not affect the reported values.


## Original script on the evaluation corpus

Command:

~~~powershell
python partA/fertility_v0.py --corpus eng=partA/data/flores200_dataset/devtest/eng_Latn.devtest --corpus hin=partA/data/flores200_dataset/devtest/hin_Deva.devtest --corpus kan=partA/data/flores200_dataset/devtest/kan_Knda.devtest --corpus tam=partA/data/flores200_dataset/devtest/tam_Taml.devtest --tokenizer gpt2
~~~

With the starter script's lowercasing and per-line tok/word calculation, the full FLORES split gives English 1.29 tokens/word, Hindi 7.87, Kannada 22.57, and Tamil 25.13. This is a reproducible version of the old metric on a broader corpus, not the cost headline: the matched-content GPT-2 means are 26.72, 198.32, 363.11, and 415.19 tokens per parallel sentence.
