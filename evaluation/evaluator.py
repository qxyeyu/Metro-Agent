from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path
from app.agent.service import AgentService

DATASET = Path(__file__).with_name("dataset.json")
def evaluate_item(item, service=None):
    result=(service or AgentService()).chat(item["question"])
    actual=[x["tool"] for x in result["tool_calls"]]
    expected=item["expected_tools"]
    selection=set(actual)==set(expected)
    args_ok=all(call.get("arguments") for call in result["tool_calls"])
    success=bool(result["answer"]) and (not expected or bool(actual))
    return {"id":item["id"],"selection":selection,"args":args_ok,"success":success,"actual_tools":actual,"expected_tools":expected,"answer":result["answer"],"error_type":("tool_selection" if not selection else None)}
def run_evaluation():
    dataset=json.loads(DATASET.read_text(encoding="utf-8")); service=AgentService(); rows=[evaluate_item(x,service) for x in dataset]
    metrics={"count":len(rows),"tool_selection_accuracy":sum(x["selection"] for x in rows)/len(rows),"tool_argument_accuracy":sum(x["args"] for x in rows)/len(rows),"task_success_rate":sum(x["success"] for x in rows)/len(rows),"retrieval_hit_rate":sum(bool(x["actual_tools"] and "knowledge_search" in x["actual_tools"]) for x in rows if "knowledge_search" in x["expected_tools"])/max(1,sum("knowledge_search" in x["expected_tools"] for x in dataset))}
    print(json.dumps({"overall":metrics,"by_type":dict(Counter(x["expected_answer_type"] for x in dataset)),"failures":[x for x in rows if not x["selection"]],"error_types":Counter(x["error_type"] for x in rows if x["error_type"])},ensure_ascii=False,indent=2))
    return metrics
if __name__ == "__main__": run_evaluation()
