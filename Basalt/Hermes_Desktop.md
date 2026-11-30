# Using Inkling Prime with Hermes Desktop

The `ai-research` profile is configured for model `inkling-2-mini-prime-v1.1`, with provider label `lmstudio` and endpoint `http://127.0.0.1:8080/v1`. Basalt serves this OpenAI-compatible API; LM Studio does not need to run. The default and health profiles point to the same Prime endpoint.

1. Open a new PowerShell 7 window and run `basalt start inkling`. Leave it open. If Prime is already running on port 8080, use that server rather than launching a second one.
2. Wait for Basalt to report that it is ready, or open [the local dashboard](http://127.0.0.1:8080/).
3. In Hermes Desktop, choose the local gateway and **ai-research** profile in the Sessions sidebar. Start a new chat, and choose `inkling-2-mini-prime-v1.1` in the composer model picker. The picker can retain a previous selection.
4. Send a short text or image message. The server was tested with a synthetic red-square image, which it identified correctly. The Hermes native-image routing decision was also verified for the three Basalt-backed profiles; the complete Desktop attachment path still needs a user-side check.

For the original model, stop the Prime server first, then run `basalt start original` and select `inkling-2-mini-sq-20` in Hermes. Do not load both large models at once. The 64K setting is a configured context limit, not a demonstrated reliable maximum.

Qwen Flash Next's file has been downloaded and its publisher SHA-256 verified. It still requires a memory-fit and inference test before it is configured in Hermes.
