# Lab notebook

Chronological record of work in this package. It records observed work and failed paths; it does not invent a pre-existing experiment history.

## 2026-12-07 — Inspect assignment and starter kit

**Hypothesis.** Leadership recommendations may rely on unlike denominators or a throughput column that includes prompt tokens.

**Experiment.** Rendered all six PDF pages, extracted the ZIP, and read fertility.py, REPORT_v0.md, model_spec.md, bench_log.csv, and both sample corpora.

**Result.** The report claims a 5.89x Hindi/English cost difference from tokens per whitespace word and says its tokens-per-character ratio confirms it. The script defines character count as Python code points and splits on a literal single space. The serving throughput column counts prompt plus generated tokens. Long-context rows show 0 preempted sequences at batch 24, 7 at 32, and 23 at 48.

**Revision.** Audit those claims separately. Do not use the report ratios as request-cost estimates.

## 2026-12-07 — Isolate whitespace splitting

**Hypothesis.** line.split(" ") overcounts words when two spaces occur together.

**Experiment.** Ran partA/offline_probe.py on the supplied English and Hindi samples using one token per UTF-8 byte and one token per extended grapheme cluster. Command:

~~~powershell
& 'C:\Users\Admin\AppData\Local\Python\bin\python.exe' .\partA\offline_probe.py --english .\partA\corpus_sample\eng_sample.txt --hindi .\partA\corpus_sample\hin_sample.txt
~~~

**Result.** Each 10-line sample has one line with a repeated internal space. Literal splitting counts 79 English and 62 Hindi fields; whitespace splitting counts 78 and 61. For the byte-token control, the macro-average changes from 5.7107 to 5.7804 for English (+1.22%) and 12.4367 to 12.6833 for Hindi (+1.98%). For the grapheme-token control, Hindi changes from 3.0426 to 3.0993 (+1.86%). The affected English row has 7 words but 8 literal-split fields. The affected Hindi row has 5 words but 6 fields. Row-level rates are understated by 12.5% and 16.7%.

**Revision.** This isolates the denominator bug and direction. These controls are not GPT-2 measurements, so do not apply these percentages to the report's rounded values.

## 2026-12-07 — Check Unicode character counts

**Hypothesis.** Python len(text) does not count the same orthographic unit across these scripts.

**Experiment.** Counted code points, extended grapheme clusters, and UTF-8 bytes after NFC normalization.

**Result.** English has 448 code points, 448 grapheme clusters, and 448 bytes. Hindi has 290 code points, 188 grapheme clusters, and 764 bytes. Hindi's code-point count is 54.3% above its grapheme count.

**Revision.** The tok/char label is underspecified. A code-point rate is not script-neutral confirmation of a per-word cost claim.

## 2026-12-07 — Check tokenizer and corpus availability

**Hypothesis.** Installed libraries may allow an exact GPT-2 rerun and multilingual tokenizer comparison.

**Experiment.** Checked available Python installations and package imports. The local Python installation has tiktoken, transformers, tokenizers, and regex. Requested the GPT-2 encoding and checked the Hugging Face cache for IndicBERTv2 tokenizer files.

**Result.** The default python launcher targets a missing interpreter. A second Python runs, but tiktoken.get_encoding("gpt2") cannot fetch vocab.bpe because DNS resolution for openaipublic.blob.core.windows.net fails. No IndicBERT tokenizer files are cached. The FLORES source was unreachable from the shell and browser.

**Revision.** Provide scripts that consume official data and open tokenizers, but do not report unmeasured outputs. The evidence rule takes priority over guessing.

## 2026-12-07 — Reconcile serving capacity and throughput

**Hypothesis.** KV memory predicts where preemption starts, and reported throughput may include prefill work.

**Experiment.** Derived KV bytes from layer/head/precision values, accounted for fp16 weights, the 0.92 memory cap, and 1.6 GB non-KV overhead. Recomputed generated-token throughput from request counts, generation lengths, and wall time.

