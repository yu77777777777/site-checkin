"""
地理编码服务
将经纬度转换为真实地址
"""

import os
import requests
from typing import Optional

# 高德地图 API Key（免费申请：https://lbs.amap.com/）
# 每日5000次免费配额
AMAP_API_KEY = os.environ.get('AMAP_API_KEY', '')


def is_amap_available() -> bool:
    """检查高德地图服务是否可用"""
    return bool(AMAP_API_KEY)


def reverse_geocode(latitude: float, longitude: float) -> Optional[str]:
    """
    逆地理编码：将经纬度转换为地址

    Args:
        latitude: 纬度
        longitude: 经度

    Returns:
        格式化地址，如 "北京市朝阳区望京街道xxx"
        如果失败返回 None
    """
    if not AMAP_API_KEY:
        print("警告: 未配置高德地图 API Key，无法进行逆地理编码")
        return None

    try:
        # 高德地图逆地理编码 API
        url = "https://restapi.amap.com/v3/geocode/regeo"
        params = {
            'key': AMAP_API_KEY,
            'location': f'{longitude},{latitude}',  # 高德API要求：经度,纬度
            'extensions': 'all',
            'output': 'JSON'
        }

        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data.get('status') == '1' and data.get('regeocode'):
            address = data['regeocode'].get('formatted_address')
            return address
        else:
            print(f"逆地理编码失败: {data.get('info', '未知错误')}")
            return None

    except Exception as e:
        print(f"逆地理编码异常: {str(e)}")
        return None


def get_short_address(latitude: float, longitude: float) -> Optional[str]:
    """
    获取简短地址（只保留省市区）
    """
    if not AMAP_API_KEY:
        return None

    try:
        url = "https://restapi.amap.com/v3/geocode/regeo"
        params = {
            'key': AMAP_API_KEY,
            'location': f'{longitude},{latitude}',
            'extensions': 'base',  # 返回基本信息
            'output': 'JSON'
        }

        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data.get('status') == '1' and data.get('regeocode'):
            regeocode = data['regeocode']
            # 拼接省市区
            province = regeocode.get('addressComponent', {}).get('province', '')
            city = regeocode.get('addressComponent', {}).get('city', '')
            district = regeocode.get('addressComponent', {}).get('district', '')

            # 去掉重复的省市区（有些城市没有"市"结尾）
            address_parts = []
            if province and province not in address_parts:
                address_parts.append(province)
            if city and city not in address_parts:
                address_parts.append(city)
            if district and district not in address_parts:
                address_parts.append(district)

            return ''.join(address_parts) if address_parts else None

        return None

    except Exception as e:
        print(f"获取简短地址异常: {str(e)}")
        return None
