"""
用户设置模型
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from ..database import Base


class UserSettings(Base):
    """
    用户设置表模型
    每个用户只有一个设置记录
    """
    __tablename__ = "user_settings"

    # 主键，自增
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # 用户ID，关联users表，唯一
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    # 通知设置
    checkin_reminder_minutes = Column(Integer, default=15)  # 提前多少分钟提醒打卡
    ai_reminder = Column(Boolean, default=True)              # AI安全提醒

    # 通用设置
    emergency_contact_name = Column(String(50), nullable=True)    # 紧急联系人姓名
    emergency_contact_phone = Column(String(20), nullable=True)   # 紧急联系人电话

    # 更新时间
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<UserSettings(user_id={self.user_id})>"