**Result.** KV is 114,688 bytes/token, or 448 MiB per 4096-token sequence. Under decimal-GB accounting, the estimated KV budget is 12.08 GB, enough for 25 such sequences. The log is consistent: batch 24 has no preempted sequences and 0.93 utilization; batches 32 and 48 have 7 and 23 sequences preempted at 0.97 utilization. Batch-24 long-context goodput is 200.9 output tok/s, not 1607.4.

**Revision.** Recommend admission control around 24 concurrent long-context sequences and separate prompt-inclusive throughput from output goodput.

## 2026-12-07 — Decision memo and package

**Hypothesis.** With limited time and only Hindi/Kannada native review, prompt engineering is the lowest-cost reversible first path.

**Experiment.** Sized a 360-prompt six-language pilot with baseline and prompt-only arms, allocating human review to Hindi and Kannada.

**Result.** At 80 output tokens per completion, 720 completions produce about 57,600 output tokens. At the explicit planning assumption of 40 generated tokens/s on the A100, this is about 24 GPU-minutes. Reviewing 240 Hindi/Kannada responses at 2 minutes each takes 8 hours, within the 10 hours/week.

**Revision.** Recommend a prompt-only pilot and limit launch approval to languages with a real quality gate. The four unreviewed languages remain unverified; no proxy is presented as native-speaker evidence.

## 2026-12-08 - Package review

**Result.** Confirmed the initial submission tree contained the notebook, AI usage note, Part A scripts/memos, Part B answers, and Part C memo. At this point Part A was still marked incomplete because the source data and tokenizer vocabularies were unreachable. The later 2026-12-08 entries document their retrieval and the measured update.



## 2026-12-08 — Retrieve corpus and tokenizer assets

**Hypothesis.** The missing Part A results can be completed from the official public corpus and open tokenizer repositories once outbound network access is available.

**Experiment.** After the user asked to search for the missing inputs, obtained network access, downloaded the official FLORES-200 archive (25,585,843 bytes), and extracted the four devtest language files. Ran prepare_corpus.py, preserving alignment and recording SHA-256 hashes.

**Result.** The prepared corpus contains 1,012 aligned sentences in each of English, Hindi, Kannada, and Tamil (4,048 language-sentence rows). Downloaded tokenizer assets for the GPT-2 tokenizer and AI4Bharat IndicBERTv2-MLM-only. Pinned their Hugging Face revisions as recorded in results/run_metadata.json.

## 2026-12-08 — Measure the starter script and corrected comparison

**Hypothesis.** The report's sample values reproduce, while the cost interpretation changes when content is aligned and tokenizer choice is varied.

**Experiment.** Ran the included fertility_v0.py on the original sample files and the included audit_v0.py with GPT-2. Ran analyze_tokenizers.py on all 1,012 aligned sentences with GPT-2 and IndicBERTv2.

**Result.** The original script reproduces English 1.27/0.226 and Hindi 7.45/1.579. Fixing literal-space splitting changes macro tokens/word from 1.265206 to 1.283063 for English (+1.41%) and from 7.448452 to 7.598452 for Hindi (+2.01%). Mean GPT-2 tokens per aligned sentence are 26.72, 198.32, 363.11, and 415.19; IndicBERTv2 gives 26.76, 31.29, 29.36, and 28.10. The model-specific Indic/English sentence ratios are therefore very different.

**Revision.** Part A is now measured and complete within the available comparison. Do not treat either tokenizer as the production tokenizer: FLM-4B-Instruct's tokenizer and the real request distribution were not included in the starter kit.

## 2026-12-08 - Refresh the submission archive

**Experiment.** Rebuilt the ZIP with the corpus and measured result files, then checked every archive entry.

**Result.** The archive contains the required notebook, AI usage note, Part A corpus and results, Part B answers, and Part C memo. ZIP integrity check found no damaged entries.

**Revision.** Part A is complete for the two measured tokenizer arms; production routing still requires the serving model's exact tokenizer and real request distribution.

