import streamlit as st
import uuid
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from graph import graph
from database import reset_db
from langchain_core.runnables import RunnableConfig

# --- 页面配置 ---
st.set_page_config(page_title="LangGraph HITL Demo", layout="wide")

# --- 初始化 Session State ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "threads" not in st.session_state:
    st.session_state.threads = [st.session_state.thread_id]
if "messages" not in st.session_state:
    st.session_state.messages = {} # key: thread_id, value: list of msg dicts

current_thread = st.session_state.thread_id
if current_thread not in st.session_state.messages:
    st.session_state.messages[current_thread] = []

config: RunnableConfig = {"configurable": {"thread_id": current_thread}}

# --- 多语言支持 ---
LANGUAGES = {
    "中文": {
        "title": "LangGraph 人工审批 (HITL) 演示",
        "sidebar_title": "⚙️ 设置与状态",
        "new_chat": "➕ 新建对话",
        "reset_data": "🔄 重置演示数据",
        "reset_success": "演示数据已重置！",
        "current_thread": "当前会话 ID",
        "history_threads": "历史会话",
        "graph_state": "图状态",
        "no_interrupt": "暂无待审批任务",
        "approval_panel": "审批面板",
        "risk_level": "风险等级: ",
        "approve": "✅ 批准执行",
        "modify": "✏️ 修改 SQL",
        "reject": "❌ 拒绝执行",
        "submit_modification": "提交修改并重新生成",
        "examples": "示例查询:",
        "chat_input": "请输入您的请求...",
        "waiting": "等待审批中...",
        "ex_1": "查询所有员工的姓名和工资",
        "ex_2": "找出订单金额超过1000的客户",
        "ex_3": "删除3个月前的过期订单",
        "ex_4": "统计各部门的平均工资"
    },
    "English": {
        "title": "LangGraph HITL Demo",
        "sidebar_title": "⚙️ Settings & State",
        "new_chat": "➕ New Chat",
        "reset_data": "🔄 Reset Demo Data",
        "reset_success": "Demo data reset successfully!",
        "current_thread": "Current Thread ID",
        "history_threads": "History Threads",
        "graph_state": "Graph State",
        "no_interrupt": "No pending approvals",
        "approval_panel": "Approval Panel",
        "risk_level": "Risk Level: ",
        "approve": "✅ Approve",
        "modify": "✏️ Modify SQL",
        "reject": "❌ Reject",
        "submit_modification": "Submit & Regenerate",
        "examples": "Example Queries:",
        "chat_input": "Enter your request...",
        "waiting": "Waiting for approval...",
        "ex_1": "Find name and salary of all employees",
        "ex_2": "Find customers with order amount > 1000",
        "ex_3": "Delete expired orders from 3 months ago",
        "ex_4": "Calculate average salary by department"
    },
    "日本語": {
        "title": "LangGraph HITL デモ",
        "sidebar_title": "⚙️ 設定と状態",
        "new_chat": "➕ 新規チャット",
        "reset_data": "🔄 デモデータをリセット",
        "reset_success": "デモデータがリセットされました！",
        "current_thread": "現在のスレッド ID",
        "history_threads": "履歴スレッド",
        "graph_state": "グラフの状態",
        "no_interrupt": "承認待ちのタスクはありません",
        "approval_panel": "承認パネル",
        "risk_level": "リスクレベル: ",
        "approve": "✅ 承認して実行",
        "modify": "✏️ SQL を修正",
        "reject": "❌ 拒否",
        "submit_modification": "修正を送信して再生成",
        "examples": "サンプルクエリ:",
        "chat_input": "リクエストを入力...",
        "waiting": "承認待ち...",
        "ex_1": "全従業員の名前と給与を検索",
        "ex_2": "注文金額が1000を超える顧客を検索",
        "ex_3": "3ヶ月前の期限切れ注文を削除",
        "ex_4": "部門別の平均給与を計算"
    }
}

