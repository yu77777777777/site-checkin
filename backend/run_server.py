"""
直接启动后端
"""
import os
import sys
import logging

# 配置日志输出
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('server.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# 在导入任何模块之前设置环境变量
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['KMP_INIT_AT_FORK'] = 'FALSE'

print(f"Python: {sys.executable}")
print("启动 AI 工地打卡系统 API 服务器...")
print("访问 http://localhost:8000/docs 查看 API 文档")

# 现在导入 uvicorn 和 app
import uvicorn
from app.main import app

print("服务器运行中，按 Ctrl+C 停止...")
uvicorn.run(app, host='0.0.0.0', port=8000, reload=False, log_level='info')