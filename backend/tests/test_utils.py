# -*- coding: utf-8 -*-
"""
utils.py 单元测试
"""

import sys
import os
import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils import sort_cards_left_to_right, draw_cards


# ---------- sort_cards_left_to_right ----------

class TestSortCardsLeftToRight:
    """sort_cards_left_to_right 的测试用例"""

    def test_empty_list(self):
        assert sort_cards_left_to_right([]) == []

    def test_single_card(self):
        cards = [{"center": (100, 200)}]
        result = sort_cards_left_to_right(cards)
        assert len(result) == 1
        assert result[0]["center"] == (100, 200)

    def test_left_to_right_same_row(self):
        """同一行的牌应按x坐标从左到右排序"""
        cards = [
            {"center": (300, 100)},
            {"center": (100, 100)},
            {"center": (200, 100)},
        ]
        result = sort_cards_left_to_right(cards)
        xs = [c["center"][0] for c in result]
        assert xs == [100, 200, 300]

    def test_top_to_bottom(self):
        """不同行的牌应按y坐标从上到下排序"""
        cards = [
            {"center": (100, 300)},
            {"center": (100, 100)},
            {"center": (100, 200)},
        ]
        result = sort_cards_left_to_right(cards)
        ys = [c["center"][1] for c in result]
        assert ys == [100, 200, 300]

    def test_two_rows(self):
        """多行情况下，先按y排序再按x排序"""
        cards = [
            {"center": (300, 200)},  # 第二行，右
            {"center": (100, 100)},  # 第一行，左
            {"center": (200, 200)},  # 第二行，左
            {"center": (300, 100)},  # 第一行，右
        ]
        result = sort_cards_left_to_right(cards)
        centers = [c["center"] for c in result]
        assert centers == [(100, 100), (300, 100), (200, 200), (300, 200)]

    def test_preserves_extra_fields(self):
        """排序不应丢失卡片的其他字段"""
        cards = [
            {"center": (200, 100), "rank": "K", "suit": "s"},
            {"center": (100, 100), "rank": "A", "suit": "h"},
        ]
        result = sort_cards_left_to_right(cards)
        assert result[0]["rank"] == "A"
        assert result[1]["rank"] == "K"


# ---------- draw_cards ----------

class TestDrawCards:
    """draw_cards 的测试用例"""

    @staticmethod
    def _make_image(w=640, h=480):
        return np.zeros((h, w, 3), dtype=np.uint8)

    @staticmethod
    def _make_card(x1=50, y1=50, x2=150, y2=200, symbol="A♠", confidence=0.95):
        return {
            "bbox": [x1, y1, x2, y2],
            "symbol": symbol,
            "confidence": confidence,
        }

    def test_returns_copy(self):
        """应返回副本而非修改原图"""
        img = self._make_image()
        card = self._make_card()
        result = draw_cards(img, [card])
        assert result is not img

    def test_original_unchanged(self):
        """原图不应被修改"""
        img = self._make_image()
        original = img.copy()
        draw_cards(img, [self._make_card()])
        np.testing.assert_array_equal(img, original)

    def test_empty_cards(self):
        """空列表应返回原图的副本"""
        img = self._make_image()
        result = draw_cards(img, [])
        np.testing.assert_array_equal(result, img)

    def test_annotations_drawn(self):
        """绘制后图像应与原图不同"""
        img = self._make_image()
        result = draw_cards(img, [self._make_card()])
        assert not np.array_equal(result, img)

    def test_multiple_cards(self):
        """绘制多张牌应正常工作"""
        img = self._make_image()
        cards = [
            self._make_card(50, 50, 150, 200, "A♠", 0.95),
            self._make_card(200, 50, 300, 200, "K♥", 0.88),
        ]
        result = draw_cards(img, cards)
        assert result.shape == img.shape
