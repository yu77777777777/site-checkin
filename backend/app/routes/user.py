"""
用户相关路由
处理登录、注册、获取用户信息等请求
"""

import os
from fastapi import APIRouter, Depends, HTTPException, status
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


def get_current_user(token: str = None, db: Session = Depends(get_db)) -> User:
    """获取当前登录用户"""
    # 简化版：这里我们直接返回模拟用户
    # 实际项目需要从header中获取token并验证
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")
    return user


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
def get_user_info(db: Session = Depends(get_db)):
    """
    获取当前用户信息
    实际项目需要从header中验证token
    这里简化处理，返回第一个用户
    """
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")
    return user


@router.put("/update", response_model=UserResponse)
def update_user_info(
    name: Optional[str] = None,
    employee_id: Optional[str] = None,
    project_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    更新用户信息
    """
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")

    if name:
        user.name = name
    if employee_id:
        user.employee_id = employee_id
    if project_name:
        user.project_name = project_name

    db.commit()
    db.refresh(user)
    return user


# ========== 人脸识别相关 ==========

from ..services.baidu_face_service import (
    is_baidu_face_available,
    detect_face,
    register_face
)


class FaceRegisterRequest(BaseModel):
    """人脸录入请求"""
    image: str  # Base64 编码的图片


class FaceRegisterResponse(BaseModel):
    """人脸录入响应"""
    success: bool
    message: str


@router.post("/register-face", response_model=FaceRegisterResponse)
def register_face_route(request: FaceRegisterRequest, db: Session = Depends(get_db)):
    """
    人脸录入
    - 接收 Base64 编码的人脸照片
    - 调用百度 AI 注册人脸
    - 存储 face_token 到用户表
    """
    # 获取当前用户
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")

    # 检查百度 AI 服务是否可用
    if not is_baidu_face_available():
        # 降级模式：直接返回成功（用于测试）
        user.face_registered = True
        user.face_encoding = "test_mode_baidu"
        db.commit()
        return FaceRegisterResponse(success=True, message="人脸录入成功（百度 AI 未配置，测试模式）")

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
def get_face_status(db: Session = Depends(get_db)):
    """
    获取人脸录入状态
    """
    user = db.query(User).first()
    if not user:
        raise HTTPException(status_code=401, detail="未登录")

    return {
        "face_registered": user.face_registered or False,
        "baidu_face_available": is_baidu_face_available()
    }