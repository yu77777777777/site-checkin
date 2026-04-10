# AI 工地打卡系统 - 人脸识别 + 安全帽检测集成方案

## 项目状态

**备份时间**: 2026-03-24
**备份位置**: `backup_20260324/`

---

## 需求分析

### 核心功能
1. **人脸录入**：用户拍照 → 检测人脸 → 注册到百度人脸库 → 存储 face_token
2. **人脸验证打卡**：拍照 → 验证人脸 → 检测安全帽 → 完成打卡
3. **安全帽检测**：使用 YOLO 模型检测是否佩戴安全帽

### 技术方案
| 模块 | 方案 | 说明 |
|------|------|------|
| 人脸识别 | 百度 AI 开放平台 | 使用 HTTP API 直接调用，存储 face_token |
| 安全帽检测 | YOLOv5/YOLOv8 | 本地模型检测 |
| AI 安全助手 | 通义千问 (DashScope) | 智能安全提醒 |

---

## 问题诊断

### 当前问题
1. `detect_face()` 返回 `param[image]format error` - Base64 图片格式问题
2. 百度 API 的 `verify_face` 需要使用 `FACE_TOKEN` 类型进行比对

### 根本原因
- 前端传来的 Base64 字符串包含 `data:image/jpeg;base64,` 前缀
- `verify_face()` 需要将 `face_token` 进行 Base64 编码后传给 API

---

## 解决方案

### 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│  小程序端 (uni-app)                                          │
│  ├── 人脸录入：拍照 → Base64 → /api/user/register-face     │
│  └── 打卡：拍照 → Base64 → /api/checkin/face-verify        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  后端 API (FastAPI)                                          │
│  ├── /api/user/register-face                                │
│  │   └── detect_face() → register_face() → 存储 face_token  │
│  └── /api/checkin/face-verify                               │
│      └── verify_face(face_token) → detect_helmet() → 打卡   │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  AI 服务层                                                    │
│  ├── 百度人脸识别 API (HTTP)                                │
│  │   ├── /rest/2.0/face/v3/detect                           │
│  │   ├── /rest/2.0/face/v3/faceset/user/add                 │
│  │   └── /rest/2.0/face/v3/match                            │
│  └── YOLO 安全帽检测 (本地)                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 实施步骤

### Step 1: 修复百度人脸识别服务

#### 1.1 统一使用 `face_service_new.py`

将 `face_service_new.py` 重命名为 `baidu_face_service.py`，替换现有文件。

**关键函数**:
- `get_access_token()` - 获取并缓存 Token
- `clean_base64()` - 清理 Base64 字符串
- `detect_face()` - 人脸检测
- `register_face()` - 注册人脸
- `verify_face()` - 人脸验证（使用 FACE_TOKEN）
- `is_service_available()` - 服务状态检查

#### 1.2 修改路由文件导入

**`routes/user.py`**:
```python
from ..services.baidu_face_service import (
    is_service_available,  # 改名
    detect_face,
    register_face
)
```

**`routes/checkin.py`**:
```python
from ..services.baidu_face_service import (
    is_service_available,
    detect_face,
    verify_face
)
```

---

### Step 2: 修复人脸验证流程

#### 2.1 `verify_face()` 函数关键修改

```python
def verify_face(image_base64: str, face_token: str) -> Dict[str, Any]:
    """
    1:1 人脸验证 - 使用 FACE_TOKEN 类型
    """
    # ... 获取 access_token ...

    # 将 face_token 进行 Base64 编码（API 要求）
    face_token_encoded = base64.b64encode(face_token.encode()).decode()

    # 构建图片数组：第一张 BASE64，第二张 FACE_TOKEN
    payload = [
        {'image': image_base64, 'image_type': 'BASE64'},
        {'image': face_token_encoded, 'image_type': 'FACE_TOKEN'}
    ]

    response = requests.post(match_url, headers=headers, json=payload)
    # ...
```

---

### Step 3: 集成安全帽检测

#### 3.1 打卡流程（`checkin.py`）

