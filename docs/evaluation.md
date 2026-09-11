# Evaluation Plan

Prompt V1 is the concise routing prompt; V2 adds explicit subtask decomposition and evidence binding. Compare tool selection errors, argument errors, unsupported answers and multi-tool failures on `evaluation/dataset.json`.

No accuracy numbers are claimed before running the harness with a configured provider. The current deterministic Mock LLM is intended for regression tests, not a scientific quality benchmark.
