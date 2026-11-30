# Strata

The test system uses an RTX 5070 Ti with 16,303 MiB reported VRAM, an Intel i7-10700K, and 64 GiB DDR4 memory. Strata launcher 0.2.22 build 0.1.69 used the NVIDIA Inkling engine 0.1.71.

Both models used 65,536 context, one request slot, FP16 KV with host offload, a 512-token prefill chunk, a 7.23 GiB GPU expert allocation, a 7.38 GiB host expert setting, and a 1,792 MiB VRAM reserve. Vision and drafting were disabled. Route tail skipping was disabled.

| Model | Official standard-v1 sanity | Frozen quality | Official suite time |
|---|---:|---:|---:|
| Original Inkling | 12/12 | 13/15 | 10.22 min |
| Unbound V3 | 12/12 | 15/15 | 13.58 min |

The suite marked both results nonconforming because its token-length tolerances did not match this tokenizer. The original and Unbound GGUFs use different quantization layouts. Each test checks a limited corpus.

The full report includes the original-versus-Unbound performance and quality comparison and additional 64K retrieval tests. Manual AirBench results remain pending.

## Additional measurements

Unbound's FP16 reference passed 12/12 held-out cases, including retrieval through 59K, a tool call, and a coding problem. A correct coding response was first rejected by a static checker and was regraded after the checker was corrected. One FP8 48K request timed out, and its 59K retry passed. The fastest automatic-KV candidate passed 14/15 frozen cases and missed two fields in the 48K case.

![Original and Unbound quality](figures/quality_by_model.png)

![Prefill by context](figures/prefill_by_context.png)

![Decode by context](figures/decode_by_context.png)

![Quality by KV format](figures/quality_by_kv.png)

![Quality and throughput](figures/quality_throughput.png)

![CPU and GPU expert lanes](figures/expert_execution_lanes.png)

![Display VRAM headroom](figures/display_vram_headroom.png)

The remaining figures cover host KV placement, serving throughput, expert residency, thread count, prefill chunk size, prefix caching, and the original-versus-Unbound native comparison. Single-run screens are exploratory.

[Full technical report and graphs](Technical_Report.md) · [Executive summary](Executive_Summary.md) · [Measured reference configuration](Optimal_Configuration.yaml) · [Limitations](Limitations.md)
