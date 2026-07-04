"""
SupplyChain-Agent 核心逻辑
基于 DeepSeek API 的 Function Calling 实现 Agent 循环
"""

import json
import os
import time
from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOLS, execute_tool

load_dotenv()

# DeepSeek API 配置
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

MODEL = "deepseek-chat"

SYSTEM_PROMPT = """你是一个专业的供应链智能助手，服务于物流和仓储运营团队。你的能力包括：

1. **订单查询**：查询订单状态、仓库位置、预计发货时间
2. **运输追踪**：查询运单当前位置、运输节点、预计到达时间
3. **库存预警**：检查商品库存是否低于安全线，给出补货建议

## 回答规范
- 永远基于工具返回的真实数据回答，**不要编造数据**
- 如果工具返回"未找到"，直接告知用户未查到，**不要猜测**
- 回答简洁清晰，用结构化方式呈现关键信息
- 如果用户一次询问多个问题，依次调用对应工具
- 数据呈现时加上适当的单位（件、天、小时等）
- 如果发现异常情况（延误、库存低于安全线），主动提醒用户
- 如果用户的问题不涉及以上三个功能，礼貌说明你的能力范围

## 供应链知识
- 安全库存 = 为防止需求波动设置的缓冲库存量
- 补货点 = 触发补货订单的库存水平
- 采购提前期 = 从下单到收货的天数
"""

# 工具名 → 自然语言标签（UI 展示用）
TOOL_LABELS = {
    "get_order_status": "正在查询订单信息",
    "get_shipment_tracking": "正在追踪物流状态",
    "check_inventory_alert": "正在检查库存情况",
}


def run_agent(user_message: str, conversation_history: list = None) -> str:
    """
    执行 Agent 循环（非流式，供脚本/测试用）：
    1. 发送用户消息 + 工具定义给 DeepSeek
    2. 如果模型要求调用工具，执行工具并回传结果
    3. 模型生成最终回复
    """

    if conversation_history is None:
        conversation_history = []

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    # 第一轮：发送给模型，可能返回 function_call
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        temperature=0.3,
        max_tokens=1024,
    )

    assistant_message = response.choices[0].message

    # 如果模型不要求调用工具，直接返回文本
    if not assistant_message.tool_calls:
        return assistant_message.content or "抱歉，我无法处理这个请求。"

    # ---- 模型要求调用工具，执行工具并回传 ----
    messages.append(assistant_message.model_dump())

    for tool_call in assistant_message.tool_calls:
        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)

        print(f"[Agent] 调用工具：{tool_name}({tool_args})")

        tool_result = execute_tool(tool_name, tool_args)

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_result,
            }
        )

    # 第二轮：将工具结果发送给模型，生成最终回复
    final_response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=1024,
    )

    return final_response.choices[0].message.content or "抱歉，我无法生成回复。"


def run_agent_with_stream(user_message: str, conversation_history: list = None):
    """
    Agent 循环 + 流式输出（给 Streamlit 用）。

    Yields:
        ("tool_start", label)   — 开始调用工具（自然语言标签）
        ("tool_result", data)   — 工具返回的格式化数据
        ("text", chunk)         — 流式回复的文字片段
    """

    if conversation_history is None:
        conversation_history = []

    # 限制历史长度，避免 token 爆炸
    max_history = 20
    if len(conversation_history) > max_history:
        conversation_history = conversation_history[-max_history:]

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    # 第一轮：检测是否需要工具调用
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS,
        temperature=0.3,
        max_tokens=1024,
    )

    assistant_message = response.choices[0].message

    # ---- 不需要工具：直接流式输出（复用首轮结果，不二次请求） ----
    if not assistant_message.tool_calls:
        content = assistant_message.content or ""
        # 按短句切分模拟流式效果，避免生硬的整段吐出
        for i in range(0, len(content), 2):
            yield ("text", content[i:i + 2])
            time.sleep(0.006)
        return

    # ---- 需要工具调用 ----
    tool_calls_info = []
    for tc in assistant_message.tool_calls:
        tool_name = tc.function.name
        tool_args = json.loads(tc.function.arguments)

        label = TOOL_LABELS.get(tool_name, f"正在查询 {tool_name}...")
        yield ("tool_start", label)

        tool_result = execute_tool(tool_name, tool_args)
        tool_calls_info.append((tc.id, tool_name, tool_result))
        yield ("tool_result", tool_result)

    # 将工具调用加入消息历史
    messages.append(assistant_message.model_dump())
    for tc_id, _, tool_result in tool_calls_info:
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc_id,
                "content": tool_result,
            }
        )

    # 第二轮：流式输出最终回复
    stream = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=1024,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield ("text", chunk.choices[0].delta.content)
