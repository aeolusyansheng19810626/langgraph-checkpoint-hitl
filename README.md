---
title: Langgraph Checkpoint Hitl
emoji: 🤖
colorFrom: indigo
colorTo: purple
sdk: streamlit
sdk_version: "1.56.0"
python_version: "3.11"
app_file: app.py
pinned: false
---

# LangGraph 人工审批 (HITL) 演示项目

本项目是一个基于 LangGraph 的人工审批 (Human-in-the-Loop) 演示应用。通过提供一个直观的 Streamlit 交互界面，展示了如何使用大语言模型将自然语言转化为 SQL，并在执行可能具有风险的 SQL（如 DELETE、UPDATE）前，强制介入人类审批流程。

## 核心特性
- **图状态中断 (`interrupt_before`)**: 核心图逻辑在到达 `human_review_node` 前自动挂起，等待人工审核。
- **状态恢复与更新 (`update_state` / `invoke`)**: 允许用户在界面上批准、拒绝或**修改**生成的 SQL，并将决策和修改后的状态注回图中，恢复执行。
- **多会话管理 (`thread_id`)**: 借助于 `MemorySaver`，支持多个独立的对话线程，并在界面侧边栏中随时切换以恢复历史上下文。
- **多语言支持**: 侧边栏提供语言切换功能（中文/日语/英语）。
- **一键重置数据**: 侧边栏提供一键重置 SQLite 演示数据的按钮，方便在执行 DELETE/UPDATE 测试后快速恢复初始状态。

## 项目配置
- **模型配置**: 在 `config.py` 中定义了 5 层降级机制，目前默认使用 `TIER_LOW` 指定的模型（可通过环境变量覆盖底层 API 设置）。
- **Streamlit 配置**: 项目内置了 `.streamlit/config.toml`，将 `toolbarMode` 设置为 `"viewer"`，以避免本地运行时按下 `Ctrl+C` 触发清除缓存的快捷键冲突。

## 环境准备与运行

1. **配置环境变量**
   复制环境变量模板并填入您的 API 密钥：
   ```bash
   cp .env.example .env
   ```

2. **安装依赖**
   建议使用虚拟环境：
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **初始化数据库**
   运行以下命令生成预置了演示数据的 SQLite 数据库 `demo.db`：
   ```bash
   python database.py
   ```

4. **启动应用**
   使用 Streamlit 启动 Web 界面：
   ```bash
   streamlit run app.py
   ```

## 预置数据表
为了方便测试，数据库中预置了以下三张表：
- `employees` (员工表)
- `products` (产品表)
- `orders` (订单表)

您可以尝试以下示例查询：
- "查询所有员工的姓名和工资"
- "删除3个月前的过期订单" (触发高风险拦截)
