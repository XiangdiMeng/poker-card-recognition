# -*- coding: utf-8 -*-
"""
FastAPI 接口单元测试
"""

import sys
import os
from io import BytesIO
from unittest.mock import patch, MagicMock

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Mock YOLO before importing api module
_yolo_mock = MagicMock()
with patch.dict("sys.modules", {"ultralytics": _yolo_mock}):
    import api as _api_module
    from api import app, cv2_pil_to_cv2

from httpx import AsyncClient, ASGITransport


# ---------- cv2_pil_to_cv2 ----------

class TestCv2PilToCv2:
    def test_rgb_image(self):
        pil_img = Image.fromarray(
            np.array([[[255, 0, 0]]], dtype=np.uint8), mode="RGB"
        )
        result = cv2_pil_to_cv2(pil_img)
        # RGB (255,0,0) -> BGR (0,0,255)
        assert result[0, 0, 0] == 0
        assert result[0, 0, 2] == 255

    def test_rgba_image_converted(self):
        """RGBA 图应先转换为 RGB"""
        pil_img = Image.fromarray(
            np.array([[[0, 255, 0, 128]]], dtype=np.uint8), mode="RGBA"
        )
        result = cv2_pil_to_cv2(pil_img)
        assert result.shape == (1, 1, 3)

    def test_grayscale_converted(self):
        """灰度图应先转换为 RGB"""
        pil_img = Image.fromarray(
            np.array([[128]], dtype=np.uint8), mode="L"
        )
        result = cv2_pil_to_cv2(pil_img)
        assert result.shape == (1, 1, 3)


# ---------- API 端点 ----------

@pytest.mark.asyncio
class TestAPIEndpoints:
    @pytest.fixture(autouse=True)
    def _reset_detector(self):
        """每个测试前重置全局检测器"""
        _api_module.detector = None
        yield
        _api_module.detector = None

    async def test_root(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert "message" in data
        assert "endpoints" in data

    async def test_health(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["model_loaded"] is False

    async def test_detect_non_image_rejected(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            resp = await ac.post(
                "/api/detect",
                files={"file": ("test.txt", b"hello", "text/plain")},
            )
        assert resp.status_code == 400

    async def test_detect_success_with_mock(self):
        """使用 mock 检测器测试成功的识别请求"""
        mock_detector = MagicMock()
        mock_detector.detect.return_value = [
            {
                "class_id": 0,
                "class_name": "As",
                "rank": "A",
                "suit": "s",
                "name": "黑桃A",
                "symbol": "A♠",
                "confidence": 0.98,
                "bbox": [10, 20, 100, 200],
                "center": (55, 110),
            }
        ]

        # 生成一张小测试图片
        img = Image.new("RGB", (100, 100), color="red")
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        transport = ASGITransport(app=app)
        with patch.object(_api_module, "get_detector", return_value=mock_detector):
            async with AsyncClient(transport=transport, base_url="http://test") as ac:
                resp = await ac.post(
                    "/api/detect",
                    files={"file": ("card.png", buf, "image/png")},
                )

        data = resp.json()
        assert resp.status_code == 200, f"Expected 200 but got {resp.status_code}: {data}"
        assert data["success"] is True
        assert data["count"] == 1
        assert data["cards"][0]["rank"] == "A"
        assert data["cards"][0]["suit"] == "s"
        assert "process_time" in data
