# -*- coding: utf-8 -*-
"""
测试脚本 - 验证环境和模型
"""

import os
import sys

def check_environment():
    """检查运行环境"""
    print("=" * 50)
    print("扑克牌识别系统 - 环境检查")
    print("=" * 50)

    # 检查Python版本
    python_version = sys.version
    print(f"\n✓ Python版本: {python_version}")

    # 检查依赖包
    print("\n检查依赖包...")
    packages = [
        'cv2',  # opencv-python
        'numpy',
        'PIL',  # pillow
        'ultralytics',
        'fastapi',
        'uvicorn'
    ]

    missing_packages = []
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"  ✓ {pkg}")
        except ImportError:
            print(f"  ✗ {pkg} [未安装]")
            missing_packages.append(pkg)

    if missing_packages:
        print(f"\n缺少依赖包，请运行:")
        print(f"  pip install -r requirements.txt")

    # 检查模型文件
    print("\n检查模型文件...")
    model_path = "model/poker-cards-yolov8.pt"
    if os.path.exists(model_path):
        print(f"  ✓ 模型文件存在: {model_path}")
    else:
        print(f"  ✗ 模型文件不存在: {model_path}")
        print("\n请下载模型文件:")
        print("  方式1: Roboflow Universe 搜索 'poker cards'")
        print("  方式2: CSDN: https://download.csdn.net/download/weixin_51154380/90947448")
        print("  下载后放到 backend/model/ 目录")

    print("\n" + "=" * 50)

    if not missing_packages and os.path.exists(model_path):
        print("✓ 环境检查通过！可以运行服务:")
        print("  python backend/api.py")
        return True
    else:
        print("✗ 请先解决上述问题")
        return False


if __name__ == "__main__":
    check_environment()
