# 原始知识资料

请将已获授权的公开资料放入此目录。`official_*.md` 是从杭州地铁官网公开 API 获取的可追溯快照，保留 URL、抓取日期和文章发布日期；`demo_*.md` 是项目自整理 DEMO。历史文章可能已经过时，回答时必须提示以官网最新页面和车站现场为准。

更新官方快照：

```powershell
python scripts/fetch_official_knowledge.py
python scripts/ingest_knowledge.py
```
