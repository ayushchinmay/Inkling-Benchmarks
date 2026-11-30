# Basalt

Basalt 0.6.0 was tested on the same Windows machine using the publisher's Original Inkling NVFP4/MX8 pack. The test used one GPU, 65,536 context, FP16 KV, one request slot, vision off, drafting off, and a 4,096 MiB requested VRAM reserve. The matching Strata test used a different GGUF quantization and a 1,792 MiB requested reserve. Both used the same benchmark questions and sampling requests.

| Model and backend | Sanity | Frozen quality | 13,775-token first token | 13,775-token total |
|---|---:|---:|---:|---:|
| Original Inkling on Strata | 12/12 | 13/15 | 43.30 s | 91.0 s |
| Unbound V3 on Strata | 12/12 | 15/15 | 79.69 s | 124.9 s |
| Original Inkling on Basalt | 12/12 | 14/15 | 4.59 s | 12.58 s |
| Original Inkling on Ollama | Interrupted (11 of 12 requests saved) | Not run | Not emitted | 623.86 s |

The performance values are medians of three runs. Ollama used the same GGUF as Strata with four GPU layers and 64-token prompt batches. Its streamed first-token timing was unavailable. Every Basalt performance request reached the 512-token generation cap. The standard-v1 fixtures and their installed scoring code were reused against Basalt's OpenAI-compatible endpoint. Basalt's results are an adapted run of those fixtures.

![First comparison of first-token and total request latency](figures/first-comparison.png)

The first Basalt launch used a 1,792 MiB requested reserve. The Windows display-memory monitor observed 332 MiB free and stopped the run at the 500 MiB floor. The completed run used 4,096 MiB and retained more headroom. The model formats, quantization, and memory placement differ, so the observed speed difference includes all of those factors.

Unbound V3 on Basalt and Ollama were not completed before the model was removed. Original Inkling on Ollama completed the performance requests and 11 of 12 sanity requests before Windows crashed. Windows logged a 0x116 video-driver timeout and identified nvlddmkm.sys as possibly related. The last hardware sample reported 3,845 MiB free GPU memory and 44.16 C. These observations do not establish the root cause. No completed Ollama sanity score is reported.

A Hermes-compatible Original Inkling profile uses the same principal settings as the completed benchmark. Launch it from PowerShell:

    & 'E:\Softwares\Basalt\basalt-v0.6.0-windows-x64\bin\basalt.exe' serve --config 'E:\Softwares\Basalt\inkling-original-hermes-64k.json'

The original-model profile listens on 127.0.0.1:8080 and was checked with a short successful API request. Hermes now defaults to the separately tested Prime alias; select the original alias when using this original-model profile.



## Community benchmark and Hermes

The community preset was interrupted after the conversation fixture when GPU free memory reached 484 MiB, below the 500 MiB guard. Its 128.6 token/s fixture is incomplete and is not a community score. The preset does not accept custom reserve settings.

The Original model profile `inkling-original-hermes-64k.json` was launched successfully at 65,536 context, and a short API request returned HTTP 200. The Unbound pack was removed at the user's request after its Basalt 0.6.0 first request failed due to an expert format error.

[Hermes Desktop setup](Hermes_Desktop.md)

[AirBench host-side setup record](AirBench_Setup.md)

The historical AirBench setup record describes Original Inkling. Prime v1.1 is now the default Inkling shortcut and has a separate vision-enabled profile; its results are not included in the tables above.

The Prime v1.1 pack was converted from the publisher's verified pre-merged checkpoint. All ten Basalt sections passed their stored checksums. Prime returned the correct answer to a simple synthetic image and produced the requested synthetic tool call. The `ai-research` Hermes CLI returned `READY`; a Desktop image attachment should still be checked by the user.
