# AI 智能工地打卡系统

> 一个集成人脸识别、安全帽检测、AI 安全助手的智能工地考勤系统

## 项目简介

本项目是一个面向建筑工地的智能考勤系统，结合 AI 技术实现：

- **人脸识别打卡** - 基于深度学习的人脸特征提取与比对
- **安全帽检测** - YOLOv5 目标检测，确保工人佩戴安全帽
- **AI 安全助手** - 通义千问大模型，提供智能安全提醒
- **GPS 定位验证** - 地理围栏技术，确保在工地范围内打卡
- **工时自动统计** - 智能计算日/周/月工时

## 技术栈

### 前端
- **uni-app + Vue 3** - 跨平台小程序/H5 开发
- **Leaflet** - 轻量级地图组件
- **ECharts** - 数据可视化图表

### 后端
- **FastAPI** - 高性能异步 Python Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **JWT** - 用户认证

### AI 服务
- **face-recognition** - 人脸特征提取与比对
- **YOLOv5 / ultralytics** - 安全帽目标检测
- **通义千问 (Qwen)** - AI 智能对话

## 功能特性

### 核心功能

| 功能 | 描述 | 技术亮点 |
|------|------|----------|
| 用户认证 | 手机号 + 密码登录 | JWT Token 认证 |
| 人脸录入 | 拍照采集人脸特征 | 128维特征向量存储 |
| 人脸打卡 | 拍照 + GPS → 识别 → 打卡 | 1:N 人脸比对 + 地理围栏 |
| 安全帽检测 | AI 检测是否佩戴安全帽 | YOLOv5 目标检测 |
| AI 安全助手 | 智能安全提醒对话 | 通义千问 LLM |
| 工时统计 | 日/周/月工时自动计算 | 聚合查询 + 图表展示 |

### 界面预览

```
┌─────────────────────────────────────┐
│           打卡页面                   │
│  ┌─────────────────────────────┐    │
│  │     2024年3月18日           │    │
│  │       09:30:45              │    │
│  │       星期一                 │    │
│  └─────────────────────────────┘    │
│  ┌─────────────────────────────┐    │
│  │                             │    │
│  │      🗺️ 地图定位区域         │    │
│  │                             │    │
│  └─────────────────────────────┘    │
│                                     │
│         ┌─────────────┐             │
│         │  上班打卡   │             │
│         └─────────────┘             │
│                                     │
│  ┌──────────┐    ┌──────────┐       │
│  │ 上班     │    │ 下班     │       │
│  │  08:30   │    │  --:--   │       │
│  └──────────┘    └──────────┘       │
│                                     │
│      🤖 AI 安全助手                 │
└─────────────────────────────────────┘
```

## 项目结构

```
d:\yu7\Site Check-in\
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── main.py            # 应用入口
│   │   ├── models/            # 数据模型
│   │   │   ├── user.py        # 用户模型
│   │   │   ├── checkin.py     # 打卡记录
│   │   │   └── violation.py   # 违规记录
│   │   ├── routes/            # API 路由
│   │   │   ├── user.py        # 用户相关
│   │   │   ├── checkin.py     # 打卡相关
│   │   │   └── ai.py          # AI 相关
│   │   ├── services/          # 业务逻辑
│   │   │   ├── face_service.py    # 人脸识别
│   │   │   ├── helmet_service.py  # 安全帽检测
│   │   │   └── llm_service.py     # AI 对话
│   │   └── core/              # 核心配置
│   ├── checkin.db             # SQLite 数据库
│   └── requirements.txt       # Python 依赖
│
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── pages/
│   │   │   ├── login/         # 登录页
│   │   │   ├── checkin/       # 打卡页
│   │   │   ├── record/        # 记录页
│   │   │   └── profile/       # 个人中心
│   │   ├── api/               # API 封装
│   │   └── static/            # 静态资源
│   ├── manifest.json          # uni-app 配置
│   └── pages.json             # 页面路由配置
│
└── README.md                   # 项目文档
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- pip / conda

### 快速启动

```bash
# 1. 启动前端
cd frontend
npm run dev:h5 -- --port 5170

