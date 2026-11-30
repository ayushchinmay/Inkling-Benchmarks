# Inkling 2 Mini: benchmark comparison

These tests were run on November 28–29, 2026 on Windows 11, an RTX 5070 Ti (16,303 MiB VRAM), an i7-10700K and 64 GiB RAM. They compare practical configurations, not isolated engine performance. Original and Unbound have different weights and GGUF quantization; Basalt uses an NVFP4/MX8 pack, while Strata and Ollama used the same original GGUF. GPU/CPU placement and batch sizes also differ.

## Engine speed: Original Inkling

![Original Inkling request times by prompt length](figures/01-engine-latency.png)

*Lower latency is better. Times include the conditions described above and use linear axes.*

The bars show the median and range of three requests, on a linear time axis; lower is better. Both prompt lengths are actual token counts. Output was capped at 512 tokens. The Ollama 16K requests all reached the cap, as did the Basalt performance requests; different completion behavior can affect total time.

| Actual prompt | Basalt total | Strata total | Ollama total |
|---|---:|---:|---:|
| 3,423 tokens | 10.22 s | 31.42 s | 243.20 s |
| 13,775 tokens | 12.58 s | 90.95 s | 623.86 s |

At 13,775 input tokens, median prefill/decode speeds were 3,146/63 tokens per second for Basalt, 311/10.7 for Strata, and 31.2/2.84 for Ollama. The Ollama run used four GPU layers and a prompt batch of 64 to fit 64K context. Basalt used its NVFP4/MX8 model, FP16 KV and a 4,096 MiB requested reserve; Strata used GGUF, host FP16 KV and a 1,792 MiB reserve. Ollama did not emit an available first-token measurement.

![First-token and total latency](Basalt/figures/first-comparison.png)

*Lower latency is better. Times include the conditions described above and use linear axes.*

The standard-v1 suite flagged the Strata runs nonconforming because actual prompt lengths fell outside its tokenizer-specific tolerances. Basalt and Ollama reused the same fixtures through adapted clients. Ollama completed the performance requests and 11 of 12 sanity requests before a Windows video-driver timeout; its full quality score is unavailable.

## Quality and model differences

| Test | Original on Strata | Unbound V3 on Strata | Original on Basalt | Original on Ollama |
|---|---:|---:|---:|---:|
| Standard-v1 sanity | 12/12 | 12/12 | 12/12 | Interrupted at 11/12 requests |
| Frozen quality cases | 13/15 | 15/15 | 14/15 | Not run |

These are small task sets, not general intelligence scores. Unbound's FP16 reference also passed 12/12 held-out cases. A static checker initially rejected a correct coding answer; it was corrected and the record regraded. A first Basalt Unbound request failed with an expert-format error, so it has no comparative score. The Unbound model files were removed at the user's request; its completed Strata results remain.

![Quality by model](Strata/figures/quality_by_model.png)

*More passed cases is better; these are small test sets, and invalid cases remain separate.*

## Context length and KV formats — Strata Unbound

The following are native Strata screens, mostly single runs, and use Unbound unless stated otherwise. They show measured prompt length, not proof that a 64K or larger context will always be reliable. FP16 passed 15/15 frozen cases; FP8 passed 14/14 valid cases with one timeout, K8V8 passed 13/14 valid with one timeout, and K8V4 passed 13/15. A later FP8 59K retry passed. These quality observations are not Basalt or Ollama KV comparisons.

![Prefill throughput by context and KV](Strata/figures/prefill_by_context.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![Decode throughput by context and KV](Strata/figures/decode_by_context.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![Quality by KV format](Strata/figures/quality_by_kv.png)

*More passed cases is better; these are small test sets, and invalid cases remain separate.*

![Quality and throughput tradeoff](Strata/figures/quality_throughput.png)

*Higher is better on both axes; marks combine quality and throughput from separate workloads.*

At 49,152 tokens, native Unbound FP16 control measured 4.2 decode tokens/s. An automatic-KV, 6.5 GiB expert, 256-token chunk candidate measured 40.6 tokens/s but passed 14/15 frozen cases, including a 48K retrieval regression. It did not pass the quality gate. These are separate single-run screens; do not treat the speed ratio as a repeated estimate.

## Configuration screens — Strata

The chosen Unbound reference was FP16 host KV, chunk 512, 7.23 GiB GPU experts, 1,792 MiB reserve and one slot. It was selected for the observed quality, not peak throughput. The host-KV, expert placement, lane, chunk and thread screens below are exploratory and may have different host placement or request history.

### Host KV placement and memory

![fp16 kv placement prefill tps](Strata/figures/fp16_kv_placement_prefill_tps.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![fp16 kv placement decode tps](Strata/figures/fp16_kv_placement_decode_tps.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![display vram headroom](Strata/figures/display_vram_headroom.png)

*More free VRAM means more headroom; it is not itself a measure of inference speed.*

### Expert placement, CPU/GPU execution and tuning

![tier](Strata/figures/tier.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![expert execution lanes](Strata/figures/expert_execution_lanes.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![manual chunk](Strata/figures/manual-chunk.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![manual threads](Strata/figures/manual-threads.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

### Serving, original versus Unbound, and cache

![served prefill tps by context](Strata/figures/served_prefill_tps_by_context.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![served decode tps by context](Strata/figures/served_decode_tps_by_context.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![original vs unbound prefill tps](Strata/figures/original_vs_unbound_prefill_tps.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![original vs unbound decode tps](Strata/figures/original_vs_unbound_decode_tps.png)

*Higher tokens per second is faster; conditions and host placement must also be considered.*

![prefix cache unbound fp16 prefix 20261129 004647 238252](Strata/figures/prefix_cache_unbound-fp16-prefix-20261129-004647-238252.png)

*Lower latency is better. Times include the conditions described above and use linear axes.*

![official inkling comparison](Strata/figures/official_inkling_comparison.png)

*Higher prefill throughput and lower time to first token are better; each panel uses its own unit.*

## Other tests and limitations

The Unbound prefix-cache trial at about 59K tokens observed a 375.52 s cold first-token time, 1.17 s warm first-token time and 20.76 s follow-up. This is a cache scenario, not general cold-start performance.

Basalt's community preset was stopped when free GPU memory reached 484 MiB, below the 500 MiB guard, so there is no valid community score. A Windows 0x116 GPU-driver timeout interrupted Ollama. The final monitor sample had 3,845 MiB free VRAM and 44.16 C; this does not establish the crash cause. AirBench and Qwen comparisons remain pending.

## Data and methods

- [Per-request cross-engine performance data](data/original-engine-performance.csv)
- [Strata native and quality run summary](data/benchmark_summary.csv)
- [Strata quality totals](data/quality_totals.csv) · [configuration rankings](data/configuration_ranking.csv) · [rejected configurations](data/rejected_configurations.csv)
- [Full Strata technical report](Strata/Technical_Report.md) · [limitations](Strata/Limitations.md) · [reference settings](Strata/Optimal_Configuration.yaml)
- [Basalt notes and launch command](Basalt/README.md)

Timings use different paths: native throughput, HTTP serving and first-token latency are separate measurements. A comparison is only valid within a shared workload and configuration. Some raw results and fixtures remain on the test machine; the included scripts refer to that local environment and are not a self-contained benchmark distribution.
