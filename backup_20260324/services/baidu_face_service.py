"""
百度人脸识别服务
使用百度 AI 开放平台的人脸识别 API

文档：https://cloud.baidu.com/doc/FACE/index.html
免费额度：50,000 次/月

使用前需要：
1. 注册百度账号：https://cloud.baidu.com/
2. 创建人脸应用，获取 APP_ID、API_KEY、SECRET_KEY
3. 将配置填入下方的 BAIDU_FACE_CONFIG
"""

import base64
import json
from typing import Optional, Dict, Any
from aip import AipFace

# ============ 百度人脸识别配置 ============
# 请在百度智能云控制台获取这些值
# 控制台地址：https://console.bce.baidu.com/ai/

BAIDU_FACE_CONFIG = {
    'appId': '122531485',
    'apiKey': 'gZMckn3TSnrrxU7k4PrGw9OW',
    'secretKey': 'kKelwEH46MJSBFtav7t3hIpSqCzrgmJZ'
}

# 人脸比对阈值（百度 API 返回的是相似度，建议阈值 80-90 分）
FACE_MATCH_THRESHOLD = 80


def _get_client() -> Optional[AipFace]:
    """创建百度 AI 客户端"""
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        print("警告：百度人脸识别配置未设置，请在 baidu_face_service.py 中配置")
        return None

    try:
        client = AipFace(
            BAIDU_FACE_CONFIG['appId'],
            BAIDU_FACE_CONFIG['apiKey'],
            BAIDU_FACE_CONFIG['secretKey']
        )
        return client
    except Exception as e:
        print(f"创建百度 AI 客户端失败：{e}")
        return None


def is_baidu_face_available() -> bool:
    """检查百度人脸识别服务是否可用"""
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return False

    # 配置正确就认为可用（实际调用时会验证）
    return True


def image_to_base64(image_bytes: bytes) -> str:
    """将图片二进制转换为 Base64"""
    return base64.b64encode(image_bytes).decode('utf-8')


def detect_face(image_base64: str) -> Dict[str, Any]:
    """
    检测图片中是否有人脸
    使用 HTTP API 直接调用

    Args:
        image_base64: Base64 编码的图片（不含前缀）

    Returns:
        {
            'success': bool,
            'face_count': int,  # 检测到的人脸数量
            'message': str
        }
    """
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return {'success': False, 'face_count': 0, 'message': '百度 AI 服务未配置'}

    try:
        import requests
        import base64

        # 清理 Base64 字符串：移除换行符、空格等
        image_base64 = image_base64.replace('\n', '').replace('\r', '').replace(' ', '')

        # 验证 Base64 格式是否正确
        try:
            # 尝试解码验证格式
            base64.b64decode(image_base64[:1000])  # 只解码前 1000 个字符验证
        except Exception as e:
            print(f"Base64 格式验证失败：{e}")
            return {'success': False, 'face_count': 0, 'message': f'Base64 格式错误：{str(e)}'}

        print(f"发送人脸检测请求，图片长度：{len(image_base64)}")  # 调试日志

        # 获取 access token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        token_params = {
            'grant_type': 'client_credentials',
            'client_id': BAIDU_FACE_CONFIG['apiKey'],
            'client_secret': BAIDU_FACE_CONFIG['secretKey']
        }
        token_response = requests.post(token_url, params=token_params)
        token_data = token_response.json()
        access_token = token_data.get('access_token')

        if not access_token:
            return {'success': False, 'face_count': 0, 'message': '获取 access token 失败'}

        # 调用人脸检测 API
        detect_url = f"https://aip.baidubce.com/rest/2.0/face/v3/detect?access_token={access_token}"

        headers = {
            'Content-Type': 'application/json'
        }

        payload = {
            'image': image_base64,
            'image_type': 'BASE64',
            'face_field': 'age,beauty,expression,faceshape,gender,glasses,landmark,quality,facetype',
            'max_face_num': 10,
            'face_type': 'LIVE'
        }

        print(f"POST {detect_url}")  # 调试日志
        response = requests.post(detect_url, headers=headers, json=payload)
        print(f"API 响应状态码：{response.status_code}")  # 调试日志

        result = response.json()
        print(f"API 响应：{result}")  # 调试日志

        if 'error_code' in result and result['error_code'] != 0:
            error_code = result['error_code']
            error_msg = result.get('error_msg', '未知错误')

            # 常见错误码处理
            if error_code == 222203:
                return {'success': False, 'face_count': 0, 'message': '图片中未检测到人脸'}
            elif error_code == 222204:
                return {'success': False, 'face_count': 0, 'message': '图片中人脸数量过多'}
            else:
                return {'success': False, 'face_count': 0, 'message': f'API 错误：{error_msg}'}

        # API 调用成功，检查是否有人脸
        face_count = result.get('result', {}).get('face_num', 0)
        if face_count == 0:
            return {'success': True, 'face_count': 0, 'message': '图片中未检测到人脸，请确保正对摄像头'}
        return {
            'success': True,
            'face_count': face_count,
            'message': f'检测到{face_count}张人脸'
        }

    except Exception as e:
        print(f"人脸检测失败：{e}")
        return {'success': False, 'face_count': 0, 'message': f'检测失败：{str(e)}'}


