"""
用户相关路由
处理登录、注册、获取用户信息等请求
"""

import os
from fastapi import APIRouter, Depends, HTTPException, Header, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import bcrypt
from datetime import datetime, timedelta
from jose import jwt

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    load_dotenv(env_path)
except ImportError:
    pass

from ..database import get_db
from ..models.user import User
from ..models.settings import UserSettings

# 创建路由器
router = APIRouter()

# JWT 配置（优先从环境变量读取）
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-here-keep-it-safe')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24


# ========== Pydantic 模型 (请求/响应数据验证) ==========

class RegisterRequest(BaseModel):
    """注册请求"""
    phone: str
    password: str
    name: Optional[str] = None
    employee_id: Optional[str] = None
    project_name: Optional[str] = None


class LoginRequest(BaseModel):
    """登录请求"""
    phone: str
    password: str


class UserResponse(BaseModel):
    """用户信息响应"""
    id: int
    phone: str
    name: Optional[str] = None
    employee_id: Optional[str] = None
    project_name: Optional[str] = None
    avatar: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2 语法，允许从ORM模型转换


class LoginResponse(BaseModel):
    """登录响应"""
    token: str
    user: UserResponse


class UpdateUserRequest(BaseModel):
    """更新用户信息请求"""
    name: Optional[str] = None
    employee_id: Optional[str] = None
    project_name: Optional[str] = None
    avatar: Optional[str] = None


# ========== 工具函数 ==========

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)


def get_password_hash(password: str) -> str:
    """加密密码"""
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def create_access_token(user_id: int) -> str:
    """创建JWT令牌"""
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode = {"user_id": user_id, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """获取当前登录用户"""
    authorization = request.headers.get("authorization")
    print(f"[DEBUG] get_current_user called, authorization={authorization}")
    if not authorization:
        raise HTTPException(status_code=401, detail="未登录")

    # 解析 Bearer token
    try:
        if authorization.startswith('Bearer '):
            token = authorization[7:]
        else:
            token = authorization

        # 解析JWT token获取user_id
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="无效的token")

        # 根据user_id查询用户
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=401, detail="用户不存在")

        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="token已过期")
    except jwt.JWTClaimsError:
        raise HTTPException(status_code=401, detail="无效的token")
    except Exception:
        raise HTTPException(status_code=401, detail="未登录")


# ========== API 路由 ==========

