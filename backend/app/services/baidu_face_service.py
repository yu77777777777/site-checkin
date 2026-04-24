"""
百度人脸识别服务 - 简化版
直接使用 HTTP API 调用，不依赖 baidu-aip SDK

文档：https://cloud.baidu.com/doc/FACE/index.html

配置说明：
- 方式1：设置环境变量 BAIDU_API_KEY 和 BAIDU_SECRET_KEY
- 方式2：在 .env 文件中配置 BAIDU_API_KEY 和 BAIDU_SECRET_KEY
- 方式3：使用下方硬编码的默认值（仅供测试）
"""

import base64
import requests
from typing import Dict, Any
import time
import os

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    load_dotenv(env_path)
except ImportError:
    pass

# ============ 百度 AI 配置 ============
# 优先从环境变量读取，其次使用默认值
BAIDU_CONFIG = {
    'api_key': os.environ.get('BAIDU_API_KEY', 'gZMckn3TSnrrxU7k4PrGw9OW'),
    'secret_key': os.environ.get('BAIDU_SECRET_KEY', 'kKelwEH46MJSBFtav7t3hIpSqCzrgmJZ')
}

# 人脸匹配阈值（0-100）
MATCH_THRESHOLD = 80

# API 请求超时时间（秒）
REQUEST_TIMEOUT = 30

# Access Token 缓存
_access_token = None
_token_expires_at = 0


def get_access_token() -> str:
    """获取百度 API Access Token（带缓存，有效期 29 天）"""
    global _access_token, _token_expires_at

    current_time = time.time()
    if _access_token and current_time < _token_expires_at:
        return _access_token

    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {
        'grant_type': 'client_credentials',
        'client_id': BAIDU_CONFIG['api_key'],
        'client_secret': BAIDU_CONFIG['secret_key']
    }

    response = requests.post(url, params=params)
    result = response.json()

    if 'access_token' not in result:
        raise Exception(f"获取 access_token 失败：{result}")

    _access_token = result['access_token']
    _token_expires_at = current_time + (29 * 24 * 60 * 60)

    return _access_token


def is_baidu_face_available() -> bool:
    """检查百度人脸识别服务是否可用"""
    try:
        get_access_token()
        return True
    except Exception:
        return False


def clean_base64(image_base64: str) -> str:
    """清理 Base64 字符串：移除前缀、换行符、空格等"""
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    image_base64 = image_base64.replace('\n', '').replace('\r', '').replace(' ', '')
    return image_base64


def validate_base64(image_base64: str) -> bool:
    """验证 Base64 格式是否正确"""
    try:
        base64.b64decode(image_base64[:1000])
        return True
    except Exception:
        return False


def image_to_base64(image_bytes: bytes) -> str:
    """将图片二进制转换为 Base64"""
    return base64.b64encode(image_bytes).decode('utf-8')


