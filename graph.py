from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from nodes import (
    AgentState, 
    parse_node, 
    sql_generate_node, 
    human_review_node, 
    sql_execute_node, 
    report_node
)

def route_after_review(state: AgentState) -> str:
    """基于人工决策进行条件路由"""
    decision = state.get("human_decision", "")
    
    if decision == "approve":
        return "execute"
    elif decision == "modify":
        return "generate"
    elif decision == "reject":
        return "end"
    
    # 默认回退（如果不合法）
    return "end"

# 初始化 Checkpointer
checkpointer = MemorySaver()

# 构建 StateGraph
builder = StateGraph(AgentState)

# 添加节点
builder.add_node("parse_node", parse_node)
builder.add_node("sql_generate_node", sql_generate_node)
builder.add_node("human_review_node", human_review_node)
builder.add_node("sql_execute_node", sql_execute_node)
builder.add_node("report_node", report_node)

# 定义流程边 (Edges)
builder.set_entry_point("parse_node")
builder.add_edge("parse_node", "sql_generate_node")
builder.add_edge("sql_generate_node", "human_review_node")

# 定义条件路由 (Conditional Edges)
builder.add_conditional_edges(
    "human_review_node",
    route_after_review,
    {
        "execute": "sql_execute_node",
        "generate": "sql_generate_node",
        "end": END
    }
)

builder.add_edge("sql_execute_node", "report_node")
builder.add_edge("report_node", END)

# 编译图，并配置中断点
graph = builder.compile(
    checkpointer=checkpointer,
    interrupt_before=["human_review_node"]
)
