# Technical Report

- Measurement dates in Eastern time 2026-11-28, 2026-11-29.
- Windows 11 Home build 26300. Intel Core i7-10700K with eight physical cores and sixteen logical threads.
- Four DDR4 DIMMs totaling 64 GiB. RTX 5070 Ti with 16,303 MiB reported VRAM.
- NVIDIA driver 621.40 and CUDA UMD 13.5. PCIe reached Gen 3 x16 under inference.
- Strata launcher 0.2.22 build 0.1.69. Native engine 0.1.71. Ollama 0.40.19 with no loaded model at preflight.

## Model identity

On-disk GGUF metadata entries for the tokenizer and chat template matched byte for byte. The original has 186 Q8_0 tensors and 40 IQ4_NL tensors alongside 478 F32 tensors. Unbound has 140 Q8_0, 73 Q4_K, 12 Q5_0, one Q6_K, and 478 F32 tensors. The weights and quantization layouts differ, so a model-to-model difference includes quantization.

## Paired quality

| Condition | Passed | Valid | Observed | Correct fields / gradeable fields | Length failures | Timeouts | Complete |
|---|---:|---:|---:|---:|---:|---:|---|
| original-fp16-frozen | 13 | 15 | 15 | 38 / 40 | 0 | 0 | True |
| unbound-final-frozen | 14 | 15 | 15 | 39 / 40 | 0 | 0 | True |
| unbound-fp16-fast-frozen | 14 | 15 | 15 | 38 / 40 | 0 | 0 | True |
| unbound-fp16-frozen | 15 | 15 | 15 | 40 / 40 | 0 | 0 | True |
| unbound-fp16-heldout | 12 | 12 | 12 | 64 / 64 | 0 | 0 | True |
| unbound-fp16-k8v4-review | 1 | 2 | 2 | 13 / 14 | 0 | 0 | True |
| unbound-fp16-logprobs | 0 | 0 | 0 | 0 / 0 | 0 | 0 | False |
| unbound-fp16-long-repeat | 2 | 3 | 3 | 20 / 21 | 0 | 0 | True |
| unbound-fp8-frozen | 14 | 14 | 15 | 33 / 33 | 0 | 1 | True |
| unbound-fp8-logprobs | 0 | 0 | 0 | 0 / 0 | 0 | 0 | False |
| unbound-k8v4-frozen | 13 | 15 | 15 | 38 / 40 | 0 | 0 | True |
| unbound-k8v4-k8v4-review | 0 | 2 | 2 | 12 / 14 | 0 | 0 | True |
| unbound-k8v8-frozen | 13 | 14 | 15 | 32 / 33 | 0 | 1 | True |

FP16 passed the first 48K case and returned an incorrect reverse-end code in the two pinned repeats. The initial launch used pageable experts and the full short-case sequence before retrieval. Host placement and the request history both varied.

Prompt tokens come from OpenAI-compatible usage. The frozen corpus uses temperature 0, top-p 1, and the installed server default reasoning effort. Long cases receive 6,000 completion tokens. Short cases receive 4,096. A conservative Anthropic endpoint count checks available room before submission. The actual chat usage and finish reason determine grading eligibility.

### Paired decision records

- unbound-final-frozen vs. unbound-fp16-frozen. 15 pairs, 1 regressions, 0 gains, 0 invalid pairs. Initial gate passed False.
- unbound-fp16-fast-frozen vs. unbound-fp16-frozen. 15 pairs, 1 regressions, 0 gains, 0 invalid pairs. Initial gate passed False.
- unbound-fp8-frozen vs. unbound-fp16-frozen. 15 pairs, 0 regressions, 0 gains, 1 invalid pairs. Initial gate passed False.
- unbound-k8v4-frozen vs. unbound-fp16-frozen. 15 pairs, 2 regressions, 0 gains, 0 invalid pairs. Initial gate passed False.
- unbound-k8v8-frozen vs. unbound-fp16-frozen. 15 pairs, 1 regressions, 0 gains, 1 invalid pairs. Initial gate passed False.
- unbound-final-heldout vs. unbound-fp16-heldout. 0 pairs, 0 regressions, 0 gains, 0 invalid pairs. Initial gate passed False.
- unbound-k8v4-k8v4-review vs. unbound-fp16-k8v4-review. 2 pairs, 1 regressions, 0 gains, 0 invalid pairs. Initial gate passed False.

