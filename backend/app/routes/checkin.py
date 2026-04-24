"""
打卡相关路由
处理打卡、获取打卡记录等请求
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date

from ..database import get_db
from ..models.user import User
from ..models.record import CheckInRecord
from .user import get_current_user

# 创建路由器
router = APIRouter()


# ========== 辅助函数 ==========

def get_address_from_coords(longitude: float, latitude: float, provided_address: str = None) -> str:
    """
    根据经纬度获取地址

    如果提供了地址且不是纯坐标格式，则直接使用
    如果没有提供地址或地址是纯坐标格式，则尝试逆地理编码
    """
    # 如果已经提供了有效地址（非纯坐标格式），直接使用
    if provided_address:
        # 检查是否是纯坐标格式（如 "31.2345, 121.2345"）
        coord_parts = provided_address.replace(',', ' ').split()
        if len(coord_parts) == 2:
            try:
                float(coord_parts[0].strip())
                float(coord_parts[1].strip())
                # 是纯坐标，需要逆地理编码
                pass
            except:
                # 不是纯坐标，是真实地址
                return provided_address
        else:
            # 不是纯坐标格式，应该是真实地址
            return provided_address

    # 尝试逆地理编码
    if longitude and latitude:
        # 优先获取简短地址（省市区）
        short_addr = get_short_address(latitude, longitude)
        if short_addr:
            return short_addr

        # 获取完整地址
        full_addr = reverse_geocode(latitude, longitude)
        if full_addr:
            return full_addr

        # 逆地理编码失败，返回坐标字符串
        return f"{latitude:.4f}, {longitude:.4f}"

    return provided_address or ""


# ========== Pydantic 模型 ==========

class CheckInRequest(BaseModel):
    """打卡请求"""
    check_type: str  # "in" 或 "out"
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    address: Optional[str] = None
    photo: Optional[str] = None
    remark: Optional[str] = None


class CheckInResponse(BaseModel):
    """打卡响应"""
    id: int
    user_id: int
    check_type: str
    check_time: datetime
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    address: Optional[str] = None
    photo: Optional[str] = None
    remark: Optional[str] = None

    class Config:
        from_attributes = True


class RecordListResponse(BaseModel):
    """打卡记录列表响应"""
    id: int
    check_type: str
    check_time: datetime
    address: Optional[str] = None

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    """统计响应"""
    total_days: int
    normal_days: int
    late_days: int
    early_leave_days: int


class DailyWorkHour(BaseModel):
    """每日工时"""
    day: int           # 日期（1-31）
    work_hours: float  # 工时（小时）


class WorkHoursResponse(BaseModel):
    """工时统计响应"""
    daily_hours: List[DailyWorkHour]  # 每日工时列表
    total_hours: float                 # 月总工时


# ========== API 路由 ==========

@router.post("/do", response_model=CheckInResponse)
def do_checkin(request: CheckInRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    打卡
    - 记录打卡时间、位置、照片等信息
    """
    # 检查今天是否已经打过同类卡
    today = date.today()
    existing = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        CheckInRecord.check_type == request.check_type,
        func.date(CheckInRecord.check_time) == today
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail=f"今天已经{'上班' if request.check_type == 'in' else '下班'}打卡了")

    # 获取真实地址（逆地理编码）
    real_address = get_address_from_coords(
        request.longitude,
        request.latitude,
        request.address
    )

    # 创建打卡记录
    record = CheckInRecord(
        user_id=current_user.id,
        check_type=request.check_type,
        check_time=datetime.now(),  # 使用本地时间
        longitude=request.longitude,
        latitude=request.latitude,
        address=real_address,
        photo=request.photo,
        remark=request.remark
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


@router.get("/today", response_model=List[CheckInResponse])
def get_today_records(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    获取今天的打卡记录
    """
    today = date.today()

    records = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        func.date(CheckInRecord.check_time) == today
    ).order_by(CheckInRecord.check_time).all()

    return records


@router.get("/month", response_model=List[RecordListResponse])
def get_month_records(
    year: int = Query(..., description="年份"),
    month: int = Query(..., description="月份"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定月份的打卡记录
    """
    # 构建日期范围
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    records = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        CheckInRecord.check_time >= start_date,
        CheckInRecord.check_time < end_date
    ).order_by(CheckInRecord.check_time.desc()).all()

    return records


@router.get("/stats", response_model=StatsResponse)
def get_stats(
    year: int = Query(..., description="年份"),
    month: int = Query(..., description="月份"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定月份的打卡统计
    - 出勤天数
    - 正常天数
    - 迟到天数
    - 早退天数
    """
    # 构建日期范围
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    # 获取该月所有打卡记录
    records = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        CheckInRecord.check_time >= start_date,
        CheckInRecord.check_time < end_date
    ).all()

    # 统计
    work_start_time = 9  # 上班时间 9:00
    work_end_time = 18   # 下班时间 18:00

    total_days = set()
    late_days = set()
    early_leave_days = set()
    normal_days = set()

    for record in records:
        day = record.check_time.date()
        total_days.add(day)

        if record.check_type == "in":
            # 上班打卡
            if record.check_time.hour >= work_start_time + 1:
                late_days.add(day)
            else:
                normal_days.add(day)
        elif record.check_type == "out":
            # 下班打卡
            if record.check_time.hour < work_end_time:
                early_leave_days.add(day)

    return StatsResponse(
        total_days=len(total_days),
        normal_days=len(normal_days),
        late_days=len(late_days),
        early_leave_days=len(early_leave_days)
    )


@router.get("/work-hours", response_model=WorkHoursResponse)
def get_work_hours(
    year: int = Query(..., description="年份"),
    month: int = Query(..., description="月份"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定月份的每日工时统计
    - 用于绘制工时柱状图
    """
    # 构建日期范围
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    # 获取该月所有打卡记录
    records = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        CheckInRecord.check_time >= start_date,
        CheckInRecord.check_time < end_date
    ).order_by(CheckInRecord.check_time).all()

    # 按日期分组，计算每天的工时
    day_records = {}  # {日期：{in: 时间，out: 时间}}

    for record in records:
        day = record.check_time.day  # 1-31
        if day not in day_records:
            day_records[day] = {}

        if record.check_type == "in":
            day_records[day]["in"] = record.check_time
        elif record.check_type == "out":
            day_records[day]["out"] = record.check_time

    # 计算每日工时
    daily_hours = []
    total_hours = 0.0

    for day, times in sorted(day_records.items()):
        if "in" in times and "out" in times:
            # 有上班和下班记录，计算工时
            in_time = times["in"]
            out_time = times["out"]
            # 差值转换为小时
            diff = (out_time - in_time).total_seconds() / 3600
            work_hours = round(diff, 1)  # 保留 1 位小数

            if work_hours > 0:  # 只统计正数工时
                daily_hours.append(DailyWorkHour(day=day, work_hours=work_hours))
                total_hours += work_hours

    return WorkHoursResponse(
        daily_hours=daily_hours,
        total_hours=round(total_hours, 1)
    )


@router.delete("/today")
def delete_today_records(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    删除今天的打卡记录（用于测试）
    """
    today = date.today()

    # 删除今天的所有打卡记录
    count = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        func.date(CheckInRecord.check_time) == today
    ).delete()

    db.commit()

    return {"message": f"已删除 {count} 条打卡记录"}


# ========== 人脸验证打卡 ==========

from ..services.baidu_face_service import (
    is_baidu_face_available,
    detect_face,
    verify_face
)
from ..services.helmet_service import detect_helmet, is_helmet_detection_available
from ..services.llm_service import get_safety_reminder
from ..services.location_service import reverse_geocode, is_amap_available, get_short_address
from ..models.violation import Violation
from PIL import Image
from io import BytesIO
import base64


class FaceCheckInRequest(BaseModel):
    """人脸验证打卡请求"""
    check_type: str  # "in" 或 "out"
    image: str  # Base64 编码的人脸照片
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    address: Optional[str] = None
    skip_helmet_check: bool = False  # 是否跳过安全帽检测（强制打卡）


class FaceCheckInResponse(BaseModel):
    """人脸验证打卡响应"""
    success: bool
    message: str
    record: Optional[CheckInResponse] = None
    helmet_detected: Optional[bool] = None  # 是否检测到安全帽
    has_helmet: Optional[bool] = None  # 是否佩戴安全帽
    ai_reminder: Optional[str] = None  # AI 提醒内容
    violation_recorded: bool = False  # 是否记录了违规


@router.post("/face-verify", response_model=FaceCheckInResponse)
def face_verify_checkin(request: FaceCheckInRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    人脸验证打卡
    1. 使用百度 AI 验证用户人脸
    2. 检测是否佩戴安全帽
    3. 验证通过后完成打卡（未戴安全帽会记录违规）
    """
    # 检查今天是否已经打过同类卡
    today = date.today()
    existing = db.query(CheckInRecord).filter(
        CheckInRecord.user_id == current_user.id,
        CheckInRecord.check_type == request.check_type,
        func.date(CheckInRecord.check_time) == today
    ).first()

    if existing:
        type_text = "上班" if request.check_type == "in" else "下班"
        return FaceCheckInResponse(
            success=False,
            message=f"今天已经{type_text}打卡了"
        )

    # 检查用户是否已录入人脸（百度 AI 的 face_token）
    if not current_user.face_registered or not current_user.face_encoding:
        return FaceCheckInResponse(
            success=False,
            message="请先录入人脸"
        )

    # 检查百度 AI 服务是否可用
    if not is_baidu_face_available():
        return FaceCheckInResponse(
            success=False,
            message="百度 AI 人脸验证服务暂时不可用，请联系管理员"
        )

    # 去除 Base64 前缀（如果有）
    image_base64 = request.image
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]

    # 使用百度 AI 进行 1:1 人脸验证
    verify_result = verify_face(image_base64, current_user.face_encoding)

    if not verify_result['success']:
        return FaceCheckInResponse(
            success=False,
            message=f"人脸检测失败：{verify_result.get('message', '未知错误')}"
        )

    if not verify_result['is_match']:
        return FaceCheckInResponse(
            success=False,
            message=f"人脸验证失败：{verify_result.get('message', '非本人')}"
        )

    # 人脸验证通过，解码图片用于安全帽检测
    try:
        image_bytes = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_bytes))
        image_np = image.convert('RGB')
    except Exception as e:
        return FaceCheckInResponse(
            success=False,
            message=f"图片解码失败：{str(e)}"
        )

    # 安全帽检测
    helmet_result = None
    has_helmet = None
    ai_reminder = None
    violation_recorded = False

    if not request.skip_helmet_check and is_helmet_detection_available():
        # 检测安全帽
        helmet_result = detect_helmet(image_np)
        has_helmet = helmet_result.get("has_helmet")
        has_person = helmet_result.get("has_person", False)

        # 如果没有检测到人，拒绝打卡
        if has_person is False:
            return FaceCheckInResponse(
                success=False,
                message="未检测到人员，无法打卡！请确保人脸正对摄像头。",
                helmet_detected=False,
                has_helmet=None
            )

        # 如果未佩戴安全帽，记录违规并获取 AI 提醒
        if has_helmet is False:
            # 获取 AI 安全提醒
            ai_reminder = get_safety_reminder("no_helmet")

            # 记录违规
            violation = Violation(
                user_id=current_user.id,
                violation_type="no_helmet",
                description="打卡时未佩戴安全帽",
                image=image_base64[:100] if image_base64 else None,
                ai_reminder=ai_reminder,
                status="pending"
            )
            db.add(violation)
            db.commit()
            violation_recorded = True

            # 拒绝打卡
            return FaceCheckInResponse(
                success=False,
                message="未佩戴安全帽，无法打卡！请先佩戴安全帽。",
                helmet_detected=has_person,
                has_helmet=has_helmet,
                ai_reminder=ai_reminder,
                violation_recorded=violation_recorded
            )

    # 创建打卡记录
    # 获取真实地址（逆地理编码）
    real_address = get_address_from_coords(
        request.longitude,
        request.latitude,
        request.address
    )

    record = CheckInRecord(
        user_id=current_user.id,
        check_type=request.check_type,
        check_time=datetime.now(),
        longitude=request.longitude,
        latitude=request.latitude,
        address=real_address,
        photo="face_verified_baidu"
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    # 构建返回消息
    type_text = "上班" if request.check_type == "in" else "下班"
    message = f"{type_text}打卡成功"

    if has_helmet is False:
        message += "（未佩戴安全帽，已记录违规）"
    elif has_helmet is True:
        message += "（已佩戴安全帽）"

    return FaceCheckInResponse(
        success=True,
        message=message,
        record=record,
        helmet_detected=helmet_result.get("has_person") if helmet_result else None,
        has_helmet=has_helmet,
        ai_reminder=ai_reminder,
        violation_recorded=violation_recorded
    )