"""
AI 相关路由
处理 AI 对话、安全提醒等请求
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from ..database import get_db
from ..models.user import User

# 创建路由器
router = APIRouter()


# ========== Pydantic 模型 ==========

class ChatRequest(BaseModel):
    """对话请求"""
    message: str
    context: Optional[str] = None


class ChatResponse(BaseModel):
    """对话响应"""
    success: bool
    message: str
    reply: str


class SafetyReminderRequest(BaseModel):
    """安全提醒请求"""
    violation_type: str = "default"  # no_helmet, no_vest, etc.


class SafetyReminderResponse(BaseModel):
    """安全提醒响应"""
    success: bool
    reminder: str


# ========== 工具函数 ==========

def get_current_user(db: Session) -> User:
    """获取当前用户（简化版）"""
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")
    return user


# ========== API 路由 ==========

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    AI 对话接口
    与 AI 进行智能对话
    """
    from ..services.llm_service import chat_with_ai, is_llm_available

    if not is_llm_available():
        return ChatResponse(
            success=False,
            message="AI 服务暂不可用",
            reply="抱歉，AI 服务暂时不可用，请稍后再试。"
        )

    try:
        reply = chat_with_ai(request.message, request.context)
        return ChatResponse(
            success=True,
            message="对话成功",
            reply=reply
        )
    except Exception as e:
        return ChatResponse(
            success=False,
            message=f"对话失败: {str(e)}",
            reply="抱歉，对话过程中出现错误。"
        )


@router.post("/safety-reminder", response_model=SafetyReminderResponse)
def get_safety_reminder(request: SafetyReminderRequest):
    """
    获取安全提醒
    根据违规类型返回相应的安全提醒
    """
    from ..services.llm_service import get_safety_reminder

    try:
        reminder = get_safety_reminder(request.violation_type)
        return SafetyReminderResponse(
            success=True,
            reminder=reminder
        )
    except Exception as e:
        return SafetyReminderResponse(
            success=False,
            reminder="请注意安全，遵守工地安全规范。"
        )


@router.get("/status")
def get_ai_status():
    """
    获取 AI 服务状态
    """
    from ..services.llm_service import is_llm_available
    from ..services.helmet_service import is_helmet_detection_available

    return {
        "llm_available": is_llm_available(),
        "helmet_detection_available": is_helmet_detection_available()
    }