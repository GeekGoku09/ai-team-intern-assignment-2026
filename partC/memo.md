# Part C — decision memo

**Recommendation: (c) prompt engineering only, as a gated pilot.** Do not train from synthetic pairs or insert a second model before the launch review. A prompt change is reversible, consumes no training run, adds no rewriter hop, and fits the three-week window. This assumes the existing assistant supports all six scripts and follows a per-language style instruction. If it does not, stop rather than disguise a language-coverage gap.

**Assumptions and back-of-envelope arithmetic.** Use 60 frozen prompts per language (360 total) covering greetings, help, corrections, refusals, and multi-turn follow-ups. Run a baseline and final prompt-only variant: 720 completions. At 80 output tokens each, that is 57,600 generated tokens. At a conservative planning rate of 40 output tokens/s on the A100, generation is about 24 GPU-minutes; there is no training cost and no external API cost. This estimate excludes a small number of development reruns; measure actual throughput on day 1.

Split each language's prompts into 40 development prompts and a 20-prompt holdout. The reviewer is qualified only for Hindi and Kannada. Blind-rate baseline and candidate for all 60 prompts in each of those two languages: 240 responses. At an assumed 2 minutes per response, review takes 8 hours, within the available 10 hours/week. Evaluate the success threshold on the 20-prompt holdout for each covered language; the four unreviewed languages have no native-speaker quality pass.

**Success metric.** For each Hindi and Kannada holdout, at least 16 of 20 candidate responses must receive a 4 or 5 out of 5 for casual naturalness, and at least 19 of 20 must preserve meaning with no material omission or invention. Also require no safety regression. The four unreviewed languages are not launch-approved by this experiment.

**Kill criterion.** By day 5, after two prompt revisions, stop the prompt-only path if either Hindi or Kannada development set is below 28 of 40 naturalness passes or has more than 2 of 40 material meaning errors. Do not switch to synthetic SFT or a rewriter without enough language-specific data and review; hold launch for the affected language instead.

**First experiment on day 1.** Freeze the 60 prompts per language and the 40/20 split. Generate baseline and prompt-only answers locally for all six languages, randomize and blind Hindi/Kannada outputs, then score naturalness and meaning preservation. Revise the instruction using only development results and keep the holdout untouched until the launch gate.