def verify_face(image_base64: str, face_token: str) -> Dict[str, Any]:
    """
    1:1 人脸验证 - 验证当前人脸是否属于指定用户
    使用 HTTP API 直接调用

    Args:
        image_base64: 当前拍摄的照片（Base64，不含前缀）
        face_token: 用户预存的人脸 token（从百度 API 获取）

    Returns:
        {
            'success': bool,
            'is_match': bool,  # 是否匹配
            'score': float,    # 相似度分数 (0-100)
            'message': str
        }
    """
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return {'success': False, 'is_match': False, 'score': 0, 'message': '百度 AI 服务未配置'}

    try:
        import requests
        import base64

        # 获取 access token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        token_params = {
            'grant_type': 'client_credentials',
            'client_id': BAIDU_FACE_CONFIG['apiKey'],
            'client_secret': BAIDU_FACE_CONFIG['secretKey']
        }
        token_response = requests.post(token_url, params=token_params)
        access_token = token_response.json().get('access_token')

        if not access_token:
            return {'success': False, 'is_match': False, 'score': 0, 'message': '获取 access token 失败'}

        # 调用人脸比对 API
        match_url = f"https://aip.baidubce.com/rest/2.0/face/v3/match?access_token={access_token}"

        headers = {
            'Content-Type': 'application/json'
        }

        # 将 face_token 进行 Base64 编码（API 要求）
        face_token_encoded = base64.b64encode(face_token.encode()).decode()

        # 构建图片数组：第一张是当前照片（BASE64），第二张是人脸 token（FACE_TOKEN）
        payload = [
            {'image': image_base64, 'image_type': 'BASE64'},
            {'image': face_token_encoded, 'image_type': 'FACE_TOKEN'}
        ]

        response = requests.post(match_url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code', 0)
            error_msg = result.get('error_msg', '未知错误')

            if error_code == 222203:
                return {'success': False, 'is_match': False, 'score': 0, 'message': '未检测到人脸'}
            elif error_code == 222218:
                return {'success': False, 'is_match': False, 'score': 0, 'message': '图片质量过低'}
            else:
                return {'success': False, 'is_match': False, 'score': 0, 'message': f'API 错误：{error_msg}'}

        # 解析结果
        face_info = result.get('result', {})
        score = face_info.get('score', 0)  # 相似度分数 (0-100)
        is_match = score >= FACE_MATCH_THRESHOLD

        return {
            'success': True,
            'is_match': is_match,
            'score': score,
            'message': f'验证{"通过" if is_match else "失败"}，相似度：{score:.1f}分'
        }

    except Exception as e:
        print(f"人脸验证失败：{e}")
        return {'success': False, 'is_match': False, 'score': 0, 'message': f'验证失败：{str(e)}'}


def search_face(image_base64: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    1:N 人脸识别 - 在人脸库中搜索最相似的人
    使用 HTTP API 直接调用

    Args:
        image_base64: 当前拍摄的照片（Base64，不含前缀）
        group_id: 用户组 ID

    Returns:
        {
            'success': bool,
            'user_id': str,      # 匹配的用户 ID
            'score': float,      # 相似度分数
            'message': str
        }
    """
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return {'success': False, 'user_id': '', 'score': 0, 'message': '百度 AI 服务未配置'}

    try:
        import requests

        # 获取 access token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        token_params = {
            'grant_type': 'client_credentials',
            'client_id': BAIDU_FACE_CONFIG['apiKey'],
            'client_secret': BAIDU_FACE_CONFIG['secretKey']
        }
        token_response = requests.post(token_url, params=token_params)
        token_data = token_response.json()
        access_token = token_data.get('access_token')

        if not access_token:
            return {'success': False, 'user_id': '', 'score': 0, 'message': '获取 access token 失败'}

        # 调用人脸搜索 API
        search_url = f"https://aip.baidubce.com/rest/2.0/face/v3/search?access_token={access_token}"

        headers = {
            'Content-Type': 'application/json'
        }

        payload = {
            'image': image_base64,
            'image_type': 'BASE64',
            'group_id': group_id,
            'quality_control': 'NORMAL',
            'liveness_control': 'NORMAL'
        }

        response = requests.post(search_url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code', 0)
            error_msg = result.get('error_msg', '未知错误')

            if error_code == 222203:
                return {'success': False, 'user_id': '', 'score': 0, 'message': '未检测到人脸'}
            elif error_code == 223102:
                return {'success': False, 'user_id': '', 'score': 0, 'message': '人脸库中未找到匹配的用户'}
            else:
                return {'success': False, 'user_id': '', 'score': 0, 'message': f'API 错误：{error_msg}'}

        # 解析结果
        face_info = result.get('result', {}).get('user_list', [{}])[0]
        score = face_info.get('score', 0)
        user_id = face_info.get('user_id', '')

        if score < FACE_MATCH_THRESHOLD:
            return {
                'success': True,
                'user_id': '',
                'score': score,
                'message': f'相似度不足，最相似用户：{user_id}({score:.1f}分)'
            }

        return {
            'success': True,
            'user_id': user_id,
            'score': score,
            'message': f'识别成功：用户{user_id}'
        }

    except Exception as e:
        print(f"人脸识别失败：{e}")
        return {'success': False, 'user_id': '', 'score': 0, 'message': f'识别失败：{str(e)}'}


def register_face(user_id: str, image_base64: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    注册用户人脸到人脸库
    使用 HTTP API 直接调用（兼容场景化人脸库）

    Args:
        user_id: 用户唯一标识（如用户手机号/ID）
        image_base64: 用户人脸照片（Base64，不含前缀）
        group_id: 用户组 ID

    Returns:
        {
            'success': bool,
            'face_token': str,  # 人脸模板 token
            'message': str
        }
    """
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return {'success': False, 'face_token': '', 'message': '百度 AI 服务未配置'}

    try:
        import requests

        # 获取 access token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        token_params = {
            'grant_type': 'client_credentials',
            'client_id': BAIDU_FACE_CONFIG['apiKey'],
            'client_secret': BAIDU_FACE_CONFIG['secretKey']
        }
        token_response = requests.post(token_url, params=token_params)
        token_data = token_response.json()
        access_token = token_data.get('access_token')

        if not access_token:
            return {'success': False, 'face_token': '', 'message': '获取 access token 失败'}

        # 调用人脸注册 API
        register_url = f"https://aip.baidubce.com/rest/2.0/face/v3/faceset/user/add?access_token={access_token}"

        headers = {
            'Content-Type': 'application/json'
        }

        payload = {
            'image': image_base64,
            'image_type': 'BASE64',
            'group_id': group_id,
            'user_id': user_id,
            'quality_control': 'NORMAL',
            'liveness_control': 'NORMAL'
        }

        response = requests.post(register_url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code', 0)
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

        return {
            'success': True,
            'face_token': face_token,
            'message': '人脸注册成功'
        }

    except Exception as e:
        print(f"人脸注册失败：{e}")
        return {'success': False, 'face_token': '', 'message': f'注册失败：{str(e)}'}


def get_face_template(user_id: str, group_id: str = 'default') -> Dict[str, Any]:
    """
    获取用户的人脸模板（用于 1:1 验证）
    使用 HTTP API 直接调用

    Args:
        user_id: 用户 ID
        group_id: 用户组 ID

    Returns:
        {
            'success': bool,
            'face_template': str,  # Base64 人脸模板
            'message': str
        }
    """
    if BAIDU_FACE_CONFIG['appId'] == 'YOUR_APP_ID':
        return {'success': False, 'face_template': '', 'message': '百度 AI 服务未配置'}

    try:
        import requests

        # 获取 access token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        token_params = {
            'grant_type': 'client_credentials',
            'client_id': BAIDU_FACE_CONFIG['apiKey'],
            'client_secret': BAIDU_FACE_CONFIG['secretKey']
        }
        token_response = requests.post(token_url, params=token_params)
        token_data = token_response.json()
        access_token = token_data.get('access_token')

        if not access_token:
            return {'success': False, 'face_template': '', 'message': '获取 access token 失败'}

        # 调用获取人脸 API
        get_url = f"https://aip.baidubce.com/rest/2.0/face/v3/faceset/user/get?access_token={access_token}"

        headers = {
            'Content-Type': 'application/json'
        }

        payload = {
            'group_id': group_id,
            'user_id': user_id
        }

        response = requests.post(get_url, headers=headers, json=payload)
        result = response.json()

        if result.get('error_code', 0) != 0:
            error_code = result.get('error_code', 0)
            error_msg = result.get('error_msg', '未知错误')

            if error_code == 223112:
                return {'success': False, 'face_template': '', 'message': '用户未注册'}
            else:
                return {'success': False, 'face_template': '', 'message': f'API 错误：{error_msg}'}

        # 返回 face_token，可用于后续验证
        face_token = result.get('result', {}).get('face_token', '')

        return {
            'success': True,
            'face_template': face_token,
            'message': '获取成功'
        }

    except Exception as e:
        print(f"获取人脸模板失败：{e}")
        return {'success': False, 'face_template': '', 'message': f'获取失败：{str(e)}'}