# -*- coding: utf-8 -*-
"""
工具函数模块 - 扑克牌识别系统
Utility functions for the poker card recognition system.
"""

from typing import List, Dict
import cv2
import numpy as np


def sort_cards_left_to_right(cards: List[Dict]) -> List[Dict]:
    """
    按从左到右、从上到下的顺序排序扑克牌。
    Sort detected poker cards from left-to-right and top-to-bottom.

    Strategy: sort by (row, x-center) where cards with similar y-centers
    are treated as belonging to the same row.

    Args:
        cards: list of detected card dicts (each must contain a 'center' key
               with an (x, y) tuple).

    Returns:
        Sorted list of card dicts.
    """
    return sorted(cards, key=lambda c: (c['center'][1], c['center'][0]))


def draw_cards(image: np.ndarray, cards: List[Dict]) -> np.ndarray:
    """
    在图像上绘制检测结果（边界框 + 标签）。
    Draw bounding boxes and labels for each detected card on the image.

    Args:
        image: Original image in BGR format (OpenCV ndarray).
        cards: Sorted list of detected card dicts.

    Returns:
        A copy of the image with annotations drawn on it.
    """
    img_copy = image.copy()

    for i, card in enumerate(cards):
        x1, y1, x2, y2 = [int(v) for v in card['bbox']]

        # Draw bounding box
        color = (0, 255, 0)  # Green
        cv2.rectangle(img_copy, (x1, y1), (x2, y2), color, 2)

        # Compose label text
        label = f"{i + 1}. {card['symbol']} ({card['confidence']:.2f})"
        (label_w, label_h), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
        )

        # Label background
        cv2.rectangle(
            img_copy,
            (x1, y1 - label_h - 10),
            (x1 + label_w, y1),
            color, -1
        )

        # Label text
        cv2.putText(
            img_copy, label,
            (x1, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (0, 0, 0), 2
        )

    return img_copy