```python
@router.post("/face-verify", response_model=FaceCheckInResponse)
def face_verify_checkin(request: FaceCheckInRequest, db: Session):
    user = get_current_user(db)

    # 1. 检查是否已录入人脸
    if not user.face_registered or not user.face_encoding:
        return FaceCheckInResponse(success=False, message="请先录入人脸")

    # 2. 清理 Base64
    image_base64 = request.image.split(',')[1] if ',' in request.image else request.image

    # 3. 人脸验证
    verify_result = verify_face(image_base64, user.face_encoding)
    if not verify_result['success'] or not verify_result['is_match']:
        return FaceCheckInResponse(success=False, message="人脸验证失败")

    # 4. 安全帽检测
    helmet_result = detect_helmet_from_base64(image_base64)
    if helmet_result.get('has_person') and not helmet_result.get('has_helmet'):
        # 记录违规
        # 返回未戴安全帽提示
        return FaceCheckInResponse(
            success=False,
            message="未佩戴安全帽，无法打卡",
            has_helmet=False
        )

    # 5. 完成打卡
    record = CheckInRecord(...)
    db.add(record)
    db.commit()

    return FaceCheckInResponse(success=True, message="打卡成功", record=record)
```

---

### Step 4: 添加调试日志

在关键函数中添加日志输出：

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def detect_face(image_base64: str):
    logger.info(f"收到图片长度：{len(image_base64)}")
    # ...
    logger.info(f"API 响应：{result}")
    # ...
```

---

## 测试流程

### 1. 启动后端
```bash
cd backend
D:\python\python.exe run_server.py
```

### 2. 测试人脸录入
```bash
# 使用 curl 或 Postman
POST http://localhost:8000/api/user/register-face
Content-Type: application/json
Authorization: Bearer <token>

{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**预期响应**:
```json
{
  "success": true,
  "message": "人脸录入成功"
}
```

### 3. 测试人脸验证打卡
```bash
POST http://localhost:8000/api/checkin/face-verify
Content-Type: application/json

{
  "check_type": "in",
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
  "longitude": 114.123456,
  "latitude": 30.123456
}
```

**预期响应**:
```json
{
  "success": true,
  "message": "上班打卡成功（已佩戴安全帽）",
  "record": {...},
  "has_helmet": true
}
```

---

## 文件清单

### 需要修改的文件
| 文件 | 修改内容 |
|------|----------|
| `backend/app/services/baidu_face_service.py` | 替换为简化版 HTTP API 实现 |
| `backend/app/routes/user.py` | 更新导入，使用 `is_service_available` |
| `backend/app/routes/checkin.py` | 更新导入，修复人脸验证流程 |
| `backend/run_server.py` | 添加日志配置 |

### 保持不变的文件
| 文件 | 说明 |
|------|------|
| `backend/app/services/helmet_service.py` | YOLO 安全帽检测 |
| `backend/app/services/llm_service.py` | AI 对话服务 |
| `backend/app/models/*.py` | 数据库模型 |

---

## 常见问题排查

### Q1: `param[image]format error`
**原因**: Base64 字符串包含前缀或换行符
**解决**: 使用 `clean_base64()` 函数清理

### Q2: `FACE_TOKEN` 验证失败
**原因**: `face_token` 未进行 Base64 编码
**解决**: `face_token_encoded = base64.b64encode(face_token.encode()).decode()`

### Q3: 安全帽检测不可用
**原因**: PyTorch/YOLO 未正确安装
**解决**: 系统会自动降级，不影响人脸打卡

---

## 项目总结

### 技术亮点
1. **多模态 AI 集成**: 人脸识别 + 目标检测 + LLM 对话
2. **HTTP API 直连**: 不依赖 SDK，代码更轻量
3. **Token 缓存机制**: 减少 API 调用次数
4. **优雅降级**: AI 服务不可用时系统仍可运行

### 面试价值
- 展示 AI 集成能力
- 展示工程化思维（错误处理、降级方案）
- 展示产品思维（安全合规流程）

---

## 下一步行动

1. ✅ 代码已备份 (`backup_20260324/`)
2. ⏳ 替换 `baidu_face_service.py`
3. ⏳ 更新路由文件导入
4. ⏳ 测试人脸录入
5. ⏳ 测试人脸验证打卡
6. ⏳ 录制演示视频
