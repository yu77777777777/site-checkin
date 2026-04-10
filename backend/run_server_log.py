"""
后端启动脚本（带日志输出）
"""
import subprocess
import sys

# 启动 FastAPI 服务器
cmd = [
    sys.executable,
    "-m", "uvicorn",
    "run_server:app",
    "--host", "0.0.0.0",
    "--port", "8000",
    "--reload"
]

print("Python:", sys.executable)
print("正在启动服务器...")
print("API 文档地址：http://localhost:8000/docs")
print("=" * 50)

subprocess.run(cmd)