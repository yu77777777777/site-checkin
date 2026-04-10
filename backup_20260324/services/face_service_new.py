"""
百度人脸识别服务 - 简化版
直接使用 HTTP API 调用，不依赖 baidu-aip SDK
"""

import base64
import requests
from typing import Dict, Any

# ============ 百度 AI 配置 ============
# 在百度智能云控制台获取：https://console.bce.baidu.com/ai/
BAIDU_CONFIG = {
    'api_key': 'gZMckn3TSnrrxU7k4PrGw9OW',
    'secret_key': 'kKelwEH46MJSBFtav7t3hIpSqCzrgmJZ'
}

# 人脸匹配阈值（0-100）
MATCH_THRESHOLD = 80

# Access Token 缓存
_access_token = None
_token_expires_at = 0


def get_access_token() -> str:
    """获取百度 API Access Token（带缓存）"""
    global _access_token, _token_expires_at

    import time
    current_time = time.time()

    # Token 有效期 29 天，提前 1 天刷新
    if _access_token and current_time < _token_expires_at:
        return _access_token

    # 获取新 Token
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
    # 有效期 29 天（秒）
    _token_expires_at = current_time + (29 * 24 * 60 * 60)

    return _access_token


def clean_base64(image_base64: str) -> str:
    """清理 Base64 字符串：移除前缀、换行符、空格等"""
    # 移除 data:image 前缀
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]

    # 移除空白字符
    image_base64 = image_base64.replace('\n', '').replace('\r', '').replace(' ', '')

    return image_base64


def validate_base64(image_base64: str) -> bool:
    """验证 Base64 格式是否正确"""
    try:
        # 只验证前 1000 个字符
        base64.b64decode(image_base64[:1000])
        return True
    except Exception:
        return False


def detect_face(image_base64: str) -> Dict[str, Any]:
    """
    检测图片中是否有人脸

    Args:
        image_base64: Base64 编码的图片（可包含前缀）

    Returns:
        {
            'success': bool,
            'face_count': int,
            'message': str
        }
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

        # 检查错误
        if result.get('error_code', 0) != 0:
            error_msg = result.get('error_msg', '未知错误')
            if result.get('error_code') == 222203:
                return {'success': False, 'face_count': 0, 'message': '未检测到人脸'}
            return {'success': False, 'face_count': 0, 'message': f'API 错误：{error_msg}'}

        # 获取人脸数量
        face_count = result.get('result', {}).get('face_num', 0)

        if face_count == 0:
            return {'success': True, 'face_count': 0, 'message': '未检测到人脸'}

        return {'success': True, 'face_count': face_count, 'message': f'检测到{face_count}张人脸'}

    except Exception as e:
        return {'success': False, 'face_count': 0, 'message': f'检测失败：{str(e)}'}


def register_face(user_id: str, image_base64: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    注册人脸到百度人脸库

    Args:
        user_id: 用户唯一标识
        image_base64: Base64 编码的图片
        group_id: 用户组 ID

    Returns:
        {
            'success': bool,
            'face_token': str,
            'message': str
        }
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

        response = requests.post(url, headers=headers, json=payload)
        result = response.json()

        # 检查错误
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
        return {'success': False, 'face_token': '', 'message': f'注册失败：{str(e)}'}


def verify_face(image_base64: str, face_token: str) -> Dict[str, Any]:
    """
    1:1 人脸验证

    Args:
        image_base64: Base64 编码的当前照片
        face_token: 用户预存的人脸 token

    Returns:
        {
            'success': bool,
            'is_match': bool,
            'score': float,
            'message': str
        }
    """
    try:
        # 清理和验证 Base64
        image_base64 = clean_base64(image_base64)

        if not validate_base64(image_base64):
            return {'success': False, 'is_match': False, 'score': 0, 'message': '图片格式错误'}

        # 获取 Token
        token = get_access_token()

        # 调用 API（人脸比对）
        url = f"https://aip.baidubce.com/rest/2.0/face/v3/match?access_token={token}"
        headers = {'Content-Type': 'application/json'}

        # 注意：face_token 需要使用 BASE64 编码
        import base64 as b64
        face_token_encoded = b64.b64encode(face_token.encode()).decode()

        payload = [
            {
                'image': image_base64,
                'image_type': 'BASE64'
            },
            {
                'image': face_token_encoded,
                'image_type': 'FACE_TOKEN'
            }
        ]

        response = requests.post(url, headers=headers, json=payload)
        result = response.json()

        # 检查错误
        if result.get('error_code', 0) != 0:
            error_msg = result.get('error_msg', '未知错误')
            return {'success': False, 'is_match': False, 'score': 0, 'message': f'API 错误：{error_msg}'}

        # 获取相似度分数
        score = result.get('result', {}).get('score', 0)
        is_match = score >= MATCH_THRESHOLD

        return {
            'success': True,
            'is_match': is_match,
            'score': score,
            'message': f'验证{"通过" if is_match else "失败"}，相似度：{score:.1f}分'
        }

    except Exception as e:
        return {'success': False, 'is_match': False, 'score': 0, 'message': f'验证失败：{str(e)}'}


def is_service_available() -> bool:
    """检查服务是否可用"""
    try:
        get_access_token()
        return True
    except Exception:
        return False
