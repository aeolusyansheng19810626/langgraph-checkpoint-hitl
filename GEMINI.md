# LangGraph Checkpoint HITL (人工审批检查点)

## 项目约定
- **语言偏好**：所有交互和文档说明均使用简体中文。
- **编辑规范**：严禁对现有文件进行全量重写。必须使用外科手术式的替换（targeted replacement）来修改代码或文档。

## 项目概览
本项目专注于实现具有 **Checkpoints (检查点)** 和 **Human-in-the-Loop (HITL, 人工审批)** 能力的 **LangGraph** 应用。LangGraph 是一个用于构建有状态、多角色 LLM 应用的库，构建在 LangChain 之上。

### 核心技术栈 (预定)
- **Python**: 主要编程语言。
- **LangGraph**: 编排框架。
- **LangChain**: LLM 集成与工具。
- **SQLite/Postgres**: 可能用于存储检查点。

## 构建与运行
由于目前这是一个空项目，以下是 LangGraph 项目的标准设置步骤：

### 环境配置
1. 创建虚拟环境：
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows 系统: venv\Scripts\activate
   ```
2. 安装依赖（待 `requirements.txt` 创建后）：
   ```bash
   pip install langgraph langchain_openai
   ```

### 运行项目
- [ ] TODO: 定义入口点（例如 `main.py` 或 `app.py`）。

## 开发规范
- **状态管理**：使用 LangGraph 的 `StateGraph` 定义流程。
- **持久化**：利用 `Checkpointer`（如 `SqliteSaver`）实现“中断”和“恢复”等 HITL 功能。
- **类型检查**：使用 Python 类型提示以增强开发体验和验证。
- **测试**：使用 `pytest` 进行单元测试和集成测试。
