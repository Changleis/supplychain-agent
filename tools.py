"""
SupplyChain-Agent 工具函数 + 模拟数据
三个Tool：订单查询 / 运输追踪 / 库存预警
"""

# ============================================================
# 模拟数据库
# ============================================================

ORDERS = {
    "ORD001": {
        "order_id": "ORD001",
        "customer": "厦门华联电子",
        "product": "电子元器件-IC芯片",
        "quantity": 5000,
        "status": "已发货",
        "warehouse": "厦门仓",
        "created_at": "2026-06-25",
        "estimated_ship": "2026-06-28",
        "actual_ship": "2026-06-28",
        "estimated_arrival": "2026-07-03",
        "carrier": "顺丰快运",
    },
    "ORD002": {
        "order_id": "ORD002",
        "customer": "上海浦东工厂",
        "product": "汽车零部件-轴承",
        "quantity": 200,
        "status": "拣货中",
        "warehouse": "厦门仓",
        "created_at": "2026-06-29",
        "estimated_ship": "2026-07-02",
        "actual_ship": None,
        "estimated_arrival": "2026-07-05",
        "carrier": "德邦物流",
    },
    "ORD003": {
        "order_id": "ORD003",
        "customer": "深圳速达科技",
        "product": "显示面板-OLED模组",
        "quantity": 1200,
        "status": "待审核",
        "warehouse": "西安仓",
        "created_at": "2026-06-30",
        "estimated_ship": "2026-07-02",
        "actual_ship": None,
        "estimated_arrival": "2026-07-06",
        "carrier": "中通快运",
    },
    "ORD004": {
        "order_id": "ORD004",
        "customer": "广州通途物流",
        "product": "包装材料-纸箱",
        "quantity": 10000,
        "status": "已完成",
        "warehouse": "厦门仓",
        "created_at": "2026-06-15",
        "estimated_ship": "2026-06-18",
        "actual_ship": "2026-06-18",
        "estimated_arrival": "2026-06-22",
        "carrier": "顺丰快运",
    },
}

SHIPMENTS = {
    "SH20260628": {
        "tracking_number": "SH20260628",
        "order_id": "ORD001",
        "origin": "厦门仓",
        "destination": "上海市浦东新区张江高科技园区",
        "carrier": "顺丰快运",
        "status": "运输中",
        "current_location": "厦门港",
        "milestone": "已装船",
        "estimated_arrival": "2026-07-03 14:00",
        "history": [
            {"time": "2026-06-28 09:30", "event": "厦门仓揽收"},
            {"time": "2026-06-28 16:00", "event": "到达厦门分拣中心"},
            {"time": "2026-06-29 08:00", "event": "离开厦门分拣中心"},
            {"time": "2026-06-29 14:00", "event": "到达厦门港，等待装船"},
            {"time": "2026-07-01 10:00", "event": "已装船，发往上海"},
        ],
    },
    "SH20260701": {
        "tracking_number": "SH20260701",
        "order_id": "ORD002",
        "origin": "厦门仓",
        "destination": "上海市浦东新区",
        "carrier": "德邦物流",
        "status": "待揽收",
        "current_location": "厦门仓",
        "milestone": "订单已生成，等待揽收",
        "estimated_arrival": "2026-07-05 18:00",
        "history": [
            {"time": "2026-07-01 08:00", "event": "运单已创建"},
        ],
    },
    "SH20260703": {
        "tracking_number": "SH20260703",
        "order_id": "ORD004",
        "origin": "厦门仓",
        "destination": "广州市白云区",
        "carrier": "顺丰快运",
        "status": "已签收",
        "current_location": "广州白云区网点",
        "milestone": "已签收",
        "estimated_arrival": "2026-06-22 16:00",
        "history": [
            {"time": "2026-06-18 10:00", "event": "厦门仓揽收"},
            {"time": "2026-06-19 08:00", "event": "运输中"},
            {"time": "2026-06-21 14:00", "event": "到达广州分拣中心"},
            {"time": "2026-06-22 09:30", "event": "派送中"},
            {"time": "2026-06-22 15:00", "event": "已签收，签收人：李经理"},
        ],
    },
}

