"""
FastAPI 主入口文件
这是整个后端应用的启动点
"""

# =========== 必须在任何 import 之前设置环境变量 ===========
import os
import sys

# 解决 OpenMP 冲突 (torch/ultralytics 在 Windows 上的 DLL 问题)
# 这些环境变量必须在 import torch 或 import ultralytics 之前设置
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['KMP_INIT_AT_FORK'] = 'FALSE'

# 添加 torch lib 到 DLL 搜索路径 (Windows Python 3.8+)
if sys.platform == 'win32':
    try:
        # 尝试多个可能的 torch lib 路径
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                        'Lib', 'site-packages', 'torch', 'lib'),
            os.path.join(sys.base_prefix, 'Lib', 'site-packages', 'torch', 'lib'),
        ]
        for torch_lib in possible_paths:
            if os.path.exists(torch_lib):
                os.add_dll_directory(torch_lib)
                break
    except Exception:
        pass
# ========================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .models import User, CheckInRecord, Violation, UserSettings  # 导入模型，确保表会被创建

# 创建 FastAPI 应用实例
app = FastAPI(
    title="工地打卡系统 API",
    description="AI工地打卡系统后端接口",
    version="1.0.0"
)

# 配置跨域 (CORS)
# 允许前端从不同端口/域名访问后端
# 生产环境请将 allow_origins 改为具体的域名列表
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5170",
        "http://localhost:5171",
        "http://127.0.0.1:5170",
        "http://127.0.0.1:5171",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)

# 创建数据库表
# 如果表不存在，会自动创建
Base.metadata.create_all(bind=engine)


# 根路径 - 测试接口
@app.get("/")
def root():
    """测试接口，确认服务正在运行"""
    return {"message": "工地打卡系统API运行中", "status": "ok"}


# 健康检查接口
@app.get("/health")
def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


# 导入并注册路由
from .routes import user, checkin, ai

app.include_router(user.router, prefix="/api/user", tags=["用户"])
app.include_router(checkin.router, prefix="/api/checkin", tags=["打卡"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI服务"])


# 启动说明：
# 在命令行运行: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# --reload: 代码修改后自动重启
# --host 0.0.0.0: 允许外部访问
# --port 8000: 使用8000端口