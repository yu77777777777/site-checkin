"""
用户模型
这个文件定义了用户数据在数据库中的结构
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.sql import func
from ..database import Base

class User(Base):
    """
    用户表模型
    __tablename__ 定义表名
    Column 定义字段
    """
    __tablename__ = "users"

    # 主键，自增
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # 手机号，唯一，不能为空
    phone = Column(String(11), unique=True, nullable=False, index=True)

    # 密码（加密后的）
    password = Column(String(100), nullable=False)

    # 用户名
    name = Column(String(50), nullable=True)

    # 工号
    employee_id = Column(String(50), nullable=True)

    # 项目名称
    project_name = Column(String(100), nullable=True)

    # 头像路径
    avatar = Column(String(200), nullable=True)

    # 人脸特征向量（JSON 格式的 128 维向量）
    face_encoding = Column(Text, nullable=True)

    # 是否已录入人脸
    face_registered = Column(Boolean, default=False)

    # 创建时间
    # server_default=func.now() 表示数据库自动设置当前时间
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        """打印对象时显示的信息"""
        return f"<User(id={self.id}, phone={self.phone}, name={self.name})>"