INVENTORY = {
    "SKU-B001": {
        "sku": "SKU-B001",
        "name": "IC芯片-STM32F407",
        "warehouse": "厦门仓",
        "current_stock": 350,
        "safety_stock": 200,
        "max_stock": 2000,
        "unit": "片",
        "reorder_point": 300,
        "supplier": "深圳华强北电子",
        "lead_time_days": 7,
        "last_restock": "2026-06-20",
    },
    "SKU-B002": {
        "sku": "SKU-B002",
        "name": "轴承-6205深沟球",
        "warehouse": "厦门仓",
        "current_stock": 80,
        "safety_stock": 100,
        "max_stock": 500,
        "unit": "个",
        "reorder_point": 120,
        "supplier": "浙江天马轴承",
        "lead_time_days": 5,
        "last_restock": "2026-06-10",
    },
    "SKU-B003": {
        "sku": "SKU-B003",
        "name": "OLED显示模组-6.5寸",
        "warehouse": "西安仓",
        "current_stock": 45,
        "safety_stock": 50,
        "max_stock": 300,
        "unit": "块",
        "reorder_point": 80,
        "supplier": "京东方科技",
        "lead_time_days": 10,
        "last_restock": "2026-06-15",
    },
    "SKU-B004": {
        "sku": "SKU-B004",
        "name": "瓦楞纸箱-60x40x30cm",
        "warehouse": "厦门仓",
        "current_stock": 8500,
        "safety_stock": 2000,
        "max_stock": 20000,
        "unit": "个",
        "reorder_point": 3000,
        "supplier": "福建联盛纸业",
        "lead_time_days": 3,
        "last_restock": "2026-06-28",
    },
}

# ============================================================
# 工具函数定义（DeepSeek Function Calling 格式）
# ============================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "根据订单号查询订单的当前状态，包括仓库、预计发货时间、承运商等信息。当用户询问某个订单的情况时调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "订单号，例如 ORD001、ORD002",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_shipment_tracking",
            "description": "根据运单号查询运输状态，包括当前位置、运输节点、预计到达时间。当用户询问运输进度或物流信息时调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "tracking_number": {
                        "type": "string",
                        "description": "运单号，例如 SH20260628、SH20260701",
                    }
                },
                "required": ["tracking_number"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_inventory_alert",
            "description": "根据SKU编码查询库存状态，检查是否低于安全库存线并给出补货建议。当用户询问库存情况或是否需要补货时调用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "sku": {
                        "type": "string",
                        "description": "SKU编码，例如 SKU-B001、SKU-B002",
                    }
                },
                "required": ["sku"],
            },
        },
    },
]

# ============================================================
# 工具执行函数
# ============================================================


def get_order_status(order_id: str) -> dict:
    """查询订单状态"""
    order = ORDERS.get(order_id.upper())
    if not order:
        return {"error": f"未找到订单 {order_id}，请确认订单号是否正确。"}
    return order


def get_shipment_tracking(tracking_number: str) -> dict:
    """查询运输状态"""
    shipment = SHIPMENTS.get(tracking_number.upper())
    if not shipment:
        return {
            "error": f"未找到运单 {tracking_number}，请确认运单号是否正确。以下为可查询运单：SH20260628、SH20260701、SH20260703"
        }
    return shipment


