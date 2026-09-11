import json
from pathlib import Path
from typing import Any
NAME="station_query"
DESCRIPTION="查询 data/stations.json 中已登记站点的线路、出入口、无障碍和服务设施；不编造站点，也不提供实时状态。"
def _normalize(station: dict[str, Any]) -> dict[str, Any]:
    if "exits" in station and "accessibility" in station:
        return station
    desc = station.get("description", "")
    import re
    exits = re.findall(r"(?:共开放|设有|设计)(\d+)个出入口|(?:出入口|编号分别为)[：: ]?([A-Z][0-9A-Z、,，-]*)", desc)
    exit_text = next((a or b for a,b in exits if a or b), "官网站点介绍未列出")
    return {**station, "exits": [exit_text] if isinstance(exit_text, str) else exit_text, "accessibility": "描述包含无障碍设施" if "无障碍" in desc else "请以官网最新站点信息为准", "services": [], "data_notice": station.get("data_notice", "official public snapshot")}
def station_query(station_name: str)->dict[str,Any]:
    if not isinstance(station_name,str) or not station_name.strip(): return {"error":"station_name 不能为空","code":"INVALID_ARGUMENT"}
    records = []
    official = Path("data/official_stations.json")
    if official.exists(): records += json.loads(official.read_text(encoding="utf-8"))
    records += json.loads(Path("data/stations.json").read_text(encoding="utf-8"))
    key = station_name.strip()
    for station in records:
        if station["station_name"]==key or station.get("alias")==key or station["station_name"].rstrip("站")==key.rstrip("站"):
            return _normalize(station)
    return {"error":f"未找到站点：{station_name.strip()}","code":"STATION_NOT_FOUND","station_name":station_name.strip()}
