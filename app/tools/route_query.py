import json
from pathlib import Path
from typing import Any
NAME="route_query"
DESCRIPTION="查询静态 DEMO 路线或杭州地铁官网公开线网快照。origin、destination 必须是已登记站点；preference 可选 fewest_transfers 或 shortest。结果不代表实时运营，临时调整请以官网为准。"
def route_query(origin: str,destination: str,preference: str="fewest_transfers")->dict[str,Any]:
    if not isinstance(origin,str) or not isinstance(destination,str) or not origin.strip() or not destination.strip(): return {"error":"起点和终点不能为空","code":"INVALID_ARGUMENT"}
    if preference not in ("fewest_transfers","shortest"): return {"error":"preference 无效","code":"INVALID_ARGUMENT"}
    requested_origin, requested_destination = origin.strip(), destination.strip()
    resolved_origin, resolved_destination = requested_origin, requested_destination
    access_note = None
    # Resolve a POI generically from the official station descriptions. This
    # avoids maintaining one hard-coded alias file for every shopping mall,
    # school, hospital, or scenic spot near a station.
    official_stations = Path("data/official_stations.json")
    if official_stations.exists():
        records = json.loads(official_stations.read_text(encoding="utf-8"))
        def resolve_place(value: str):
            key = value.rstrip("站")
            exact = next((x for x in records if str(x.get("station_name") or "").rstrip("站") == key or str(x.get("alias") or "").rstrip("站") == key), None)
            if exact:
                return exact.get("station_name", value), None
            mentions = [x for x in records if value and value in x.get("description", "")]
            if len(mentions) == 1:
                station = mentions[0].get("station_name", value)
                return station, f"杭州地铁官网站点描述将“{value}”与{station}关联；具体步行接驳距离以现场指引为准。"
            # Handle a likely one-character typo such as 聚财路 -> 聚才路,
            # without maintaining a hand-written alias table.
            candidates = []
            for record in records:
                station = str(record.get("station_name") or "").rstrip("站")
                if not station or abs(len(station) - len(key)) > 1:
                    continue
                distance = _edit_distance(key, station)
                if distance <= 1:
                    candidates.append((-distance, station))
            if candidates:
                _, station = max(candidates)
                return station, f"官方站点名称中未找到“{value}”，已按最接近的“{station}”匹配，请确认站名。"
            return value, None
        resolved_origin, origin_note = resolve_place(resolved_origin)
        resolved_destination, destination_note = resolve_place(resolved_destination)
        access_note = destination_note or origin_note
    for route in json.loads(Path("data/routes.json").read_text(encoding="utf-8")):
        same = lambda a, b: str(a).rstrip("站") == str(b).rstrip("站")
        if same(route["origin"], resolved_origin) and same(route["destination"], resolved_destination): return _decorate_route({**route,"data_notice":"static demo data"}, requested_origin, requested_destination, access_note)
        if same(route["origin"], resolved_destination) and same(route["destination"], resolved_origin): return _decorate_route({**route,"origin":requested_origin,"destination":requested_destination,"stops":list(reversed(route["stops"])),"data_notice":"static demo data"}, requested_origin, requested_destination, access_note)
    lines_path = Path("data/official_lines.json")
    if lines_path.exists():
        lines = json.loads(lines_path.read_text(encoding="utf-8")); norm=lambda x:x.strip().replace("站","")
        o,d=norm(resolved_origin),norm(resolved_destination); candidates={line:list(seq) for line,seq in lines.items()}
        ol=[line for line,seq in candidates.items() if any(norm(x)==o for x in seq)]; dl=[line for line,seq in candidates.items() if any(norm(x)==d for x in seq)]
        if not ol or not dl:
            return {"error":f"暂未收录从 {requested_origin} 到 {requested_destination} 的路线","code":"ROUTE_NOT_FOUND","data_notice":"official snapshot only; not real-time"}
        for line in ol:
            if line in dl:
                seq=candidates[line]; oi=next(i for i,x in enumerate(seq) if norm(x)==o); di=next(i for i,x in enumerate(seq) if norm(x)==d); stops=seq[min(oi,di):max(oi,di)+1]
                if oi>di: stops=list(reversed(stops))
                return _decorate_route({"origin":resolved_origin,"destination":resolved_destination,"stops":stops,"transfers":0,"lines":[line],"data_notice":"official public snapshot; verify current service"}, requested_origin, requested_destination, access_note)

        # Breadth-first search over the line-interchange graph supports two or more transfers.
        def shared_station(line_a: str, line_b: str):
            return next((x for x in candidates[line_a] if any(norm(x)==norm(y) for y in candidates[line_b])), None)
        previous: dict[str, tuple[str, str] | None] = {line: None for line in ol}
        queue = list(ol)
        target = next((line for line in queue if line in dl), None)
        while queue and target is None:
            current = queue.pop(0)
            for nxt in candidates:
                if nxt in previous:
                    continue
                interchange = shared_station(current, nxt)
                if interchange:
                    previous[nxt] = (current, interchange)
                    queue.append(nxt)
                    if nxt in dl:
                        target = nxt
                        break
        if target is not None:
            line_path = []
            cur = target
            while cur is not None:
                line_path.append(cur)
                prev = previous[cur]
                cur = prev[0] if prev else None
            line_path.reverse()
            transfer_stations = []
            for idx in range(len(line_path)-1):
                transfer_stations.append(previous[line_path[idx+1]][1])
            def segment(seq,start,end):
                a=next(i for i,x in enumerate(seq) if norm(x)==norm(start)); b=next(i for i,x in enumerate(seq) if norm(x)==norm(end)); z=seq[min(a,b):max(a,b)+1]; return z if a<=b else list(reversed(z))
            stops=[]; current_station=resolved_origin
            for idx,line in enumerate(line_path):
                end_station = transfer_stations[idx] if idx < len(transfer_stations) else resolved_destination
                part=segment(candidates[line],current_station,end_station)
                stops.extend(part if not stops else part[1:])
                current_station=end_station
            return _decorate_route({"origin":resolved_origin,"destination":resolved_destination,"stops":stops,"transfers":len(line_path)-1,"lines":line_path,"interchange":transfer_stations,"data_notice":"official public snapshot; verify current service"}, requested_origin, requested_destination, access_note)
    return {"error":f"暂未收录从 {requested_origin} 到 {requested_destination} 的路线","code":"ROUTE_NOT_FOUND","data_notice":"static/demo or official snapshot only; not real-time"}

def _edit_distance(left: str, right: str) -> int:
    previous = list(range(len(right) + 1))
    for i, char_left in enumerate(left, 1):
        current = [i]
        for j, char_right in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (char_left != char_right)))
        previous = current
    return previous[-1]

def _decorate_route(result: dict[str, Any], requested_origin: str, requested_destination: str, access_note: str | None) -> dict[str, Any]:
    result["requested_origin"] = requested_origin
    result["requested_destination"] = requested_destination
    if requested_origin != result.get("origin") or requested_destination != result.get("destination"):
        result["access_note"] = access_note or "目的地已按官方站点关联信息映射，请以现场指引为准。"
    return result
