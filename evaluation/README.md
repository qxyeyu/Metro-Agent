# Evaluation

`dataset.json` 包含 100 条标注问题。运行 `python -m evaluation.evaluator` 可得到工具选择、参数、检索命中和任务成功率。Answer correctness 与 unsupported answer rate 需要进一步接入人工/LLM judge；本地 harness 不虚构这些指标。
