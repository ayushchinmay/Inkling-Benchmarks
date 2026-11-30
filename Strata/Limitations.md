# Limitations

- The requested starting FP16 configuration with automatic KV placement failed the selected free-VRAM floor twice. The recovery baseline changes KV placement and the requested VRAM reserve. Persisting and validating an optimized launcher preset requires separate evidence.
- The target of 48 GiB free RAM was unavailable in early measurements. Engine logs independently established pinned versus pageable host placement. Windows memory pressure and the desktop display load can move the setup across the pinning threshold.
- CPU package temperature could not be measured by a verified local sensor. ACPI WMI showed access denied. GPU temperature, available RAM, VRAM, and paging counters were sampled.
- Each quality request has a fixed generation budget. The reference uses the installed default reasoning policy, including its separate reasoning ceiling. A length failure is recorded as invalid.
- An elapsed experiment or phase budget can interrupt a request. The attempt log records that interruption separately from a request that reaches its own timeout.
- The initial FP8 59K rerun was interrupted by the campaign time limit. A later retry passed. The earlier 48K FP8 request timeout remains part of the quality evidence.
- The frozen grader checks JSON field names, data types, and values and accepts a single Markdown JSON fence. The OpenAI telemetry count establishes actual prompt length. The precheck uses a different API dialect and a safety margin. The coding grader accepts a small set of statically checked structures. It can reject a correct alternative implementation. Tool requests use synthetic schemas and record emitted calls without executing them.
- The installed API rejected the top-logprobs probe with HTTP 400 and identified Inkling-2-Mini logprobs as unsupported. The native help advertises KL-divergence evaluation, but no verified reference-logit exporter or binary format was available. KL, next-token agreement, and perplexity remain unmeasured.
- Standard-v1 uses specific tokenizer tolerances. It can mark Inkling runs nonconforming even when the raw workload is usable for a local paired comparison.
- A same-weights Ollama comparison requires confirming the chat template, host context configuration, generation policy and tokenizer usage. The original weight path is a hardlink to the Ollama blob. Same GGUF bytes establish weight identity only.
- Native synthesis and short fixed-corpus generation probe different performance paths. Reference and repeat workloads can also cross the host pinning threshold. Throughput comparisons should use the same host placement class.
- Finite paired cases cover some failure modes. The campaign cannot establish quality equivalence across all agent workloads.
- The faster FP16 candidates missed fields in the frozen retrieval suite. The FP16 reference passed its held-out set, and candidate-specific held-out validation remained gated on a frozen pass.