## Native benchmarks

The quality-versus-throughput figure pairs two workloads by runtime configuration. Each mark labels host expert placement for the native throughput measurements. The frozen quality runs have their own placement records in the benchmark summary.

| Run | Actual prompt | Prefill TPS | Decode TPS | GPU experts | Host placement | Min free VRAM (MiB) |
|---|---:|---:|---:|---:|---|---:|
| fp16-auto-6.5-chunk-256-16384-r1 | 16384 | 170.0 | 45.5 | 1335 | pinned | 1661.0 |
| fp16-auto-6.5-chunk-256-4096-r1 | 4096 | 170.6 | 46.0 | 1335 | pinned | 2114.0 |
| fp16-auto-6.5-chunk-256-49152-r1 | 49152 | 166.3 | 40.6 | 1335 | pinned | 763.0 |
| fp16-auto-6.5-chunk-256-59000-r1 | 59000 | 163.9 | 43.6 | 1335 | pinned | 791.0 |
| fp16-host-control-59000-r1 | 59000 | 196.8 | 3.8 | 1485 | pinned | 1717.0 |
| manual-chunk-1024-16384-r1 | 16384 | 251.5 | 11.6 | 1485 | pinned | 1194.0 |
| manual-chunk-256-16384-r1 | 16384 | 176.1 | 11.5 | 1485 | pinned | 1797.0 |
| manual-lane-cpu-16384-r1 | 16384 | 151.2 | 9.2 | 1485 | pageable | 1483.0 |
| manual-lane-gpu-16384-r1 | 16384 | 150.5 | 8.5 | 1485 | pageable | 1488.0 |
| manual-start-16384-r1 | 16384 | 228.4 | 11.8 | 1485 | pinned | 1608.0 |
| manual-threads-12-16384-r1 | 16384 | 246.3 | 11.3 | 1485 | pinned | 1216.0 |
| manual-threads-16-16384-r1 | 16384 | 221.3 | 11.3 | 1485 | pageable | 1268.0 |
| manual-threads-4-16384-r1 | 16384 | 251.8 | 11.5 | 1485 | pinned | 1224.0 |
| manual-threads-8-16384-r1 | 16384 | 253.3 | 11.4 | 1485 | pinned | 1376.0 |
| original-fp16-control-16384-r1 | 16384 | 402.4 | 10.7 | 1613 | pageable | 1951.0 |
| original-fp16-control-49152-r1 | 49152 | 362.4 | 3.8 | 1613 | pageable | 1864.0 |
| original-fp16-control-59000-r1 | 59000 | 307.1 | 3.3 | 1613 | pageable | 1947.0 |
| original-fp16-lower-49152-r1 | 49152 | 389.6 | 4.1 | 1450 | pinned | 2519.0 |
| tier-fp16-6.5-16384-r1 | 16384 | 221.6 | 11.7 | 1335 | pinned | 2666.0 |
| tier-fp16-control-16384-r1 | 16384 | 228.6 | 11.8 | 1485 | pinned | 1925.0 |
| tier-fp16-control-49152-r1 | 49152 | 213.7 | 4.2 | 1485 | pinned | 1769.0 |
| tier-fp16-control-49152-r2 | 49152 | 174.8 | 3.6 | 1485 | pageable | 1641.0 |
| tier-fp16-control-49152-r3 | 49152 | 194.6 | 4.1 | 1485 | pinned | 1184.0 |
| unbound-fp16-1024-r1 | 1024 | 242.6 | 43.4 | 1485 | pinned | 1408.0 |
| unbound-fp16-16384-r1 | 16384 | 228.9 | 11.5 | 1485 | pinned | 1470.0 |
| unbound-fp16-32768-r1 | 32768 | 221.0 | 6.0 | 1485 | pinned | 1322.0 |
| unbound-fp16-4096-r1 | 4096 | 236.4 | 25.9 | 1485 | pinned | 1435.0 |
| unbound-fp16-49152-r1 | 49152 | 214.5 | 4.2 | 1485 | pinned | 1463.0 |
| unbound-fp8-16384-r1 | 16384 | 226.2 | 9.9 | 1485 | pinned | 1522.0 |
| unbound-fp8-4096-r1 | 4096 | 236.6 | 26.1 | 1485 | pinned | 1651.0 |
| unbound-fp8-49152-r1 | 49152 | 208.2 | 4.4 | 1485 | pinned | 1615.0 |
| unbound-k8v4-16384-r1 | 16384 | 229.4 | 11.9 | 1485 | pinned | 1594.0 |
| unbound-k8v4-49152-r1 | 49152 | 216.8 | 4.7 | 1485 | pinned | 1662.0 |
| unbound-k8v8-16384-r1 | 16384 | 226.2 | 11.0 | 1485 | pinned | 1548.0 |
| unbound-k8v8-49152-r1 | 49152 | 207.8 | 4.4 | 1485 | pinned | 1598.0 |