# 2. 启动后端
cd backend
python run_server.py
```

> 前端地址: http://localhost:5170
> 后端地址: http://localhost:8000

### 后端部署

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境（可选）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置 AI API Key（通义千问）
# Windows CMD:
set DASHSCOPE_API_KEY=your_api_key
# Windows PowerShell:
$env:DASHSCOPE_API_KEY="your_api_key"
# Linux/Mac:
export DASHSCOPE_API_KEY=your_api_key

# 5. 启动服务
python run_server.py
```

后端启动后访问：
- API 服务: http://localhost:8000
- API 文档: http://localhost:8000/docs

### 前端部署

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. H5 开发模式
npm run dev:h5 -- --port 5170

# 4. 构建生产版本
npm run build:h5
```

前端启动后访问: http://localhost:5170

## API 接口

### 用户相关

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/user/login` | 用户登录 |
| POST | `/api/user/register` | 用户注册 |
| GET | `/api/user/info` | 获取用户信息 |
| POST | `/api/user/register-face` | 人脸录入 |
| GET | `/api/user/face-status` | 人脸录入状态 |

### 打卡相关

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/checkin/face-verify` | 人脸识别打卡 |
| GET | `/api/checkin/today` | 今日打卡记录 |
| GET | `/api/checkin/month` | 月度打卡记录 |
| GET | `/api/checkin/stats` | 打卡统计 |
| GET | `/api/checkin/work-hours` | 工时统计 |

### AI 相关

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | `/api/ai/chat` | AI 对话 |
| GET | `/api/ai/status` | AI 服务状态 |

## 演示流程

### 1. 用户注册与登录

1. 打开应用，进入登录页
2. 点击「注册账号」
3. 填写手机号、密码、姓名
4. 注册成功后自动登录

### 2. 人脸录入

1. 登录后进入个人中心
2. 点击「人脸录入」
3. 对准摄像头拍照
4. 显示「录入成功」

### 3. 人脸识别打卡

1. 进入打卡页面
2. 系统自动获取 GPS 定位
3. 点击打卡按钮
4. 弹出人脸识别窗口
5. 拍照验证身份
6. 显示打卡结果

### 4. AI 安全助手

1. 打卡页面底部点击「AI 安全助手」
2. 输入安全问题
3. AI 智能回答

### 5. 工时统计

1. 进入个人中心
2. 点击「工时统计」
3. 查看日/周/月工时图表

## 面试亮点

### 技术深度

- **异步架构**: FastAPI + SQLAlchemy Async，高并发处理
- **AI 集成**: 人脸识别 + 目标检测 + LLM 对话，多模态 AI 应用
- **地理围栏**: GPS 定位验证，确保打卡位置合规
- **数据可视化**: ECharts 图表，工时数据直观展示

### 产品思维

- **痛点分析**: 解决工地考勤代打卡、安全帽佩戴监管难问题
- **安全合规**: 不戴安全帽触发 AI 提醒，强化安全意识
- **自动化**: 工时自动计算，减少人工统计成本

### 工程能力

- **前后端分离**: RESTful API 设计，职责清晰
- **代码规范**: 模块化设计，易于维护扩展
- **错误处理**: 优雅降级，AI 服务不可用时使用预设提醒

## 常见问题

### Q: 安全帽检测不可用？

A: 安全帽检测依赖 PyTorch，如果 PyTorch 安装失败，系统会自动禁用该功能，其他功能正常使用。

### Q: AI 对话返回错误？

A: 请检查：
1. 是否正确配置 `DASHSCOPE_API_KEY` 环境变量
2. API Key 是否有效（百炼按量计费账户）
3. 账户是否有余额

### Q: 人脸识别失败？

A: 请确保：
1. 已完成人脸录入
2. 光线充足，面部清晰
3. 正对摄像头

## 后续规划

- [ ] WebSocket 实时通知
- [ ] 活体检测（防照片作弊）
- [ ] 语音播报（TTS）
- [ ] 小程序端发布
- [ ] 管理后台

## License

MIT License

---

**作者**: [Your Name]
**项目地址**: [GitHub Repository URL]