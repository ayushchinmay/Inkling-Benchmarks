# Inkling Benchmarks

Local tests of Original Inkling 2 Mini and Inkling 2 Mini Unbound V3 across inference engines. Reports record model files and quantization, context length, host hardware, prompt lengths, generation settings, quality checks, and measurement limitations.

- **[Comprehensive comparison and all charts](REPORT.md)**
- [Strata results](Strata/README.md)
- [Basalt results](Basalt/README.md)

AirBench results will be added after the user's Hermes runs. This repository contains benchmark summaries and selected figures.

## Current status

Original Inkling has completed Strata and Basalt measurements. Ollama's performance runs completed, but its sanity suite was interrupted by a Windows video-driver crash. The three-engine comparison is indicative, with different model formats, quantization and memory placement. AirBench, the Basalt community preset and Qwen results are not yet available.

The Unbound model files were removed at the owner's request after the Strata tests; the preserved results remain in the Strata report.
