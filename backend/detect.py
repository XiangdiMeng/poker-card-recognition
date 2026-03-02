# -*- coding: utf-8 -*-
"""
扑克牌识别核心模块
使用 YOLOv8 进行目标检测
"""

import os
from typing import List, Dict, Tuple
import cv2
import numpy as np
from ultralytics import YOLO

from config import SUIT_MAP, RANK_MAP, CONFIDENCE_THRESHOLD


class CardDetector:
    """扑克牌检测器"""

    def __init__(self, model_path: str = None):
        """
        初始化检测器

        Args:
            model_path: YOLO模型路径，如果为None则使用默认配置
        """
        if model_path is None:
            from config import MODEL_PATH
            model_path = MODEL_PATH

        # 检查模型文件是否存在
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"模型文件不存在: {model_path}\n"
                f"请从以下地址下载:\n"
                f"1. Roboflow Universe 搜索 'poker cards'\n"
                f"2. CSDN: https://download.csdn.net/download/weixin_51154380/90947448"
            )

        # 加载YOLO模型
        self.model = YOLO(model_path)
        self.class_names = self.model.names

    def detect(self, image: np.ndarray) -> List[Dict]:
        """
        检测图像中的扑克牌

        Args:
            image: OpenCV图像 (BGR格式)

        Returns:
            检测结果列表，每个元素包含:
            {
                'class_id': int,           # 类别ID
                'class_name': str,         # 类别名称
                'rank': str,               # 点数 (A, 2-10, J, Q, K)
                'suit': str,               # 花色 (s, h, c, d)
                'name': str,               # 中文名称 (如 "黑桃A")
                'symbol': str,             # 花色符号 (♠♥♣♦)
                'confidence': float,       # 置信度
                'bbox': [x1, y1, x2, y2],  # 边界框坐标
                'center': (x, y)           # 中心点坐标
            }
        """
        # 运行YOLO推理
        results = self.model(image, conf=CONFIDENCE_THRESHOLD, verbose=False)

        cards = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # 获取检测信息
                class_id = int(box.cls[0])
                class_name = self.class_names[class_id]
                confidence = float(box.conf[0])
                bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]

                # 解析扑克牌信息
                card_info = self._parse_card_name(class_name)
                if card_info:
                    card_info.update({
                        'class_id': class_id,
                        'class_name': class_name,
                        'confidence': confidence,
                        'bbox': bbox,
                        'center': (
                            (bbox[0] + bbox[2]) / 2,  # x中心
                            (bbox[1] + bbox[3]) / 2   # y中心
                        )
                    })
                    cards.append(card_info)

        return cards

    def _parse_card_name(self, class_name: str) -> Dict:
        """
        解析类别名称，提取点数和花色

        支持的格式:
        - "10c", "Ah", "Ks" (小写花色字母)
        - "10_Clubs", "A_Hearts", "K_Spades" (下划线分隔)
        - "10 of Clubs", "Ace of Spades" (空格分隔)

        Args:
            class_name: YOLO模型输出的类别名称

        Returns:
            {'rank': str, 'suit': str, 'name': str, 'symbol': str}
        """
        # 格式1: "10c", "Ah", "Ks"
        if len(class_name) <= 4 and class_name[-1].lower() in 'schd':
            rank = class_name[:-1]
            suit = class_name[-1].lower()

        # 格式2: "10_Clubs", "A_Hearts", "K_Spades"
        elif '_' in class_name:
            parts = class_name.split('_')
            rank = parts[0]
            suit_key = parts[1].lower()
            suit_map = {'clubs': 'c', 'hearts': 'h', 'spades': 's', 'diamonds': 'd'}
            suit = suit_map.get(suit_key, suit_key[0])

        # 格式3: "10 of Clubs", "Ace of Spades"
        elif ' of ' in class_name:
            parts = class_name.split(' of ')
            rank = parts[0]
            suit_key = parts[1].lower()
            suit_map = {'clubs': 'c', 'hearts': 'h', 'spades': 's', 'diamonds': 'd'}
            suit = suit_map.get(suit_key, suit_key[0])

        else:
            # 无法解析，返回None
            return None

        # 标准化点数
        if rank.upper() == 'ACE':
            rank = 'A'
        elif rank.upper() in ['JACK', 'JACK']:
            rank = 'J'
        elif rank.upper() == 'QUEEN':
            rank = 'Q'
        elif rank.upper() == 'KING':
            rank = 'K'

        rank = rank.upper()

        # 验证
        if rank not in RANK_MAP or suit not in SUIT_MAP:
            return None

        # 返回解析结果
        return {
            'rank': rank,
            'suit': suit,
            'name': f"{SUIT_MAP[suit]['name']}{rank}",
            'symbol': f"{rank}{SUIT_MAP[suit]['symbol']}"
        }

    def detect_from_file(self, image_path: str) -> List[Dict]:
        """
        从图片文件检测扑克牌

        Args:
            image_path: 图片文件路径

        Returns:
            检测结果列表
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        return self.detect(image)


def sort_cards_left_to_right(cards: List[Dict]) -> List[Dict]:
    """
    按从左到右的顺序排序扑克牌

    Args:
        cards: 检测到的扑克牌列表

    Returns:
        排序后的扑克牌列表
    """
    # 首先按x坐标分组（处理多行情况）
    # 简单策略：直接按中心点x坐标排序
    # 复杂策略：先分行，再每行按x排序

    # 使用简单策略：按x坐标排序
    sorted_cards = sorted(cards, key=lambda c: (c['center'][1], c['center'][0]))

    return sorted_cards


def draw_cards(image: np.ndarray, cards: List[Dict]) -> np.ndarray:
    """
    在图像上绘制检测到的扑克牌

    Args:
        image: 原始图像
        cards: 检测结果列表

    Returns:
        绘制后的图像
    """
    img_copy = image.copy()

    for i, card in enumerate(cards):
        x1, y1, x2, y2 = [int(v) for v in card['bbox']]

        # 绘制边界框
        color = (0, 255, 0)  # 绿色
        cv2.rectangle(img_copy, (x1, y1), (x2, y2), color, 2)

        # 绘制标签
        label = f"{i+1}. {card['symbol']} ({card['confidence']:.2f})"
        (label_w, label_h), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
        )

        # 标签背景
        cv2.rectangle(
            img_copy,
            (x1, y1 - label_h - 10),
            (x1 + label_w, y1),
            color, -1
        )

        # 标签文字
        cv2.putText(
            img_copy, label,
            (x1, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (0, 0, 0), 2
        )

    return img_copy
