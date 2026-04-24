"""
安全帽检测服务
使用 YOLOv5/YOLOv8 模型检测图片中是否有人佩戴安全帽

依赖安装：
pip install ultralytics

模型会自动下载到本地 ~/.config/Ultralytics/*.pt
"""

# =========== 必须在任何 import 之前设置环境变量 ===========
import os
import sys

# 解决 OpenMP 冲突 (torch/ultralytics 在 Windows 上的 DLL 问题)
# 这些环境变量必须在 import torch 或 import ultralytics 之前设置
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['KMP_INIT_AT_FORK'] = 'FALSE'

# 添加 torch lib 到 DLL 搜索路径 (Windows Python 3.8+)
if sys.platform == 'win32':
    try:
        torch_lib = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                                  'Lib', 'site-packages', 'torch', 'lib')
        if os.path.exists(torch_lib):
            os.add_dll_directory(torch_lib)
    except Exception:
        pass
# ========================================================

import numpy as np
from typing import Dict, Optional, Tuple

# 检查 YOLO 是否可用
YOLO_AVAILABLE = False
try:
    # 先导入 torch 验证
    import torch
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
    print(f"安全帽检测服务：YOLO AI 检测模式已启用 (torch {torch.__version__})")
except Exception as e:
    print(f"警告：ultralytics 库不可用，安全帽检测将使用颜色分析模式：{e}")
    print("如需 AI 检测，请运行：pip install ultralytics --force-reinstall")


# 安全帽检测类别映射
# 使用开源安全帽检测数据集训练的模型
# 参考：https://www.kaggle.com/datasets/andrewmvd/hard-hat-detection
HELMET_CLASSES = {
    0: "helmet",      # 佩戴安全帽
    1: "no_helmet",   # 未佩戴安全帽
    2: "person"       # 人员
}

# COCO 数据集类别（80 类，类别 0 = person）
COCO_CLASSES = {
    0: "person"
}

# 模型路径 - 使用专用安全帽检测模型
# 模型位于项目根目录的 models 文件夹
# 路径：backend/app/services -> backend/app -> backend -> project_root -> models
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "models", "best.pt"))

# 备用模型（仅在专用模型加载失败时使用）
DEFAULT_MODEL = "best.pt"


def is_helmet_detection_available() -> bool:
    """检查安全帽检测是否可用"""
    return YOLO_AVAILABLE


def load_model():
    """加载 YOLO 模型"""
    if not YOLO_AVAILABLE:
        return None

    try:
        # 尝试加载专用安全帽检测模型
        if os.path.exists(MODEL_PATH):
            print(f"加载安全帽检测模型：{MODEL_PATH}")
            model = YOLO(MODEL_PATH)
        else:
            # 使用预训练模型
            print(f"使用预训练模型：{DEFAULT_MODEL}")
            print("注意：预训练模型只能检测人员，安全帽检测为模拟结果")
            print("建议下载专用模型：https://github.com/ultralytics/yolov5/discussions/4633")
            model = YOLO(DEFAULT_MODEL)
        return model
    except Exception as e:
        print(f"模型加载失败：{e}")
        return None


# 全局模型实例（延迟加载）
_model = None


def get_model():
    """获取模型实例（单例模式）"""
    global _model
    if _model is None and YOLO_AVAILABLE:
        _model = load_model()
    return _model


