"""
环境变量初始化模块
必须在所有其他模块之前导入，确保环境变量在 torch/ultralytics 加载之前设置
"""
import os
import sys

# 解决 OpenMP 冲突 (torch/ultralytics 在 Windows 上的 DLL 问题)
# 这些环境变量必须在 import torch 或 import ultralytics 之前设置
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['KMP_INIT_AT_FORK'] = 'FALSE'

# 添加 torch lib 到 DLL 搜索路径 (Windows Python 3.8+)
if sys.platform == 'win32':
    try:
        # 尝试多个可能的 torch lib 路径
        possible_paths = [
            os.path.join(sys.base_prefix, 'Lib', 'site-packages', 'torch', 'lib'),
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                        'Lib', 'site-packages', 'torch', 'lib'),
        ]
        for torch_lib in possible_paths:
            if os.path.exists(torch_lib):
                os.add_dll_directory(torch_lib)
                break
    except Exception:
        pass

# 标记已初始化
_INITIALIZED = True