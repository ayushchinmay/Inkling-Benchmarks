# Executive Summary

The FP16 reference passed **15 of 15 frozen cases** with 15 valid responses on engine 0.1.71.
The reference kept at least 1211 MiB sampled VRAM free. The highest sampled GPU temperature was 45.5 °C.
The 59,097-token retrieval case took 657.3 seconds.
Unbound passed 12/12 held-out cases, including retrieval through 59K, a tool call, and a coding task.
Original Inkling passed 13/15 cases on the same frozen corpus and generated valid responses for 15 cases.

At 49,152 native prompt tokens, the 6.50 GiB expert / 256 chunk / automatic KV candidate decoded at 40.6 tokens/s, compared with 4.2 for forced-host KV. Prefill measured 166.3 versus 214.5 tokens/s. The lowest sampled free VRAM for the candidate was 763 MiB. Each number comes from one pinned native run.
The candidate passed 14/15 frozen cases. Its 48K retrieval errors blocked deployment.

On the 59K serving workload, first-token latency was 375.52 seconds cold, 1.17 seconds with a repeated prompt, and 20.76 seconds for a follow-up turn.

The 1,024-token prefill chunk passed 14/15 frozen cases with 1 paired regressions. Frozen quality gate passed False.

At 7.23 GiB with a 512-token chunk, automatic FP16 KV mapping reached the 500 MiB free-VRAM abort threshold. The recovery condition uses forced host KV, a 1,792 MiB requested reserve, and retains a 65,536-token window.

35 native throughput trials and 75 total closed attempts are recorded. Production selection requires paired quality and serving evidence.

The technical report lists the measured conditions and their test coverage.