def detect_face(image_base64: str) -> Dict[str, Any]:
    """
    检测图片中是否有人脸

    Args:
        image_base64: Base64 编码的图片（可包含前缀）

    Returns:
        {'success': bool, 'face_count': int, 'message': str}
    """
    try:
        # 清理和验证 Base64
        image_base64 = clean_base64(image_base64)
        if not validate_base64(image_base64):
            return {'success': False, 'face_count': 0, 'message': '图片格式错误'}

        # 获取 Token
        token = get_access_token()

        # 调用 API
        url = f"https://aip.baidubce.com/rest/2.0/face/v3/detect?access_token={token}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            'image': image_base64,
            'image_type': 'BASE64',
            'face_field': 'quality',
            'max_face_num': 10,
            'face_type': 'LIVE'
        }

        response = requests.post(url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_msg = result.get('error_msg', '未知错误')
            if result.get('error_code') == 222203:
                return {'success': False, 'face_count': 0, 'message': '未检测到人脸'}
            return {'success': False, 'face_count': 0, 'message': f'API 错误：{error_msg}'}

        face_count = result.get('result', {}).get('face_num', 0)
        if face_count == 0:
            return {'success': True, 'face_count': 0, 'message': '未检测到人脸'}
        return {'success': True, 'face_count': face_count, 'message': f'检测到{face_count}张人脸'}

    except Exception as e:
        print(f"人脸检测失败：{e}")
        return {'success': False, 'face_count': 0, 'message': f'检测失败：{str(e)}'}


def verify_face(image_base64: str, face_token: str) -> Dict[str, Any]:
    """
    1:1 人脸验证 - 验证当前人脸是否属于指定用户

    Args:
        image_base64: 当前拍摄的照片（Base64，可包含前缀）
        face_token: 用户预存的人脸 token（从百度 API 获取）

    Returns:
        {'success': bool, 'is_match': bool, 'score': float, 'message': str}
    """
    try:
        # 清理和验证 Base64
        image_base64 = clean_base64(image_base64)
        if not validate_base64(image_base64):
            return {'success': False, 'is_match': False, 'score': 0, 'message': '图片格式错误'}

        # 获取 Token
        token = get_access_token()

        # 调用 API
        match_url = f"https://aip.baidubce.com/rest/2.0/face/v3/match?access_token={token}"
        headers = {'Content-Type': 'application/json'}

        # 注意：FACE_TOKEN 类型直接传原始 face_token 字符串，不需要 Base64 编码
        payload = [
            {'image': image_base64, 'image_type': 'BASE64'},
            {'image': face_token, 'image_type': 'FACE_TOKEN'}
        ]

        response = requests.post(match_url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_msg = result.get('error_msg', '未知错误')
            return {'success': False, 'is_match': False, 'score': 0, 'message': f'API 错误：{error_msg}'}

        score = result.get('result', {}).get('score', 0)
        is_match = score >= MATCH_THRESHOLD

        return {
            'success': True,
            'is_match': is_match,
            'score': score,
            'message': f'验证{"通过" if is_match else "失败"}，相似度：{score:.1f}分'
        }

    except Exception as e:
        print(f"人脸验证失败：{e}")
        return {'success': False, 'is_match': False, 'score': 0, 'message': f'验证失败：{str(e)}'}


def register_face(user_id: str, image_base64: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    注册用户人脸到人脸库

    Args:
        user_id: 用户唯一标识
        image_base64: Base64 编码的图片（可包含前缀）
        group_id: 用户组 ID

    Returns:
        {'success': bool, 'face_token': str, 'message': str}
    """
    try:
        # 清理和验证 Base64
        image_base64 = clean_base64(image_base64)
        if not validate_base64(image_base64):
            return {'success': False, 'face_token': '', 'message': '图片格式错误'}

        # 获取 Token
        token = get_access_token()

        # 调用 API
        url = f"https://aip.baidubce.com/rest/2.0/face/v3/faceset/user/add?access_token={token}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            'image': image_base64,
            'image_type': 'BASE64',
            'group_id': group_id,
            'user_id': user_id,
            'quality_control': 'NORMAL',
            'liveness_control': 'NORMAL'
        }

        print(f"注册人脸请求 payload: group_id={group_id}, user_id={user_id}")  # 调试
        response = requests.post(url, headers=headers, json=payload)
        result = response.json()

        print(f"百度人脸注册 API 返回：{result}")  # 调试日志

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code')
            error_msg = result.get('error_msg', '未知错误')
            if error_code == 222203:
                return {'success': False, 'face_token': '', 'message': '未检测到人脸'}
            elif error_code == 222218:
                return {'success': False, 'face_token': '', 'message': '图片质量过低'}
            elif error_code == 223107:
                return {'success': False, 'face_token': '', 'message': '该用户已注册'}
            else:
                return {'success': False, 'face_token': '', 'message': f'API 错误：{error_msg}'}

        face_token = result.get('result', {}).get('face_token', '')
        return {'success': True, 'face_token': face_token, 'message': '注册成功'}

    except Exception as e:
        print(f"人脸注册失败：{e}")
        return {'success': False, 'face_token': '', 'message': f'注册失败：{str(e)}'}


def delete_face(user_id: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    删除用户人脸

    Args:
        user_id: 用户唯一标识（注册时使用的 user_id）
        group_id: 用户组 ID

    Returns:
        {'success': bool, 'message': str}
    """
    try:
        # 获取 Token
        token = get_access_token()

        # 调用 API
        url = f"https://aip.baidubce.com/rest/2.0/face/v3/faceset/user/delete?access_token={token}"
        headers = {'Content-Type': 'application/json'}
        payload = {
            'group_id': group_id,
            'user_id': user_id
        }

        response = requests.post(url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code')
            error_msg = result.get('error_msg', '未知错误')
            # 216017 表示用户不存在（没有注册过人脸），这不算错误
            if error_code == 216017:
                return {'success': True, 'message': '该用户无人脸可删除'}
            return {'success': False, 'message': f'删除失败：{error_msg}'}

        return {'success': True, 'message': '删除成功'}

    except Exception as e:
        print(f"人脸删除失败：{e}")
        return {'success': False, 'message': f'删除失败：{str(e)}'}