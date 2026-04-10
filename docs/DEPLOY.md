# 部署指南

## 环境要求

| 软件 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 后端运行环境 |
| Node.js | 16+ | 前端构建工具 |
| pip/conda | 最新 | Python 包管理 |

## 一、后端部署

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

**获取通义千问 API Key：**
1. 访问 https://bailian.console.aliyun.com/
2. 开通「模型服务灵积」按量计费
3. 创建 API Key

**设置环境变量：**

Windows CMD:
```cmd
set DASHSCOPE_API_KEY=sk-xxxxxxxx
```

Windows PowerShell:
```powershell
$env:DASHSCOPE_API_KEY="sk-xxxxxxxx"
```

Linux/Mac:
```bash
export DASHSCOPE_API_KEY=sk-xxxxxxxx
```

### 3. 启动服务

开发模式：
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

生产模式：
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. 验证服务

访问 http://localhost:8000/docs 查看 API 文档

## 二、前端部署

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 开发模式

```bash
npm run dev:h5
```

访问 http://localhost:5173

### 3. 生产构建

```bash
npm run build:h5
```

构建产物在 `dist/build/h5` 目录

## 三、常见问题

### Q: PyTorch 安装失败？

安全帽检测依赖 PyTorch，如果安装失败可以跳过，系统会自动禁用该功能：

```bash
# 跳过 PyTorch，只安装其他依赖
pip install fastapi uvicorn sqlalchemy python-multipart python-jose passlib python-dotenv dashscope face-recognition
```

### Q: face-recognition 安装失败？

Windows 需要安装 Visual Studio Build Tools：

1. 下载 https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. 安装「C++ 桌面开发」工作负载
3. 重新运行 `pip install face-recognition`

### Q: 跨域问题？

后端已配置 CORS，允许所有来源访问。生产环境建议限制来源：

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # 限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 四、生产部署建议

### 使用 Gunicorn (Linux)

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/frontend/dist/build/h5;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 使用 PM2 守护进程

```bash
npm install -g pm2
pm2 start "uvicorn app.main:app --host 0.0.0.0 --port 8000" --name checkin-api
```

## 五、测试账号

首次运行时，可以注册新账号：

1. 打开前端登录页
2. 点击「注册账号」
3. 填写手机号、密码、姓名
4. 注册成功后自动登录