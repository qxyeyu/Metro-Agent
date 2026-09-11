"""Fetch a small, auditable snapshot from the public Hangzhou Metro website.

The API is public content used by https://www.hzmetro.com.  This script keeps
the URL and retrieval date in each Markdown file so the snapshot can be
re-built when the website changes.
"""
from __future__ import annotations
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://www.hzmetro.com/api"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT = Path(__file__).resolve().parents[1] / "data" / "official_stations.json"
LINES_OUT = Path(__file__).resolve().parents[1] / "data" / "official_lines.json"

def get_json(url: str, method: str = "GET", body: bytes | None = None, content_type: str | None = None):
    req = Request(url, data=body, method=method)
    req.add_header("User-Agent", "Mozilla/5.0 (compatible; MetroAgentKnowledge/1.0)")
    req.add_header("Accept", "application/json,text/plain,*/*")
    if content_type: req.add_header("Content-Type", content_type)
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def fetch_article(article_id: int, filename: str, category: str) -> None:
    payload = get_json(f"{BASE}/section/articleInfo?{urlencode({'articleId': article_id})}")
    data = payload.get("data") or {}
    content = data.get("contentText") or data.get("introduction") or ""
    text = "\n".join([
        f"title: {data.get('articleTitle', '')}",
        "source: 杭州地铁官网",
        f"url: {BASE}/section/articleInfo?articleId={article_id}",
        f"retrieved_at: {date.today().isoformat()}",
        f"category: {category}",
        "",
        content.strip(),
        "",
        f"说明：本文由杭州地铁官网公开 API 返回，文章发布日期为 {data.get('publishTime', '未知')}。具体规则和服务请以官网最新页面及车站现场为准。",
    ])
    (RAW / filename).write_text(text, encoding="utf-8")

def fetch_operation_snapshot() -> None:
    payload = get_json(f"{BASE}/operation/all", method="POST", body=b"", content_type="application/x-www-form-urlencoded")
    data = payload.get("data") or {}
    stations = []
    for item in data.get("stationlist", []):
        stations.append({
            "station_name": item.get("stationName"),
            "alias": item.get("baiduStationName"),
            "lines": item.get("lineList", []),
            "description": item.get("description", ""),
            "station_code": item.get("stationCode"),
            "source": f"{BASE}/operation/all (POST)",
            "retrieved_at": date.today().isoformat(),
            "data_notice": "official public snapshot; verify current station notices",
        })
    OUT.write_text(json.dumps(stations, ensure_ascii=False, indent=2), encoding="utf-8")
    line_sequences = {}
    for line_name, directions in (data.get("subwaySiteDetail") or {}).items():
        if directions:
            line_sequences[line_name] = [x.get("sitName") for x in (directions[0].get("allStation") or []) if x.get("sitName")]
    LINES_OUT.write_text(json.dumps(line_sequences, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = []
    for line in data.get("lineList", []):
        lines.append({k: line.get(k) for k in ("lineCode", "lineName", "otherName", "description")})
    line_doc = [
        "title: 杭州地铁公开运营线网与站点快照",
        "source: 杭州地铁官网",
        f"url: {BASE}/operation/all (POST)",
        f"retrieved_at: {date.today().isoformat()}",
        "category: station",
        "",
        "以下内容来自官网公开运营接口，包含线路描述与站点名称/线路归属，用于站点查询和基础路线辅助。它是抓取时的公开快照，不代表实时运营状态。",
        "",
    ]
    for line in lines:
        line_doc.append(f"{line['lineName']}：{line['description']}")
    line_doc.extend(["", "站点快照总数：" + str(len(stations)), "路线、首末班及临时调整请以官网最新信息为准。"])
    (RAW / "official_line_network_snapshot.md").write_text("\n".join(line_doc), encoding="utf-8")

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_article(1009, "official_ride_knowledge.md", "passenger_service")
    fetch_article(1081, "official_security_baggage_rules.md", "security")
    fetch_article(1257, "official_accessibility_guide.md", "accessibility")
    fetch_article(1255, "official_wheelchair_service.md", "accessibility")
    fetch_article(1302, "official_luggage_storage_history.md", "passenger_service")
    fetch_operation_snapshot()
    print("Official knowledge snapshot written to data/raw and data/official_stations.json")
