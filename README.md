# Inkling 2 Mini on an RTX 5070 Ti

A practical benchmark of Original Inkling 2 Mini and Unbound V3 on one Windows workstation, measured November 28–29, 2026. Basalt was the fastest **tested configuration** for Original Inkling. The results also show the effect of prompt length, KV format and a faster configuration that missed a quality gate.

## Test system and engines

| Component | Test configuration |
|---|---|
| GPU | NVIDIA GeForce RTX 5070 Ti, 16,303 MiB reported VRAM |
| CPU | Intel Core i7-10700K, 8 cores / 16 threads |
| System memory | 64 GiB DDR4 |
| OS and driver | Windows 11 Home build 26300; NVIDIA driver 621.40; CUDA UMD 13.5; PCIe Gen 3 x16 under inference |
| Basalt | 0.6.0; Original NVFP4/MX8 `.basalt` pack; FP16 KV; 64K context; one slot; 4,096 MiB requested reserve |
| Strata | Launcher 0.2.22 build 0.1.69; NVIDIA Inkling engine 0.1.71; GGUF; host FP16 KV; 64K context; one slot; 1,792 MiB requested reserve |
| Ollama | 0.40.19; same Original GGUF as Strata; four GPU layers, batch 64; 64K context |

The engines used different model formats, quantization and CPU/GPU placement. The figures compare these **complete configurations**; they do not isolate engine code. Output length, host placement and caching affect results.

## Speed across engines

![End-to-end request time](figures/01-engine-latency.png)

The prompt lengths are actual tokens. Bars are medians of three requests and whiskers show their range. Total time includes prompt processing and generation; the output cap was 512 tokens. Basalt measured 12.58 s at 13,775 input tokens, versus 90.95 s for Strata and 623.86 s for Ollama. Basalt's performance requests and Ollama's 16K requests reached the output cap.

![Prefill and decode speed](figures/02-engine-throughput.png)

The chart shows median prompt-processing and token-generation throughput at 13,775 input tokens. Axes use logarithmic scales to make the three configurations visible. These are HTTP serving results and should not be compared directly to the native screens below.

## Quality and context

![Frozen quality results](figures/04-quality.png)

The frozen checks contain only 15 synthetic cases per condition. Unbound FP16 on Strata passed 15/15 and Original passed 13/15; Original on Basalt passed 14/15. FP8 and K8V8 each had a timeout; the chart keeps those cases separate. The Ollama run crashed before this suite could run. A coding checker was corrected for the separate Unbound held-out test; it then passed 12/12.

![Native Strata Unbound context and KV](figures/03-context-kv.png)

These are mostly **single-run native Strata Unbound screens**, with host KV. They are not Basalt or Ollama KV measurements. As the prompt grew, generation slowed sharply in this setup. Measured prompt lengths do not establish a reliable maximum context.

## When faster was not the best choice

![Faster candidate compared with FP16 host reference](figures/05-quality-speed-tradeoff.png)

At 49,152 input tokens, the automatic-KV candidate measured 40.6 decode tokens/s versus 4.2 for the FP16 host-KV reference, while prefill was slower. These are separate single-run native screens with different expert and chunk settings. The faster candidate passed 14/15 frozen cases and missed two fields in a 48K retrieval case, so it failed the quality gate.

## Limits and next tests

- The Strata standard-v1 runs were marked **nonconforming** because the prompt lengths fell outside tokenizer-specific tolerances. Basalt and Ollama reused the same fixtures through adapted clients.
- Ollama's performance requests completed, but a Windows GPU-driver timeout interrupted its sanity suite. The root cause is unconfirmed.
- Basalt's community preset was stopped below the 500 MiB free-VRAM floor; no complete community result exists. AirBench and Qwen results are pending.
- Unbound model files were removed at the owner's request; its preserved Strata measurements remain in the report.

## Explore the evidence

- [Complete report and all additional plots](REPORT.md)
- [Strata technical report](Strata/Technical_Report.md) and [limitations](Strata/Limitations.md)
- [Basalt results](Basalt/README.md) and [Hermes Desktop setup](Basalt/Hermes_Desktop.md)
- [Per-request engine measurements](data/original-engine-performance.csv), [native run data](data/benchmark_summary.csv), and [quality totals](data/quality_totals.csv), [frozen-case counts](data/frozen-quality.csv)
- [Chart generation script](tools/frontpage_charts.py)

## Launch Inkling in Hermes

In a new PowerShell 7 window, run `basalt start inkling` to start **Prime v1.1** with a 65,536-token limit and dynamic vision. In Hermes Desktop select profile `ai-research` and model `inkling-2-mini-prime-v1.1`; see the [setup guide](Basalt/Hermes_Desktop.md). `basalt start original` launches the original model instead. The charts above measure the earlier Original and Unbound configurations, not Prime. Qwen has not yet been inference-tested.