## Engine behavior

The executable is a CUDA 13.0 build for SM architectures 75, 80, 86, 89, and 120. The native Unbound log reports sm120_tc=1. The installed settings register documents STRATA_INK_EXACT unset as an automatic launch probe, 0 as the cold-expert CPU lane, and 1 as the GPU copy-in lane. Placement and lane are captured in each engine log.

## Serving and deployment

Independent native and HTTP trials use the same pinned engine executable. The OpenAI model ID is shared. The runner records the real executable, environment, and model weight path.
The official standard-v1 length tolerances apply to its tokenizer-specific workload. Local paired results require equal actual token counts, and the suite output retains its conformity status.

### Strata standard-v1

| Model | Sanity passed | Tool calls passed | Suite runtime (seconds) | Status |
|---|---:|---:|---:|---|
| Original Inkling | 12/12 | 4/4 | 613.14 | nonconforming |
| Unbound V3 | 12/12 | 4/4 | 814.53 | nonconforming |

Both official runs used pageable host experts, forced-host FP16 KV, one slot, a 512-token prefill chunk, and the same frozen suite. The nominal 4K and 16K performance prompts were 3,423 and 13,775 tokens for both models. Strata retains its nonconforming label.
The first Unbound suite stored 18 completed request records before the local tool session ended. The fresh official rerun produced its complete artifact.

### Unbound prefix cache

The isolated FP16 serving trial recorded 12 of 12 requested streams. Attempt status completed. Each row represents one request. First-token latency includes streamed reasoning. Generation was capped at 256 tokens.

| Scenario | Actual input tokens | Reused tokens | First token (s) | Wall time (s) | Finish |
|---|---:|---:|---:|---:|---|
| cold | 4062 | 0 | 21.312 | 30.672 | stop |
| warm | 4062 | 4061 | 0.171 | 8.609 | stop |
| extend | 4166 | 4061 | 2.922 | 9.094 | stop |
| cold | 16357 | 0 | 96.109 | 117.344 | stop |
| warm | 16357 | 16356 | 0.344 | 22.578 | stop |
| extend | 16463 | 16356 | 6.797 | 22.125 | stop |
| cold | 49154 | 0 | 309.422 | 386.812 | stop |
| warm | 49154 | 49153 | 1.235 | 75.782 | stop |
| extend | 49259 | 49153 | 17.750 | 71.094 | stop |
| cold | 59010 | 0 | 375.516 | 451.016 | stop |
| warm | 59010 | 59009 | 1.172 | 75.266 | stop |
| extend | 59117 | 59009 | 20.765 | 72.390 | stop |

## Failed and invalid attempts

