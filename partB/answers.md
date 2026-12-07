# Part B — capacity reconciliation

## B1. KV cache bytes and sequence capacity

For fp16 keys and values:

- Bytes/token = 2 (K and V) x 28 layers x 8 KV heads x 128 dimensions x 2 bytes = **114,688 bytes/token** (112 KiB).
- One 4096-token sequence uses 114,688 x 4096 = **469,762,048 bytes = 448 MiB**.
- GPU memory target = 0.92 x 24,000,000,000 = 22,080,000,000 bytes.
- fp16 weights = 4.2 billion x 2 = 8,400,000,000 bytes.
- KV budget = 22,080,000,000 - 8,400,000,000 - 1,600,000,000 non-KV overhead = **12,080,000,000 bytes**.
- Capacity = floor(12,080,000,000 / 469,762,048) = **25 concurrent full-length sequences**. This is approximate because parameter count and runtime overhead are approximate and allocator fragmentation is omitted.

The estimate predicts a constraint near batch 25. The long-context log is consistent: batch 24 uses 0.93 peak KV blocks with no preempted sequences; batch 32 utilization is 0.97 with 7 sequences preempted; batch 48 utilization is 0.97 with 23 preempted.

## B2. Long-context throughput anomaly

Reported throughput rises through batch 24 (565.4, 902.6, 1311.4, 1607.4 total tokens/s for batches 4, 8, 16, 24), then falls to 1384.0 at batch 32 and 1298.5 at batch 48. At the same boundary, preempted_seqs changes from 0 at batch 24 to 7 and 23; kv_cache_util rises from 0.93 to 0.97. ttft_ms_p50 rises from 500.5 to 636.9 to 955.4, and e2e_ms_p95 rises from 69,221 ms to 97,466 ms to 105,428 ms.

The mechanism is KV-cache saturation: the scheduler preempts live sequences and later recomputes or reschedules them. Extra work and queuing explain why adding requests reduces completed-token throughput and worsens latency.

**Change and estimate.** Cap active long-context sequences at 24 and queue excess requests. If 48 requests are served as two 24-request waves, using the measured 61.16 seconds per 24-request wave gives 122.32 seconds total. That is 48 x 512 / 122.32 = **200.9 generated tok/s**, versus observed batch-48 goodput of 48 x 512 / 151.41 = **162.3 generated tok/s**, a modeled **23.8%** increase. This estimate ignores queueing and warmup differences; queued-request latency will be higher for the second wave.

## B3. Prompt-inclusive throughput is not generation goodput

reported_tok_s counts prompt plus generated tokens. The batch-16 short row is consistent with 16 x (512 + 256) / 13.91 = 883.4 tok/s. The batch-16 long row is consistent with 16 x (3584 + 512) / 49.97 = 1311.5 tok/s. Longer prompts inflate this combined counter; they do not improve decode goodput. Generated-only rates are 16 x 256 / 13.91 = **294.5 output tok/s** for the short row and 16 x 512 / 49.97 = **163.9 output tok/s** for the long row, a 44.3% reduction.

For batch 24 with prompt 3584 and generation 512, honest goodput is **200.9 output tok/s** in two independent ways:

1. Direct: 24 requests x 512 generated tokens / 61.16 s = 200.9.
2. Subtract prefill from the combined counter: 1607.4 reported tok/s - (24 x 3584 prompt tokens / 61.16 s = 1406.4 prompt tok/s) = 201.0 output tok/s. The 0.1 difference is rounding.

The report should have said prompt-inclusive token throughput rose with prompt length because it counts prefill, while output goodput fell at batch 16. Batch 48 did not deliver the linearly extrapolated ~3200 tok/s; the observed combined rate was 1298.5 tok/s with 23 preempted sequences. Capacity planning should use workload-specific generated goodput, latency, and preemption, not linear extrapolation from a prompt-inclusive counter.

## B4. Confirmation metric

Pull the serving scheduler's per-run preempted-sequence count. I expect 0 at batch 24, then a nonzero count at batch 32 and a larger count at batch 48; this log reports 0, 7, and 23 respectively. If preemption is the mechanism, the rise should coincide with KV utilization near 0.97 and worsening TTFT/tail latency.