def detect_helmet(image: np.ndarray) -> Dict:
    """
    检测图片中的人是否佩戴安全帽

    Args:
        image: numpy 数组格式的图片 (RGB)

    Returns:
        {
            "success": bool,        # 检测是否成功
            "has_person": bool,     # 是否检测到人
            "has_helmet": bool,     # 是否佩戴安全帽
            "confidence": float,    # 置信度
            "message": str          # 提示信息
        }
    """
    if not YOLO_AVAILABLE:
        return {
            "success": False,
            "has_person": False,
            "has_helmet": None,
            "confidence": 0.0,
            "message": "安全帽检测服务不可用"
        }

    try:
        model = get_model()
        if model is None:
            return {
                "success": False,
                "has_person": False,
                "has_helmet": None,
                "confidence": 0.0,
                "message": "模型加载失败"
            }

        # 运行推理
        print(f"[安全帽检测] 图片尺寸：{image.shape if hasattr(image, 'shape') else 'PIL Image'}")
        results = model(image, verbose=False)

        # 调试日志
        print(f"[安全帽检测] YOLO 结果：{results}")
        for i, result in enumerate(results):
            boxes = result.boxes
            if boxes is not None:
                print(f"[安全帽检测] 检测到 {len(boxes)} 个目标")
                for box in boxes:
                    cls_id = int(box.cls[0])
                    confidence = float(box.conf[0])
                    print(f"  - 类别 {cls_id}, 置信度 {confidence:.4f}")
            else:
                print(f"[安全帽检测] 未检测到任何目标")

        # 解析结果
        has_person = False
        has_helmet = None  # 初始为未知，无法判断
        max_confidence = 0.0

        # 判断模型类型：通过检查类别数量
        # 专用安全帽模型通常有 3 个类别，COCO 预训练模型有 80 个类别
        model_names = result.names if hasattr(result, 'names') else {}
        is_custom_helmet_model = len(model_names) <= 10  # 安全帽模型通常类别很少
        print(f"[安全帽检测] 模型类型：{'专用安全帽模型' if is_custom_helmet_model else 'COCO 预训练模型'} (类别数：{len(model_names)})")

        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    cls_id = int(box.cls[0])
                    confidence = float(box.conf[0])

                    if is_custom_helmet_model:
                        # 专用安全帽检测模型
                        if cls_id in HELMET_CLASSES:
                            class_name = HELMET_CLASSES[cls_id]

                            if class_name == "helmet" and confidence > 0.5:
                                has_helmet = True
                                has_person = True  # 检测到安全帽说明有人
                                max_confidence = max(max_confidence, confidence)

                            elif class_name == "no_helmet" and confidence > 0.5:
                                has_helmet = False
                                has_person = True  # 检测到未佩戴安全帽也说明有人
                                max_confidence = max(max_confidence, confidence)

                            elif class_name == "person" and confidence > 0.5:
                                has_person = True
                                max_confidence = max(max_confidence, confidence)
                    else:
                        # COCO 预训练模型：类别 0 = person
                        if cls_id == 0 and confidence > 0.3:
                            has_person = True
                            max_confidence = max(max_confidence, confidence)
                            print(f"[安全帽检测] 检测到人，置信度：{confidence:.4f}")

        # 如果使用的是预训练模型（只能检测 person），基于颜色分析判断安全帽
        # 注意：这是降级方案，准确率有限
        if not is_custom_helmet_model and has_person and has_helmet is None:
            # 简化的启发式检测：分析图像上半部分颜色
            # 安全帽通常是黄色、橙色、白色、蓝色、红色等醒目颜色

            # 将 PIL Image 转换为 numpy 数组
            import cv2
            if hasattr(image, 'shape'):
                img_array = image
            else:
                img_array = np.array(image)

            height, width = img_array.shape[:2]

            # 取图像上半部分（头部区域）
            head_region = img_array[0:int(height//2.5), :]

            # 检测多种安全帽常见颜色
            hsv = cv2.cvtColor(head_region, cv2.COLOR_RGB2HSV)

            # 黄色范围（常见安全帽颜色）
            lower_yellow = np.array([20, 80, 150])
            upper_yellow = np.array([35, 255, 255])
            yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
            yellow_ratio = np.sum(yellow_mask > 0) / yellow_mask.size

            # 橙色范围
            lower_orange = np.array([10, 80, 150])
            upper_orange = np.array([20, 255, 255])
            orange_mask = cv2.inRange(hsv, lower_orange, upper_orange)
            orange_ratio = np.sum(orange_mask > 0) / orange_mask.size

            # 白色范围（白色安全帽）
            lower_white = np.array([0, 0, 200])
            upper_white = np.array([20, 30, 255])
            white_mask = cv2.inRange(hsv, lower_white, upper_white)
            white_ratio = np.sum(white_mask > 0) / white_mask.size

            # 蓝色范围（蓝色安全帽）
            lower_blue = np.array([100, 80, 150])
            upper_blue = np.array([130, 255, 255])
            blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)
            blue_ratio = np.sum(blue_mask > 0) / blue_mask.size

            # 红色范围（红色安全帽）
            lower_red = np.array([0, 100, 100])
            upper_red = np.array([10, 255, 255])
            red_mask = cv2.inRange(hsv, lower_red, upper_red)
            red_ratio = np.sum(red_mask > 0) / red_mask.size

            # 综合颜色占比（提高阈值到 5%）
            color_ratio = yellow_ratio + orange_ratio + white_ratio + blue_ratio + red_ratio

            # 只有当颜色占比足够大时，才认为佩戴了安全帽
            # 否则判定为未佩戴
            if color_ratio > 0.05:
                has_helmet = True
            else:
                has_helmet = False  # 没有检测到安全帽颜色，判定为未佩戴

        # 如果没有检测到人，安全帽状态设为 None
        if not has_person:
            has_helmet = None

        if has_person:
            return {
                "success": True,
                "has_person": True,
                "has_helmet": has_helmet,
                "confidence": max_confidence,
                "message": "检测到人员" + ("，已佩戴安全帽" if has_helmet else "，未佩戴安全帽")
            }
        else:
            return {
                "success": True,
                "has_person": False,
                "has_helmet": None,
                "confidence": 0.0,
                "message": "未检测到人员"
            }

    except Exception as e:
        print(f"安全帽检测失败：{e}")
        return {
            "success": False,
            "has_person": False,
            "has_helmet": None,
            "confidence": 0.0,
            "message": f"检测失败：{str(e)}"
        }


def detect_helmet_from_base64(base64_str: str) -> Dict:
    """
    从 Base64 编码的图片检测安全帽

    Args:
        base64_str: Base64 编码的图片字符串

    Returns:
        检测结果字典
    """
    import cv2
    import numpy as np
    from PIL import Image
    import io

    try:
        # 清理 Base64 字符串（移除前缀等）
        if ',' in base64_str:
            base64_str = base64_str.split(',')[1]

        # 解码 Base64 为图片
        image_bytes = base64.b64decode(base64_str)
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')

        # 转换为 numpy 数组 (RGB 格式)
        image = np.array(image)

        return detect_helmet(image)
    except Exception as e:
        return {
            "success": False,
            "has_person": False,
            "has_helmet": None,
            "confidence": 0.0,
            "message": f"图片解码失败: {str(e)}"
        }


# ========== 模型下载说明 ==========
"""
下载安全帽检测模型：

1. 使用开源数据集训练的模型：
   - Kaggle: https://www.kaggle.com/datasets/andrewmvd/hard-hat-detection
   - Roboflow: https://universe.roboflow.com/dataset/hard-hat-detection-dataset

2. 自己训练模型：
   ```bash
   # 安装 ultralytics
   pip install ultralytics

   # 准备数据集（YOLO 格式）
   # 训练模型
   yolo train model=yolov5s.pt data=hard_hat.yaml epochs=100 imgsz=640

   # 模型会保存在 runs/detect/train/weights/best.pt
   ```

3. 替换 MODEL_PATH:
   MODEL_PATH = "path/to/your/hard_hat_model.pt"
"""
