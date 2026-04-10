"""
违规记录模型
记录工人的违规行为（如未佩戴安全帽）
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from ..database import Base


class Violation(Base):
    """
    违规记录表
    """
    __tablename__ = "violations"

    # 主键
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # 用户 ID（外键关联 users 表）
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # 违规类型
    # no_helmet: 未佩戴安全帽
    # no_vest: 未穿反光背心
    # other: 其他违规
    violation_type = Column(String(50), nullable=False, default="no_helmet")

    # 违规描述
    description = Column(String(200), nullable=True)

    # 违规照片（Base64 或存储路径）
    image = Column(Text, nullable=True)

    # AI 提醒内容
    ai_reminder = Column(Text, nullable=True)

    # 处理状态
    # pending: 待处理
    # resolved: 已处理
    status = Column(String(20), default="pending")

    # 创建时间
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Violation(id={self.id}, user_id={self.user_id}, type={self.violation_type})>"