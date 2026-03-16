# 扑克牌识别微信小程序 / Poker Card Recognition WeChat Mini Program

> **English summary:** This project is a **poker card recognition system** that uses **YOLOv8** (a real-time object detection model) to identify all 52 playing cards laid on a table, ordered left-to-right. It consists of a **Python FastAPI backend** (runs inference with a YOLO model) and a **WeChat Mini Program frontend** (lets users take a photo or upload an image and displays the detected cards).

基于 YOLOv8 的扑克牌智能识别系统，可识别52张扑克牌在桌面上的排列，按从左到右顺序输出。

## 项目结构 / Project Structure

```
poker-card-recognition/
├── backend/                 # Python 后端服务 / Python backend service
│   ├── model/              # YOLO 模型文件 / YOLO model weights (.pt)
│   ├── api.py              # FastAPI 接口 / REST API endpoints
│   ├── detect.py           # 识别核心逻辑 / Core detection logic (YOLO inference)
│   ├── config.py           # 配置文件 / Configuration (model path, thresholds, mappings)
│   ├── utils.py            # 工具函数（排序、绘图）/ Utility functions (sorting, drawing)
│   ├── train.py            # 模型训练脚本 / Model training script
│   └── test_detect.py      # 环境检查脚本 / Environment check script
├── miniprogram/            # 微信小程序 / WeChat Mini Program frontend
│   ├── pages/              # 页面 / Pages
│   │   ├── index/          # 首页（上传图片）/ Home page (upload/capture image)
│   │   └── result/         # 结果展示页 / Results display page
│   └── app.js              # 小程序入口 / Mini Program entry point
├── docs/                   # 文档 / Documentation
│   └── train_poker_model_colab.ipynb  # Google Colab 训练笔记本
├── requirements.txt        # Python 依赖 / Python dependencies
└── README.md
```

## 技术栈

| 组件 | 技术方案 |
|------|----------|
| 目标检测 | YOLOv8 (Ultralytics) |
| 后端框架 | FastAPI |
| 小程序 | 微信小程序原生框架 |
| 部署 | Docker (可选) |

## 快速开始

### 1. 后端服务

```bash
cd backend

# 安装依赖
pip install -r ../requirements.txt

# 下载模型（首次运行自动下载）
# 模型来源：Roboflow / CSDN 训练好的 YOLOv8 模型

# 启动服务
python api.py
```

### 2. 微信小程序

1. 用微信开发者工具打开 `miniprogram` 目录
2. 修改 `utils/config.js` 中的后端 API 地址
3. 点击编译运行

## 识别类别

52个类别：A-K × 4花色（♠♥♣♦）

```
花色编码：
s = Spades (黑桃)
h = Hearts (红心)
c = Clubs (梅花)
d = Diamonds (方块)

类别命名：As, Ah, Ac, Ad, 2s, 2h, ..., Ks, Kh, Kc, Kd
```

## API 接口

### POST /api/detect

上传图片进行扑克牌识别

**请求：**
- Content-Type: multipart/form-data
- 参数: file (图片文件)

**响应：**
```json
{
  "success": true,
  "cards": [
    {"rank": "A", "suit": "s", "name": "黑桃A", "confidence": 0.98},
    {"rank": "10", "suit": "h", "name": "红心10", "confidence": 0.95},
    ...
  ],
  "count": 52,
  "process_time": 0.35
}
```

## 模型资源

### 数据集
- [Roboflow - Poker Cards](https://universe.roboflow.com/) 搜索 "poker cards"
- [CSDN - YOLOv12扑克牌数据集](https://download.csdn.net/download/weixin_51154380/90947448)

### 预训练模型
- 从 Roboflow 下载训练好的 YOLOv8 模型
- 或使用 CSDN 提供的 .pt 模型文件

## 开发计划

- [x] 项目结构搭建
- [x] 后端 YOLO 识别服务
- [x] 从左到右排序逻辑
- [x] 微信小程序前端
- [x] 测试与优化

## License

MIT
