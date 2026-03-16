# -*- coding: utf-8 -*-
"""
CardDetector._parse_card_name 单元测试
"""

import sys
import os
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Mock YOLO so we don't need the actual model or ultralytics at import time
_yolo_mock = MagicMock()
with patch.dict("sys.modules", {"ultralytics": _yolo_mock}):
    from detect import CardDetector


@pytest.fixture()
def parser():
    """创建一个仅用于测试 _parse_card_name 的 CardDetector 实例"""
    with patch.object(CardDetector, "__init__", lambda self, *a, **kw: None):
        det = CardDetector.__new__(CardDetector)
        return det._parse_card_name


# --------- 格式1: 简写 e.g. "Ah", "10c" ---------

class TestFormat1Short:
    def test_ace_spades(self, parser):
        r = parser("As")
        assert r["rank"] == "A"
        assert r["suit"] == "s"
        assert r["name"] == "黑桃A"
        assert r["symbol"] == "A♠"

    def test_ten_clubs(self, parser):
        r = parser("10c")
        assert r["rank"] == "10"
        assert r["suit"] == "c"
        assert r["name"] == "梅花10"

    def test_king_hearts(self, parser):
        r = parser("Kh")
        assert r["rank"] == "K"
        assert r["suit"] == "h"
        assert r["symbol"] == "K♥"

    def test_queen_diamonds(self, parser):
        r = parser("Qd")
        assert r["rank"] == "Q"
        assert r["suit"] == "d"

    def test_jack_spades(self, parser):
        r = parser("Js")
        assert r["rank"] == "J"
        assert r["suit"] == "s"

    def test_number_card(self, parser):
        r = parser("5h")
        assert r["rank"] == "5"
        assert r["suit"] == "h"

    def test_uppercase_suit(self, parser):
        """大写花色字母也应被接受"""
        r = parser("AH")
        assert r["rank"] == "A"
        assert r["suit"] == "h"


# --------- 格式2: 下划线分隔 e.g. "A_Hearts" ---------

class TestFormat2Underscore:
    def test_ace_hearts(self, parser):
        r = parser("A_Hearts")
        assert r["rank"] == "A"
        assert r["suit"] == "h"

    def test_ten_clubs(self, parser):
        r = parser("10_Clubs")
        assert r["rank"] == "10"
        assert r["suit"] == "c"

    def test_king_spades(self, parser):
        r = parser("K_Spades")
        assert r["rank"] == "K"
        assert r["suit"] == "s"

    def test_queen_diamonds(self, parser):
        r = parser("Q_Diamonds")
        assert r["rank"] == "Q"
        assert r["suit"] == "d"


# --------- 格式3: "X of Y" e.g. "Ace of Spades" ---------

class TestFormat3OfSyntax:
    def test_ace_of_spades(self, parser):
        r = parser("Ace of Spades")
        assert r["rank"] == "A"
        assert r["suit"] == "s"

    def test_jack_of_hearts(self, parser):
        r = parser("Jack of Hearts")
        assert r["rank"] == "J"
        assert r["suit"] == "h"

    def test_queen_of_clubs(self, parser):
        r = parser("Queen of Clubs")
        assert r["rank"] == "Q"
        assert r["suit"] == "c"

    def test_king_of_diamonds(self, parser):
        r = parser("King of Diamonds")
        assert r["rank"] == "K"
        assert r["suit"] == "d"

    def test_ten_of_hearts(self, parser):
        r = parser("10 of Hearts")
        assert r["rank"] == "10"
        assert r["suit"] == "h"


# --------- 边界 / 错误情况 ---------

class TestEdgeCases:
    def test_unrecognised_format_returns_none(self, parser):
        assert parser("unknown") is None

    def test_empty_string_returns_none(self, parser):
        assert parser("") is None

    def test_invalid_rank(self, parser):
        """无效点数应返回 None"""
        assert parser("Xs") is None

    def test_invalid_suit_short(self, parser):
        """无效花色字母应返回 None"""
        assert parser("Ax") is None