def check_inventory_alert(sku: str) -> dict:
    """库存预警查询"""
    item = INVENTORY.get(sku.upper())
    if not item:
        return {"error": f"未找到SKU {sku}，请确认编码是否正确。"}

    result = dict(item)  # 复制原始数据

    if item["current_stock"] <= item["safety_stock"]:
        shortage = item["safety_stock"] - item["current_stock"]
        result["alert_level"] = "🔴 紧急"
        result["alert_message"] = (
            f"当前库存{item['current_stock']}{item['unit']}已低于安全库存线"
            f"（{item['safety_stock']}{item['unit']}），缺口{shortage}{item['unit']}。\n"
            f"建议立即向 {item['supplier']} 发起补货订单，建议采购量："
            f"{item['max_stock'] - item['current_stock']}{item['unit']}"
            f"（补至最大库存），预计到货周期 {item['lead_time_days']} 天。"
        )
    elif item["current_stock"] <= item["reorder_point"]:
        result["alert_level"] = "🟡 预警"
        result["alert_message"] = (
            f"当前库存{item['current_stock']}{item['unit']}接近安全库存线"
            f"（{item['safety_stock']}{item['unit']}），建议关注并适时补货。\n"
            f"推荐供应商：{item['supplier']}"
            f"，采购提前期 {item['lead_time_days']} 天。"
        )
    else:
        result["alert_level"] = "🟢 正常"
        result["alert_message"] = (
            f"当前库存{item['current_stock']}{item['unit']}，库存充足"
            f"（安全线 {item['safety_stock']}{item['unit']}），无需补货。"
        )

    return result


# ============================================================
# 工具分发器
# ============================================================

TOOL_EXECUTOR = {
    "get_order_status": get_order_status,
    "get_shipment_tracking": get_shipment_tracking,
    "check_inventory_alert": check_inventory_alert,
}


def execute_tool(tool_name: str, tool_args: dict) -> str:
    """执行工具调用，返回格式化字符串结果"""
    func = TOOL_EXECUTOR.get(tool_name)
    if not func:
        return f"错误：未知工具 {tool_name}"

    result = func(**tool_args)
    if isinstance(result, dict):
        # 格式化输出
        if "error" in result:
            return result["error"]
        # 去掉内部字段，转为可读文本
        return format_tool_result(tool_name, result)
    return str(result)


def format_tool_result(tool_name: str, data: dict) -> str:
    """将工具返回数据格式化为易读文本"""
    lines = []
    if tool_name == "get_order_status":
        lines.append(f"订单号：{data.get('order_id')}")
        lines.append(f"客户：{data.get('customer')}")
        lines.append(f"商品：{data.get('product')} × {data.get('quantity')}")
        lines.append(f"状态：{data.get('status')}")
        lines.append(f"仓库：{data.get('warehouse')}")
        lines.append(f"创建时间：{data.get('created_at')}")
        lines.append(f"预计发货：{data.get('estimated_ship', '待定')}")
        if data.get("actual_ship"):
            lines.append(f"实际发货：{data['actual_ship']}")
        lines.append(f"预计到达：{data.get('estimated_arrival', '待定')}")
        lines.append(f"承运商：{data.get('carrier')}")

    elif tool_name == "get_shipment_tracking":
        lines.append(f"运单号：{data.get('tracking_number')}")
        lines.append(f"关联订单：{data.get('order_id')}")
        lines.append(f"起运地：{data.get('origin')}")
        lines.append(f"目的地：{data.get('destination')}")
        lines.append(f"承运商：{data.get('carrier')}")
        lines.append(f"状态：{data.get('status')}")
        lines.append(f"当前位置：{data.get('current_location')}")
        lines.append(f"节点：{data.get('milestone')}")
        lines.append(f"预计到达：{data.get('estimated_arrival')}")
        lines.append("")
        lines.append("📍 轨迹详情：")
        for h in data.get("history", []):
            lines.append(f"  {h['time']} — {h['event']}")

    elif tool_name == "check_inventory_alert":
        lines.append(f"SKU：{data.get('sku')}")
        lines.append(f"商品：{data.get('name')}")
        lines.append(f"仓库：{data.get('warehouse')}")
        lines.append(f"当前库存：{data.get('current_stock')} {data.get('unit')}")
        lines.append(f"安全库存线：{data.get('safety_stock')} {data.get('unit')}")
        lines.append(f"补货点：{data.get('reorder_point')} {data.get('unit')}")
        lines.append(f"供应商：{data.get('supplier')}")
        lines.append(f"采购提前期：{data.get('lead_time_days')} 天")
        lines.append(f"预警状态：{data.get('alert_level')}")
        lines.append("")
        lines.append(data.get("alert_message", ""))

    return "\n".join(lines)
