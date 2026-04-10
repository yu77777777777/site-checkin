"""
AI 对话服务
使用通义千问（Qwen）API 进行智能对话

依赖安装：
pip install dashscope python-dotenv

使用前需要配置 API Key：
1. 注册阿里云账号
2. 开通百炼服务：https://bailian.console.aliyun.com/
3. 获取 API Key
4. 在 backend/.env 文件中配置：DASHSCOPE_API_KEY=your_api_key
"""

import os
from typing import Optional
from pathlib import Path

# 尝试从 .env 文件加载环境变量
try:
    from dotenv import load_dotenv
    # 加载 backend/.env 文件
    env_path = Path(__file__).parent.parent.parent / ".env"
    load_dotenv(env_path)
except ImportError:
    pass  # python-dotenv 未安装，使用系统环境变量

# 尝试导入 dashscope
try:
    import dashscope
    from dashscope import Generation
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False
    print("警告: dashscope 库未安装，AI 对话功能将不可用")
    print("请运行: pip install dashscope")

# API Key 配置
# 优先从环境变量读取，支持 .env 文件
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY", "")

# 系统提示词 - 安全提醒场景
SAFETY_SYSTEM_PROMPT = """你是一个工地安全助手，负责提醒工人注意安全。

你的职责：
1. 当工人未佩戴安全帽时，友好地提醒他们
2. 宣传工地安全知识
3. 回答工人关于安全的问题

回答要求：
- 语气友好但严肃
- 简短有力，不超过100字
- 强调安全的重要性
- 可以适当使用一些工地安全的口号"""

# 预设的安全提醒（当 API 不可用时使用）
DEFAULT_SAFETY_REMINDERS = {
    "no_helmet": """
⚠️ 安全提醒：

您好！检测到您尚未佩戴安全帽。

安全帽是保护您头部安全的重要装备，可以有效防止高空坠物、碰撞等意外伤害。

请佩戴好安全帽后再进行工作，安全第一！

"安全帽是护身宝，上班之前要戴好"
""",
    "default": """
⚠️ 安全提醒：

请注意工地安全，遵守安全规范。

"安全无小事，责任大于天"
"""
}


def is_llm_available() -> bool:
    """检查 AI 对话服务是否可用"""
    return DASHSCOPE_AVAILABLE and bool(DASHSCOPE_API_KEY)


def chat_with_ai(message: str, context: Optional[str] = None) -> str:
    """
    与 AI 进行对话

    Args:
        message: 用户消息
        context: 上下文信息（可选）

    Returns:
        AI 的回复
    """
    if not DASHSCOPE_AVAILABLE:
        return "AI 对话服务不可用，请安装 dashscope 库"

    if not DASHSCOPE_API_KEY:
        return get_safety_reminder("default")

    try:
        # 设置 API Key
        dashscope.api_key = DASHSCOPE_API_KEY

        # 构建消息
        messages = [
            {"role": "system", "content": SAFETY_SYSTEM_PROMPT},
        ]

        if context:
            messages.append({"role": "system", "content": f"上下文信息：{context}"})

        messages.append({"role": "user", "content": message})

        # 调用通义千问 API
        response = Generation.call(
            model='qwen-plus',  # 使用 qwen-plus 模型
            messages=messages,
            result_format='message',
            max_tokens=200,
            temperature=0.7
        )

        if response.status_code == 200:
            # 提取回复内容
            content = response.output.choices[0].message.content
            return content
        else:
            print(f"AI 对话失败: {response.code} - {response.message}")
            return get_safety_reminder("default")

    except Exception as e:
        print(f"AI 对话异常: {e}")
        return get_safety_reminder("default")


def get_safety_reminder(violation_type: str = "default") -> str:
    """
    获取安全提醒（预设或 AI 生成）

    Args:
        violation_type: 违规类型，如 "no_helmet"

    Returns:
        安全提醒文本
    """
    # 如果 AI 服务可用，尝试生成个性化提醒
    if is_llm_available():
        if violation_type == "no_helmet":
            return chat_with_ai(
                "有一个工人打卡时未佩戴安全帽，请给他一个温馨的安全提醒。",
                context="工地打卡系统检测到违规行为"
            )
        else:
            return chat_with_ai(
                "请给工人一个简短的安全提醒。",
                context="工地打卡系统"
            )

    # 否则返回预设提醒
    return DEFAULT_SAFETY_REMINDERS.get(violation_type, DEFAULT_SAFETY_REMINDERS["default"])


def chat_about_safety(question: str) -> str:
    """
    回答安全相关问题

    Args:
        question: 用户问题

    Returns:
        AI 回答
    """
    if not is_llm_available():
        return "AI 服务暂时不可用，如有安全问题请联系安全管理员。"

    return chat_with_ai(
        question,
        context="用户正在使用工地打卡系统，想了解安全相关知识"
    )


# ========== 使用说明 ==========
"""
使用前配置步骤：

1. 安装依赖：
   pip install dashscope

2. 获取 API Key：
   - 访问 https://dashscope.console.aliyun.com/
   - 开通 DashScope 服务
   - 创建 API Key

3. 配置环境变量（Windows）：
   set DASHSCOPE_API_KEY=your_api_key

   或在代码中设置：
   dashscope.api_key = "your_api_key"

4. 测试：
   from llm_service import chat_with_ai
   print(chat_with_ai("你好"))

费用说明：
- qwen-plus 模型：约 0.004 元/千 token
- 测试阶段费用很低，基本可以忽略

支持的模型：
- qwen-turbo：快速版，适合简单对话
- qwen-plus：标准版，性价比高（推荐）
- qwen-max：高级版，效果最好
"""