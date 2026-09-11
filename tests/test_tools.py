from app.tools.station_query import station_query
from app.tools.route_query import route_query
from app.tools.knowledge_search import knowledge_search
def test_station_query():
    assert station_query("杭州东站")["lines"]
    assert station_query("不存在站")["code"] == "STATION_NOT_FOUND"
def test_route_query():
    r=route_query("杭州东站","武林广场站"); assert r["transfers"] == 0 and r["data_notice"] == "static demo data"
def test_knowledge_search():
    assert "results" in knowledge_search("老人乘坐地铁注意事项")
def test_route_resolves_poi_and_multiple_transfers():
    result = route_query("文海南路", "大悦城")
    assert result["destination"] == "北大桥"
    assert result["requested_destination"] == "大悦城"
    assert result["transfers"] == 2
    assert result["lines"] == ["1号线", "3号线（星桥-吴山前村）", "10号线"]

def test_route_resolves_likely_station_typo():
    result = route_query("文海南路", "聚财路")
    assert result["destination"] == "聚才路"
    assert "最接近" in result["access_note"]
