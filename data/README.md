# 数据说明

`stations.json` 与 `routes.json` 是明确标记为 `static demo data` 的结构化演示数据，不代表杭州地铁官方系统或实时状态。

知识文档放在 `data/raw/`，每份 Markdown 使用以下 metadata 头：`title`、`source`、`url`、`retrieved_at`、`category`。category 支持 `passenger_service`、`ticket`、`security`、`accessibility`、`station`、`other`。

已核验的官方快照由 `scripts/fetch_official_knowledge.py` 从杭州地铁官网公开 API 获取：`https://www.hzmetro.com/api/section/articleInfo`、`https://www.hzmetro.com/api/operation/all`。运行该脚本会更新 `official_*.md`、`official_stations.json` 和 `official_lines.json`，随后再运行 ingestion。
