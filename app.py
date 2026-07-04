"""
SupplyChain-Agent Streamlit Web 界面
运行方式：streamlit run app.py
"""

import os
import streamlit as st

# Streamlit Cloud 密钥注入到环境变量（本地开发用 .env 文件）
if "DEEPSEEK_API_KEY" in st.secrets:
    os.environ["DEEPSEEK_API_KEY"] = st.secrets["DEEPSEEK_API_KEY"]

from agent import run_agent_with_stream

st.set_page_config(
    page_title="供应链智能助手",
    page_icon="🚚",
    layout="centered",
)

# ============================================================
# 全局 CSS
# ============================================================

st.markdown(
    """
<style>
    /* --- 全局字体 & 底色 --- */
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
    }

    /* --- 聊天气泡圆角 --- */
    .stChatMessage {
        border-radius: 16px !important;
        padding: 0.75rem 1rem !important;
    }

    /* --- 侧边栏 --- */
    [data-testid="stSidebar"] {
        background: #e8edf4;
    }
    [data-testid="stSidebar"] * {
        color: #1a1a2e !important;
    }
    [data-testid="stSidebar"] .stCaption {
        color: #555 !important;
    }

    /* --- 按钮圆角 & 过渡 --- */
    .stButton > button {
        border-radius: 10px !important;
        transition: all 0.2s ease;
        font-weight: 500;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }

    /* --- 工具结果面板 --- */
    .tool-result-box {
        background: #f5f7fa;
        border-left: 3px solid #4a90d9;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 8px 0;
        font-size: 0.88em;
        white-space: pre-wrap;
        font-family: "SF Mono", "Consolas", monospace;
    }

    /* --- 状态文字 --- */
    .tool-status {
        color: #888;
        font-size: 0.85em;
        font-style: italic;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# 侧边栏
# ============================================================

with st.sidebar:
    st.markdown("### 🚚 供应链助手")
    st.caption("AI Agent · 实时查询 · 智能预警")
    st.divider()

    st.markdown("**⚡ 快速体验**")
    st.caption("点击按钮自动填入问题 👇")

    if st.button("📦 查一笔订单", use_container_width=True):
        st.session_state["test_input"] = "帮我查一下订单ORD001的状态"
    if st.button("🚛 追踪一个运单", use_container_width=True):
        st.session_state["test_input"] = "运单SH20260628到哪了？"
    if st.button("📊 检查库存预警", use_container_width=True):
        st.session_state["test_input"] = "SKU-B002库存够吗，需不需要补货？"
    if st.button("🔄 同时查订单+物流", use_container_width=True):
        st.session_state["test_input"] = "帮我查ORD002订单和SH20260701的物流"

    st.divider()

    with st.expander("📋 可查询的测试数据"):
        st.markdown(
            """
            **订单号**
            `ORD001` `ORD002` `ORD003` `ORD004`

            **运单号**
            `SH20260628` `SH20260701` `SH20260703`

            **SKU 编码**
            `SKU-B001` IC芯片
            `SKU-B002` 轴承
            `SKU-B003` OLED模组
            `SKU-B004` 纸箱
            """
        )

    st.divider()
    st.caption("基于 DeepSeek 大模型驱动")
    st.caption("数据均为模拟演示数据")

# ============================================================
# 主界面
# ============================================================

st.title("🚚 供应链智能助手")
st.caption("订单查询 · 运输追踪 · 库存预警  —  基于 Function Calling 的 AI Agent")

st.divider()

# ============================================================
# 初始化会话状态
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "嗨！👋 我是你的供应链助手～\n\n"
                "有啥想了解的，直接问我就行：\n"
                "• 查订单状态，比如 *「ORD001 发货了没？」*\n"
                "• 追踪物流，比如 *「SH20260628 到哪了？」*\n"
                "• 检查库存预警，比如 *「SKU-B002 要补货吗？」*\n\n"
                "你也可以试试左侧的快捷按钮 ⚡"
            ),
        }
    ]

# ============================================================
# 渲染聊天历史
# ============================================================

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ============================================================
# 处理用户输入
# ============================================================

# 检查快速测试按钮
test_value = st.session_state.get("test_input", "")
if test_value:
    prompt = test_value
    st.session_state["test_input"] = ""  # 清除，避免重复触发
else:
    prompt = st.chat_input("随便问，比如「ORD001 现在什么状态？」")

if prompt:
    # ---- 显示用户消息 ----
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # ---- 构建对话历史（排除欢迎语 + 当前用户消息） ----
    # st.session_state.messages 结构：[welcome, user1, asst1, user2, asst2, ...]
    # 刚追加了 user 消息在末尾，所以 [1:-1] 是之前的 user+assistant 轮次
    history = []
    for m in st.session_state.messages[1:-1]:
        history.append({"role": m["role"], "content": m["content"]})

    # ---- 调用 Agent ----
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            for event_type, content in run_agent_with_stream(
                prompt, conversation_history=history
            ):
                if event_type == "tool_start":
                    # 自然语言状态提示
                    st.markdown(
                        f'<p class="tool-status">⏳ {content}...</p>',
                        unsafe_allow_html=True,
                    )

                elif event_type == "tool_result":
                    # 可折叠的查询结果面板
                    with st.expander("📋 查询到的数据", expanded=False):
                        st.markdown(
                            f'<div class="tool-result-box">{content}</div>',
                            unsafe_allow_html=True,
                        )

                elif event_type == "text":
                    full_response += content
                    response_placeholder.markdown(full_response + "▌")

            if not full_response:
                full_response = "抱歉，处理过程中出现了问题，请重试。"

        except Exception as e:
            full_response = f"⚠️ 请求出错了：{e}\n\n请检查 API Key 是否有效，或稍后重试。"

        response_placeholder.markdown(full_response)

    # ---- 保存到历史 ----
    st.session_state.messages.append(
        {"role": "assistant", "content": full_response}
    )

# ============================================================
# 底部操作栏
# ============================================================

st.divider()

col_left, col_mid, col_right = st.columns([1, 2, 1])
with col_left:
    if st.button("🗑️ 清空对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
with col_right:
    st.caption("Built with ❤️ · DeepSeek")