@router.post("/register", response_model=UserResponse)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """
    用户注册
    - 检查手机号是否已存在
    - 加密密码
    - 创建用户
    """
    # 检查手机号是否已存在
    existing_user = db.query(User).filter(User.phone == request.phone).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="该手机号已注册")

    # 创建新用户
    hashed_password = get_password_hash(request.password)
    new_user = User(
        phone=request.phone,
        password=hashed_password,
        name=request.name,
        employee_id=request.employee_id,
        project_name=request.project_name
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录
    - 验证手机号和密码
    - 返回JWT令牌和用户信息
    """
    # 查找用户
    user = db.query(User).filter(User.phone == request.phone).first()
    if not user:
        raise HTTPException(status_code=401, detail="手机号未注册")

    # 验证密码
    if not verify_password(request.password, user.password):
        raise HTTPException(status_code=401, detail="密码错误")

    # 创建token
    token = create_access_token(user.id)

    return LoginResponse(token=token, user=user)


@router.get("/info", response_model=UserResponse)
def get_user_info(current_user: User = Depends(get_current_user)):
    """
    获取当前用户信息
    """
    return current_user


@router.put("/update", response_model=UserResponse)
def update_user_info(
    request: UpdateUserRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新用户信息
    """
    user = current_user

    if request.name is not None:
        user.name = request.name
    if request.employee_id is not None:
        user.employee_id = request.employee_id
    if request.project_name is not None:
        user.project_name = request.project_name
    if request.avatar is not None:
        user.avatar = request.avatar

    db.commit()
    db.refresh(user)
    return user


# ========== 人脸识别相关 ==========

from ..services.baidu_face_service import (
    is_baidu_face_available,
    detect_face,
    register_face,
    delete_face
)


class FaceRegisterRequest(BaseModel):
    """人脸录入请求"""
    image: str  # Base64 编码的图片


class FaceRegisterResponse(BaseModel):
    """人脸录入响应"""
    success: bool
    message: str


@router.post("/register-face", response_model=FaceRegisterResponse)
def register_face_route(request: FaceRegisterRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    人脸录入
    - 接收 Base64 编码的人脸照片
    - 调用百度 AI 注册人脸
    - 存储 face_token 到用户表
    """
    user = current_user

    # 检查百度 AI 服务是否可用
    if not is_baidu_face_available():
        raise HTTPException(
            status_code=503,
            detail="百度 AI 服务暂时不可用，请联系管理员"
        )

    # 去除 Base64 前缀（如果有）
    image_base64 = request.image
    print(f"原始 image 长度：{len(image_base64)}")  # 调试日志
    print(f"原始 image 前 100 字符：{image_base64[:100]}")  # 调试日志

    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]

    print(f"处理后 image 长度：{len(image_base64)}")  # 调试日志
    print(f"处理后 image 前 50 字符：{image_base64[:50]}")  # 调试日志

    # 先检测是否有人脸
    detect_result = detect_face(image_base64)
    print(f"人脸检测结果：{detect_result}")  # 打印日志
    if not detect_result['success'] or detect_result['face_count'] == 0:
        raise HTTPException(
            status_code=400,
            detail=f"未检测到人脸：{detect_result.get('message', '请确保面部清晰可见')}"
        )

    if detect_result['face_count'] > 1:
        raise HTTPException(
            status_code=400,
            detail="检测到多张人脸，请确保照片中只有一个人"
        )

    # 使用手机号作为用户 ID（百度人脸库需要唯一标识）
    user_id = f"user_{user.id}_{user.phone}"

    # 如果用户已经注册过人脸，先删除旧人脸（支持重复录入）
    if user.face_registered and user.face_encoding:
        delete_face(user_id)

    # 调用百度 AI 注册人脸
    register_result = register_face(user_id, image_base64)

    if not register_result['success']:
        raise HTTPException(
            status_code=400,
            detail=f"人脸注册失败：{register_result.get('message', '未知错误')}"
        )

    # 存储 face_token 到数据库
    user.face_encoding = register_result['face_token']
    user.face_registered = True
    db.commit()

    return FaceRegisterResponse(success=True, message="人脸录入成功")


@router.get("/face-status")
def get_face_status(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    获取人脸录入状态
    """
    return {
        "face_registered": current_user.face_registered or False,
        "baidu_face_available": is_baidu_face_available()
    }


# ========== 头像上传相关 ==========

class AvatarUploadRequest(BaseModel):
    """头像上传请求"""
    avatar: str  # Base64 编码的图片


class AvatarUploadResponse(BaseModel):
    """头像上传响应"""
    success: bool
    message: str
    avatar: str  # 头像URL或Base64


@router.post("/avatar", response_model=AvatarUploadResponse)
def upload_avatar(request: AvatarUploadRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    上传用户头像
    - 接收 Base64 编码的头像图片
    - 存储到用户表
    """
    user = current_user

    # 去除 Base64 前缀（如果有）
    avatar_data = request.avatar
    if ',' in avatar_data:
        avatar_data = avatar_data.split(',')[1]

    # 保存头像（这里直接存储Base64，实际生产环境可考虑存储文件）
    user.avatar = f"data:image/jpeg;base64,{avatar_data}"
    db.commit()

    return AvatarUploadResponse(
        success=True,
        message="头像上传成功",
        avatar=user.avatar
    )


# ========== 用户设置相关 ==========

class SettingsResponse(BaseModel):
    """用户设置响应"""
    checkinReminderMinutes: int = 15
    aiReminder: bool = True
    emergencyContactName: Optional[str] = None
    emergencyContactPhone: Optional[str] = None


class SettingsUpdateRequest(BaseModel):
    """更新设置请求"""
    checkinReminderMinutes: Optional[int] = None
    aiReminder: Optional[bool] = None
    emergencyContactName: Optional[str] = None
    emergencyContactPhone: Optional[str] = None


def get_or_create_settings(user_id: int, db: Session) -> UserSettings:
    """获取或创建设置记录"""
    settings = db.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    if not settings:
        settings = UserSettings(user_id=user_id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.get("/settings", response_model=SettingsResponse)
def get_settings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    获取当前用户设置
    """
    settings = get_or_create_settings(current_user.id, db)

    return SettingsResponse(
        checkinReminderMinutes=settings.checkin_reminder_minutes,
        aiReminder=settings.ai_reminder,
        emergencyContactName=settings.emergency_contact_name,
        emergencyContactPhone=settings.emergency_contact_phone
    )


@router.put("/settings", response_model=SettingsResponse)
def update_settings(settings_data: SettingsUpdateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    更新用户设置
    """
    settings = get_or_create_settings(current_user.id, db)

    # 更新设置的字段
    if settings_data.checkinReminderMinutes is not None:
        settings.checkin_reminder_minutes = settings_data.checkinReminderMinutes
    if settings_data.aiReminder is not None:
        settings.ai_reminder = settings_data.aiReminder
    if settings_data.emergencyContactName is not None:
        settings.emergency_contact_name = settings_data.emergencyContactName
    if settings_data.emergencyContactPhone is not None:
        settings.emergency_contact_phone = settings_data.emergencyContactPhone

    db.commit()
    db.refresh(settings)

    return SettingsResponse(
        checkinReminderMinutes=settings.checkin_reminder_minutes,
        aiReminder=settings.ai_reminder,
        emergencyContactName=settings.emergency_contact_name,
        emergencyContactPhone=settings.emergency_contact_phone
    )


# ========== App 相关 ==========

class AppVersionResponse(BaseModel):
    """App版本响应"""
    version: str = "1.0.0"
    updateUrl: str = ""
    forceUpdate: bool = False


@router.get("/version", response_model=AppVersionResponse)
def get_app_version():
    """
    获取最新App版本信息
    """
    return AppVersionResponse(
        version="1.0.0",
        updateUrl="",
        forceUpdate=False
    )