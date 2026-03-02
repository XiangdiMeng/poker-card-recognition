# -*- coding: utf-8 -*-
"""
FastAPI 接口 - 扑克牌识别服务
"""

import os
import time
from io import BytesIO
from typing import List

import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
import numpy as np

import config
from detect import CardDetector, sort_cards_left_to_right

# 创建 FastAPI 应用
app = FastAPI(
    title="扑克牌识别API",
    description="基于YOLOv8的52张扑克牌识别服务",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局检测器实例
detector = None


def get_detector():
    """获取检测器实例（懒加载）"""
    global detector
    if detector is None:
        detector = CardDetector()
    return detector


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "扑克牌识别API",
        "version": "1.0.0",
        "endpoints": {
            "/api/detect": "POST - 上传图片进行扑克牌识别",
            "/health": "GET - 健康检查"
        }
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok", "model_loaded": detector is not None}


@app.post("/api/detect")
async def detect_cards(file: UploadFile = File(...)):
    """
    上传图片进行扑克牌识别

    Args:
        file: 上传的图片文件

    Returns:
        {
            "success": true,
            "cards": [
                {
                    "rank": "A",
                    "suit": "s",
                    "name": "黑桃A",
                    "symbol": "A♠",
                    "confidence": 0.98,
                    "position": {"x": 100, "y": 200}
                },
                ...
            ],
            "count": 52,
            "process_time": 0.35
        }
    """
    # 验证文件类型
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")

    try:
        # 读取图片
        contents = await file.read()
        image = Image.open(BytesIO(contents))

        # 转换为OpenCV格式 (BGR)
        image_cv = cv2_pil_to_cv2(image)

        # 开始识别
        start_time = time.time()
        det = get_detector()
        cards = det.detect(image_cv)
        process_time = time.time() - start_time

        # 按从左到右排序
        sorted_cards = sort_cards_left_to_right(cards)

        # 格式化输出
        result_cards = []
        for i, card in enumerate(sorted_cards):
            result_cards.append({
                "index": i + 1,
                "rank": card["rank"],
                "suit": card["suit"],
                "name": card["name"],
                "symbol": card["symbol"],
                "confidence": round(card["confidence"], 3),
                "position": {
                    "x": int(card["center"][0]),
                    "y": int(card["center"][1])
                },
                "bbox": [int(v) for v in card["bbox"]]
            })

        return {
            "success": True,
            "cards": result_cards,
            "count": len(result_cards),
            "process_time": round(process_time, 3)
        }

    except FileNotFoundError as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
                "message": "模型文件未找到，请下载模型文件到 backend/model/ 目录"
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )


def cv2_pil_to_cv2(pil_image):
    """将PIL图像转换为OpenCV格式"""
    if pil_image.mode != "RGB":
        pil_image = pil_image.convert("RGB")
    cv2_image = np.array(pil_image)
    # RGB -> BGR
    cv2_image = cv2_image[:, :, ::-1]
    return cv2_image


def main():
    """启动服务"""
    uvicorn.run(
        "api:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True
    )


if __name__ == "__main__":
    main()
