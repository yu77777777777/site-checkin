"""
打卡记录模型
这个文件定义了打卡记录在数据库中的结构
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base

class CheckInRecord(Base):
    """
    打卡记录表
    记录每次打卡的信息
    """
    __tablename__ = "checkin_records"

    # 主键
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # 用户ID，关联用户表
    # ForeignKey 表示外键，关联 users 表的 id 字段
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # 打卡类型：in=上班打卡, out=下班打卡
    check_type = Column(String(10), nullable=False)

    # 打卡时间（使用本地时间）
    check_time = Column(DateTime, default=datetime.now)

    # 经度
    longitude = Column(Float, nullable=True)

    # 纬度
    latitude = Column(Float, nullable=True)

    # 地址文本
    address = Column(String(200), nullable=True)

    # 打卡照片路径
    photo = Column(String(200), nullable=True)

    # 备注信息
    remark = Column(String(200), nullable=True)

    # 创建时间
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self):
        return f"<CheckInRecord(id={self.id}, user_id={self.user_id}, type={self.check_type})>"