# --- 侧边栏 ---
with st.sidebar:
    lang_choice = st.selectbox("Language / 语言 / 言語", ["中文", "English", "日本語"])
    ui = LANGUAGES[lang_choice]
    
    st.header(ui["sidebar_title"])
    
    if st.button(ui["new_chat"], use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.thread_id = new_id
        st.session_state.threads.append(new_id)
        st.rerun()
        
    if st.button(ui.get("reset_data", "🔄 重置演示数据"), use_container_width=True):
        reset_db()
        st.toast(ui.get("reset_success", "演示数据已重置！"), icon="✅")
        
    st.session_state.thread_id = st.selectbox(
        ui["history_threads"], 
        st.session_state.threads, 
        index=st.session_state.threads.index(st.session_state.thread_id)
    )
    
    # 重新绑定当前会话变量
    current_thread = st.session_state.thread_id
    if current_thread not in st.session_state.messages:
        st.session_state.messages[current_thread] = []
    config = {"configurable": {"thread_id": current_thread}}
    
    st.write(f"**{ui['current_thread']}:**\n`{current_thread}`")
    
    st.divider()
    st.subheader(ui["graph_state"])
    current_state = graph.get_state(config)
    st.json({
        "next_node": current_state.next if current_state.next else "END",
        "values": current_state.values
    })

# --- 主界面 ---
st.title(ui["title"])

col1, col2 = st.columns([6, 4])

# 获取当前图状态，判断是否被中断
current_state = graph.get_state(config)
is_interrupted = len(current_state.next) > 0 and current_state.next[0] == "human_review_node"
state_values = current_state.values

def append_message(role, content):
    st.session_state.messages[current_thread].append({"role": role, "content": content})

# 处理图执行逻辑
def run_graph(user_input=None):
    if user_input:
        append_message("user", user_input)
        # 初始调用
        for event in graph.stream({"user_input": user_input}, config):
            pass # 可以在这里捕获中间步骤，但我们依赖 state
    else:
        # 从中断处恢复执行
        for event in graph.stream(None, config):
            pass
    
    # 执行完后检查状态，如果跑完了 (没有 next)，并且有执行结果，就展示结果
    new_state = graph.get_state(config)
    if not new_state.next and new_state.values.get("execution_result"):
        # 避免重复添加 (简单判定一下)
        last_msg = st.session_state.messages[current_thread][-1] if st.session_state.messages[current_thread] else None
        if not last_msg or last_msg["role"] != "assistant" or last_msg["content"] != new_state.values["execution_result"]:
            append_message("assistant", new_state.values["execution_result"])

# --- 左列：聊天区域 ---
with col1:
    st.write(ui["examples"])
    c1, c2, c3, c4 = st.columns(4)
    if c1.button("🔍 SELECT", help=ui["ex_1"]):
        run_graph(ui["ex_1"])
        st.rerun()
    if c2.button("📊 FILTER", help=ui["ex_2"]):
        run_graph(ui["ex_2"])
        st.rerun()
    if c3.button("🗑️ DELETE", help=ui["ex_3"]):
        run_graph(ui["ex_3"])
        st.rerun()
    if c4.button("📈 AGGREGATE", help=ui["ex_4"]):
        run_graph(ui["ex_4"])
        st.rerun()
        
    st.divider()
    
    # 展示聊天历史
    for msg in st.session_state.messages[current_thread]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # 只有不在中断状态时才允许输入新问题
    if not is_interrupted:
        if prompt := st.chat_input(ui.get("chat_input", "Enter your request...")):
            run_graph(prompt)
            st.rerun()
    else:
        st.chat_input(ui.get("waiting", "Waiting for approval..."), disabled=True)

# --- 右列：审批面板 ---
with col2:
    st.subheader(ui["approval_panel"])
    
    if not is_interrupted:
        st.info(ui["no_interrupt"])
    else:
        generated_sql = state_values.get("generated_sql", "")
        risk_level = state_values.get("sql_risk_level", "low")
        
        # 风险等级徽章样式
        risk_colors = {"low": "green", "medium": "orange", "high": "red"}
        color = risk_colors.get(risk_level, "grey")
        st.markdown(f"**{ui['risk_level'].strip()}** :{color}[**{risk_level.upper()}**]")
        
        st.code(generated_sql, language="sql")
        
        # 审批操作
        ac1, ac2, ac3 = st.columns(3)
        
        if ac1.button(ui["approve"], type="primary"):
            graph.update_state(config, {"human_decision": "approve"}, as_node="human_review_node")
            run_graph()
            st.rerun()
            
        if ac3.button(ui["reject"]):
            graph.update_state(config, {"human_decision": "reject"}, as_node="human_review_node")
            append_message("assistant", "❌ 操作已被人工拒绝。")
            run_graph()
            st.rerun()
            
        modify_clicked = ac2.button(ui["modify"])
        
        # 处理修改逻辑
        if modify_clicked or st.session_state.get("show_modify_box", False):
            st.session_state.show_modify_box = True
            with st.form("modify_form"):
                new_sql = st.text_area("SQL", value=generated_sql, height=150)
                submitted = st.form_submit_button(ui["submit_modification"])
                if submitted:
                    # 更新状态并恢复
                    graph.update_state(
                        config, 
                        {
                            "human_decision": "modify",
                            "generated_sql": new_sql,
                            "modified_sql": new_sql
                        }, 
                        as_node="human_review_node"
                    )
                    st.session_state.show_modify_box = False
                    run_graph()
                    st.rerun()
