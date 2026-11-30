# AirBench setup: Original Inkling on Basalt

This is a host-side record of the running text-only configuration observed on November 29, 2026. An agent running inside the execution container may not be able to verify the inference GPU, host server, model pack, or host operating system. Do not replace unobserved sampling values with guesses.

| Item | Observed setting |
|---|---|
| Model | Thinking Machines Inkling 2 Mini; `jesdga/Inkling-2-Mini-Basalt` NVFP4/MX8 pack |
| Model SHA-256 | `28ec70723feaa037942a02f55b9d5e898276f3e62a3b1fa083745f932a041b99` |
| Runtime | Basalt 0.6.0, Windows x64 |
| Endpoint / alias | `http://127.0.0.1:8080/v1`; `inkling-2-mini-sq-20` |
| Hermes route | `lmstudio` provider label, routed to Basalt, profile `ai-research` |
| Hermes Agent | v0.23.0, local commit `2bd378ed1b8d`; Electron Desktop |
| Context / KV | 65,536 tokens; FP16 KV; one slot |
| Vision / drafting | Vision off; `spec: 1` (drafting off) |
| VRAM reserve | 4,096 MiB requested; not a guarantee of physical free VRAM |
| Host | Windows 11 Home build 26300; i7-10700K; 64 GiB DDR4; RTX 5070 Ti 16,303 MiB; driver 621.40; CUDA UMD 13.5 |
| Sandbox | Docker backend, image `nousresearch/hermes-sandbox:desktop`. The agent reported Debian 13 under WSL2 with no accessible GPU; sandbox memory is separate from host RAM. |
| Reasoning | `xhigh` in profile; server applied its own per-request thinking budget |
| Sampling | Not established for all requests; inspect individual request records before reporting. |

These settings document the benchmark run; changing a model alias or route mid-run would make later results harder to interpret. This file contains no AirBench credentials.
