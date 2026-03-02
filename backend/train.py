# -*- coding: utf-8 -*-
"""
扑克牌识别模型训练脚本
使用 Roboflow 数据集训练 YOLOv8 模型
"""

from ultralytics import YOLO
import os

def train_poker_model(
    data_path: str = "poker-cards/data.yaml",
    model_size: str = "s",  # n=最快, s=平衡, m=精度高
    epochs: int = 50
):
    """
    训练扑克牌识别模型

    Args:
        data_path: 数据集 yaml 文件路径
        model_size: 模型大小 (n, s, m, l, x)
        epochs: 训练轮数
    """
    # 加载预训练模型
    model = YOLO(f'yolov8{model_size}.pt')

    # 开始训练
    results = model.train(
        data=data_path,
        epochs=epochs,
        imgsz=640,
        batch=16,
        name=f'poker_cards_{model_size}',
        patience=10,  # 早停
        save=True,
        plots=True
    )

    # 验证模型
    metrics = model.val()

    # 导出模型
    model.export(format='onnx')

    print(f"\n训练完成！")
    print(f"最佳模型保存在: runs/detect/poker_cards_{model_size}/weights/best.pt")
    print(f"请将 best.pt 复制到 model/ 目录，重命名为 poker-cards-yolov8.pt")


if __name__ == "__main__":
    # 使用方法：
    # 1. 从 Roboflow 下载扑克牌数据集（YOLOv8格式）
    # 2. 解压到当前目录，确保 data.yaml 路径正确
    # 3. 运行此脚本

    print("请先完成以下步骤：")
    print("1. 访问 https://universe.roboflow.com")
    print("2. 搜索 'playing cards' 或 'poker cards'")
    print("3. 选择一个数据集，点击 Download Dataset")
    print("4. 格式选择 YOLO v8，下载并解压")
    print("5. 修改下面的 data_path 指向解压后的 data.yaml")
    print("\n然后运行: python train.py")

    # 取消下面的注释开始训练
    # train_poker_model(data_path="your-dataset-path/data.yaml", model_size="s")
