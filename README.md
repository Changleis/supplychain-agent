# 🚚 SupplyChain-Agent

基于 DeepSeek Function Calling 的供应链智能查询 AI Agent。

## 功能

- 📋 **订单查询** — 查询订单状态、仓库、发货时间
- 🚛 **运输追踪** — 查询运单位置、运输节点
- 📊 **库存预警** — 三级健康度检查 + 补货建议

## 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key
cp .env.example .env
# 编辑 .env 填入你的 DeepSeek API Key

# 3. 启动
streamlit run app.py
```

## 部署到 Streamlit Cloud

1. Fork 本仓库
2. 在 [Streamlit Cloud](https://streamlit.io/cloud) 连接 GitHub
3. 部署时在 Secrets 中添加：`DEEPSEEK_API_KEY = "sk-xxx"`

## 技术栈

- **大模型：** DeepSeek Chat API
- **框架：** Streamlit + OpenAI SDK
- **架构：** 自实现 Agent 循环（非 LangChain）
- **评测：** 10 组 × 三维度 Eval 用例