- original-fp16-frozen (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- unbound-final-frozen (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- unbound-final-heldout (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- unbound-fp16-frozen (auto, reserve 1024 MiB). RuntimeError: Sustained low RAM or VRAM
- unbound-fp16-frozen (auto, reserve 1792 MiB). RuntimeError: Sustained low RAM or VRAM
- unbound-fp16-heldout (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- unbound-fp16-heldout (on, reserve 1792 MiB). TimeoutError: Experiment or phase time budget exhausted
- unbound-fp16-logprobs (on, reserve 1792 MiB). HTTPError: HTTP Error 400: Bad Request
- unbound-fp8-frozen (on, reserve 1792 MiB). TimeoutError: timed out
- unbound-fp8-frozen (on, reserve 1792 MiB). TimeoutError: Experiment or phase time budget exhausted
- unbound-fp8-frozen (on, reserve 1792 MiB). RuntimeError: Prelaunch resource gate
- unbound-fp8-logprobs (on, reserve 1792 MiB). HTTPError: HTTP Error 400: Bad Request
- unbound-k8v8-frozen (on, reserve 1792 MiB). TimeoutError: timed out
- manual-kv_offload-auto-16384-r1 (auto, reserve 1792 MiB). RuntimeError: Sustained low RAM or VRAM
- manual-lane-cpu-16384-r1 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- manual-lane-gpu-16384-r1 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-control-16384-r1 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-control-16384-r2 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-control-16384-r3 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-control-49152-r1 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-lower-16384-r1 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-lower-16384-r2 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- original-fp16-lower-16384-r3 (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- tier-fp16-7.75-16384-r1 (on, reserve 1792 MiB). RuntimeError: 48 GiB launch target not met for expanded expert pool
- unbound-fp16-serving (on, reserve 1792 MiB). RuntimeError: Another engine is active: strata-inkling.exe (14892)
- unbound-fp16-serving (on, reserve 1792 MiB). Local tool sessions disappeared before Strata wrote a final standard-v1 result. Server stopped during case 19; raw telemetry preserved.

### Decisions and preflight gates

- fidelity. Inkling logprobs request declined by installed API. Prioritize safe FP16 auto-placement and apply headroom rungs.
- tier. 8.25 GiB skipped after the preceding allocation did not qualify.
- manual. Chunk 2048 skipped because its preceding rung lacked expansion headroom.
- manual-kv-offload-off. Full device-only FP16 KV allocation was not safe to force under measured display pressure.
- final. Combined configuration did not satisfy the frozen and held-out quality gate.
- original. Persisted native checkpoint. Retry stages skipped during CUDA cleanup, then prioritize serving and paired quality.
- serving. Local tool sessions disappeared before Strata wrote a final standard-v1 result. Server stopped during case 19; raw telemetry preserved.
- final. Time budget exhausted; operator may raise the documented budgets before resuming.
- kv-extra. Time budget exhausted; operator may raise the documented budgets before resuming.

Host pinning is part of the condition. A pinned-to-pageable change prevents throughput attribution. Sampled VRAM and temperatures can miss short peaks.

## Reproducibility

The manifest, executable and model hashes, installed CLI help, frozen corpus, raw responses, and per-attempt telemetry are retained in this campaign folder. Historical measurements sit outside the campaign.

### Grading and concurrent activity

The held-out coding response used an equivalent ordering of the clamp operations. The static matcher was extended after inspecting the response, and the original response and correction are retained in the local records. No generated code was executed. A Basalt model download ran during part of the held-out test. Its latency measurements should not be compared with isolated throughput trials.

## Graphs

### Official Strata suite comparison

![Official Strata suite comparison](figures/official_inkling_comparison.png)

### Original and Unbound native prefill

![Original and Unbound native prefill](figures/original_vs_unbound_prefill_tps.png)

### Original and Unbound native decode

![Original and Unbound native decode](figures/original_vs_unbound_decode_tps.png)

### KV format prefill by context length

![KV format prefill by context length](figures/prefill_by_context.png)

### KV format decode by context length

![KV format decode by context length](figures/decode_by_context.png)

### Measured serving prefill

![Measured serving prefill](figures/served_prefill_tps_by_context.png)

### Measured serving decode

![Measured serving decode](figures/served_decode_tps_by_context.png)

### Frozen quality by KV format

![Frozen quality by KV format](figures/quality_by_kv.png)

### Original and Unbound quality

![Original and Unbound quality](figures/quality_by_model.png)

### CPU and GPU expert execution lanes

![CPU and GPU expert execution lanes](figures/expert_execution_lanes.png)

### Quality and native throughput

![Quality and native throughput](figures/quality_throughput.png)

### FP16 placement and prefill

![FP16 placement and prefill](figures/fp16_kv_placement_prefill_tps.png)

### FP16 placement and decode

![FP16 placement and decode](figures/fp16_kv_placement_decode_tps.png)

### Expert residency

![Expert residency](figures/tier.png)

### CPU thread scaling

![CPU thread scaling](figures/manual-threads.png)

### Prefill chunk scaling

![Prefill chunk scaling](figures/manual-chunk.png)

### Display VRAM headroom

![Display VRAM headroom](figures/display_vram_headroom.png)

### Prefix-cache latency

![Prefix-cache latency](figures/prefix_cache_unbound-fp16-prefix-20261129-004647-238252.png)

Each native screen is identified by its condition and host memory placement in the table above. Individual points with one sample are exploratory. Comparisons with incomplete quality records and invalid requests are retained in the quality table.

