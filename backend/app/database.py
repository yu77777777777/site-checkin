"""
数据库配置文件
这个文件负责：
1. 创建数据库连接
2. 创建数据表结构
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# 数据库文件路径
# __file__ 是当前文件的路径
# os.path.dirname 获取目录路径
# os.path.join 拼接路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'checkin.db')}"

# 创建数据库引擎
# connect_args={"check_same_thread": False} 是SQLite特有的配置
# SQLite默认只允许创建它的线程访问，这个配置允许所有线程访问
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# 创建会话工厂
# SessionLocal 是用来创建数据库会话的类
# autocommit=False: 需要手动提交事务
# autoflush=False: 需要手动刷新
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
# 所有数据模型都需要继承这个基类
Base = declarative_base()

# 获取数据库会话的依赖函数
# 这是FastAPI的依赖注入模式
def get_db():
    """
    获取数据库会话
    使用 yield 关键字，请求结束后自动关闭会话
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()