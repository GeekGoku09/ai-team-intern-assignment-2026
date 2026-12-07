# A4 — recommendation memo

On 1,012 aligned FLORES-200 devtest sentences, GPT-2 averages 26.72 tokens/sentence in English, 198.32 in Hindi, 363.11 in Kannada, and 415.19 in Tamil: 7.42x, 13.59x, and 15.54x English. IndicBERTv2 averages 26.76, 31.29, 29.36, and 28.10 tokens/sentence respectively: 1.17x, 1.10x, and 1.05x English.

**Recommendation.** Do not adopt the report's universal 6x Indic cost budget or route all Indic traffic based on the GPT-2/word result. First measure input tokens per request with the exact FLM-4B-Instruct tokenizer and chat template. If that production measurement confirms a large gap, evaluate a route on cost and answer quality together.

**Biggest caveat.** FLORES is formal article text; casual, code-mixed assistant prompts and system/template overhead may change the ranking and request-level ratios.

**Production monitor.** Track median and p95 input-token count per language on a fixed, versioned sample of semantically matched production requests, logging tokenizer/template version. This directly catches the analysis being wrong in production.
