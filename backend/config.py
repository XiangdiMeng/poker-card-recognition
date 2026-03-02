# -*- coding: utf-8 -*-
"""
配置文件 - 扑克牌识别系统
"""

# 模型配置
MODEL_PATH = "model/poker-cards-yolov8.pt"  # YOLO模型路径
MODEL_URL = "https://github.com/..."  # 模型下载地址（待更新）

# 识别配置
CONFIDENCE_THRESHOLD = 0.5  # 置信度阈值
IOU_THRESHOLD = 0.45  # NMS IOU阈值
MAX_DETECTIONS = 100  # 最大检测数量

# 花色映射
SUIT_MAP = {
    's': {'name': '黑桃', 'symbol': '♠', 'en': 'spades'},
    'h': {'name': '红心', 'symbol': '♥', 'en': 'hearts'},
    'c': {'name': '梅花', 'symbol': '♣', 'en': 'clubs'},
    'd': {'name': '方块', 'symbol': '♦', 'en': 'diamonds'},
}

# 点数映射
RANK_MAP = {
    'A': 'A', '2': '2', '3': '3', '4': '4', '5': '5',
    '6': '6', '7': '7', '8': '8', '9': '9', '10': '10',
    'J': 'J', 'Q': 'Q', 'K': 'K'
}

# 类别名称映射（YOLO模型输出的类别名到标准格式的转换）
# 常见格式: "10c", "10d", "10h", "10s", "2c", "2d", ...
# 或者: "10_Clubs", "10_Diamonds", "10_Hearts", "10_Spades", ...
CLASS_NAME_MAP = {}

# API配置
API_HOST = "0.0.0.0"
API_PORT = 8000
CORS_ORIGINS = ["*"]  # 生产环境请限制具体域名
