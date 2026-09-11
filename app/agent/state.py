from typing import Any, TypedDict
class AgentState(TypedDict,total=False):
    question:str; tool_calls:list[dict[str,Any]]; tool_results:list[dict[str,Any]]; events:list[dict[str,Any]]; answer:str; iterations:int; error:str|None
