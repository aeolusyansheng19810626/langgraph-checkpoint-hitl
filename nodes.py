import os
from typing import TypedDict, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import TIER_LOW
from database import execute_query

# 定义状态字典
class AgentState(TypedDict):
    user_input: str
    generated_sql: str
    sql_risk_level: str      # low / medium / high
    human_decision: str      # approve / reject / modify
    modified_sql: str
    execution_result: str
    thread_id: str

# 初始化大语言模型 (假设使用兼容 OpenAI 接口的服务，如 Groq/vLLM)
# 在实际运行前，请确保在 .env 中设置了正确的环境变量 (如 OPENAI_API_KEY 和 OPENAI_API_BASE)
# 默认使用 TIER_LOW 作为快速节点
def get_llm():
    return ChatOpenAI(
        model=TIER_LOW,
        temperature=0,
        api_key=os.environ.get("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"
    )

def parse_node(state: AgentState) -> dict:
    """理解用户意图，初步判断需要什么操作"""
    print("--- 节点: 解析意图 ---")
    user_input = state.get("user_input", "")
    return {"user_input": user_input}

def sql_generate_node(state: AgentState) -> dict:
    """生成 SQL 并进行风险评级"""
    print("--- 节点: 生成 SQL 及风险评级 ---")
    user_input = state.get("user_input", "")
    # 如果是因为修改而重新进入此节点，可能需要特殊的 prompt，但这里为了简单，我们直接重新生成
    # 如果存在 modified_sql，说明是用户修改后重新请求生成的逻辑，这里直接采纳（或者可以让 LLM 检查修改后的代码）
    # 但根据流程图，modify 应该是带着修改后的意图或 SQL 重走。
    # 严格按照需求：modify -> sql_generate_node (带修改后的SQL重走)
    # 我们将用户的修改意图或修改后的 SQL 作为输入重新生成，或者直接接受。
    
    if state.get("human_decision") == "modify" and state.get("modified_sql"):
        # 如果是 modify 循环回来的，我们直接使用用户修改后的 SQL，并重新评估风险
        sql_to_evaluate = state["modified_sql"]
        # 清除决策状态以防死循环
        # 注意：LangGraph 状态是合并更新的，我们要重置 human_decision
    else:
        llm = get_llm()
        schema_info = """
        数据库包含以下表：
        1. employees (id, name, department, salary)
        2. products (id, name, category, price)
        3. orders (id, customer_name, amount, order_date)
        """
        
        prompt = PromptTemplate.from_template(
            "基于以下数据库表结构：\n{schema}\n\n请将用户的自然语言转换为 SQLite SQL 语句。\n"
            "用户输入：{user_input}\n"
            "只输出 SQL 语句，不要有任何其他解释或 Markdown 标记 (不要用 ```sql)。"
        )
        chain = prompt | llm
        response = chain.invoke({"schema": schema_info, "user_input": user_input})
        sql_to_evaluate = response.content.strip().replace("```sql", "").replace("```", "").strip()
    
    # 风险评估逻辑
    sql_upper = sql_to_evaluate.upper()
    risk_level = "low"
    
    if any(keyword in sql_upper for keyword in ["DELETE", "DROP", "TRUNCATE"]):
        risk_level = "high"
    elif "UPDATE" in sql_upper:
        if "WHERE" not in sql_upper:
            risk_level = "high"
        else:
            risk_level = "medium"
    elif "INSERT" in sql_upper:
        risk_level = "medium"
        
    return {
        "generated_sql": sql_to_evaluate, 
        "sql_risk_level": risk_level,
        "human_decision": "", # 重置决策
        "modified_sql": ""    # 重置修改内容
    }

def human_review_node(state: AgentState) -> dict:
    """人工审核节点 (代理节点，实际拦截由 interrupt_before 处理)"""
    print("--- 节点: 人工审核完毕 ---")
    # 这个节点在 interrupt 恢复后执行。
    # 它的主要作用是作为一个占位符，接收通过 graph.update_state 注入的 human_decision
    return {}

def sql_execute_node(state: AgentState) -> dict:
    """执行 SQL 语句"""
    print("--- 节点: 执行 SQL ---")
    # 如果用户有修改，执行修改后的 SQL；否则执行原始生成的 SQL
    sql_to_run = state.get("modified_sql") or state.get("generated_sql")
    
    result = execute_query(sql_to_run)
    return {"execution_result": result}

def report_node(state: AgentState) -> dict:
    """格式化输出执行结果"""
    print("--- 节点: 生成报告 ---")
    llm = get_llm()
    result_data = state.get("execution_result", "")
    user_input = state.get("user_input", "")
    executed_sql = state.get("generated_sql", "")
    
    prompt = PromptTemplate.from_template(
        "用户最初的请求是：{user_input}\n"
        "最终执行的SQL语句：{executed_sql}\n"
        "数据库执行结果如下：\n{result_data}\n\n"
        "请用自然语言、友好地向用户解释上述执行结果。如果最终执行的SQL与用户最初的请求在条件上不一致（例如被人工修改了），请以最终执行的SQL为准来解释。如果结果是表格数据，请总结一下。"
    )
    
    chain = prompt | llm
    response = chain.invoke({
        "user_input": user_input, 
        "executed_sql": executed_sql, 
        "result_data": result_data
    })
    
    return {"execution_result": response.content}
