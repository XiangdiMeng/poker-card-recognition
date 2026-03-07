# 扑克牌识别微信小程序

[English](./README_EN.md) | 中文

基于 **YOLOv8** 的扑克牌智能识别系统：用户通过微信小程序拍照或上传图片，后端 AI 模型自动检测桌面上的全部扑克牌，并**按从左到右的顺序**输出识别结果。

## 这个项目是什么？

本项目是一个端到端的扑克牌识别应用，由以下两个部分组成：

1. **微信小程序（前端）**：用户拍摄或从相册选取一张摆有扑克牌的图片，点击"开始识别"后将图片上传到后端，并在结果页面展示每张牌的名称、花色、置信度及从左到右的排列顺序。

2. **FastAPI 后端（后端）**：接收图片，调用经过微调的 YOLOv8 模型进行目标检测，将检测到的每张扑克牌按 x 坐标从左到右排序后返回结构化 JSON 数据。

### 典型使用场景

- 桌游辅助：快速录入手牌或牌面信息
- 扑克培训：辅助记录练习牌局
- 竞技分析：自动采集赛场牌面数据

## 系统架构

```
用户手机（微信小程序）
    │  ① 选图 / 拍照
    │  ② POST /api/detect  multipart/form-data
    ▼
FastAPI 后端（Python）
    │  ③ PIL 读取图片 → 转 BGR numpy 数组
    │  ④ YOLOv8 推理（置信度 ≥ 0.5）
    │  ⑤ 解析类别名称（rank + suit）
    │  ⑥ 按中心点 x 坐标从左到右排序
    │  ⑦ 返回 JSON 结果
    ▼
小程序结果页
    └─ 展示卡片列表（含花色符号、中文名称、置信度）
```

## 项目结构

```
poker-card-recognition/
├── backend/                 # Python 后端服务
│   ├── model/              # YOLO 模型文件（需手动下载，见下文）
│   ├── api.py              # FastAPI 路由与入口
│   ├── detect.py           # CardDetector 类 + 排序逻辑
│   ├── config.py           # 模型路径、花色/点数映射等配置
│   ├── train.py            # 模型训练脚本（可选）
│   └── test_detect.py      # 环境与模型检查脚本
├── miniprogram/            # 微信小程序
│   ├── pages/
│   │   ├── index/          # 首页：上传/拍照 + 触发识别
│   │   └── result/         # 结果页：卡片列表 + 统计
│   ├── app.js / app.json / app.wxss
│   └── sitemap.json
├── docs/                   # 文档与 Colab 训练笔记本
│   └── train_poker_model_colab.ipynb
├── requirements.txt        # Python 依赖
└── README.md
```

## 技术栈

| 组件 | 技术方案 |
|------|----------|
| 目标检测 | YOLOv8 (Ultralytics ≥ 8.0) |
| 后端框架 | FastAPI + Uvicorn |
| 图像处理 | OpenCV + Pillow + NumPy |
| 前端 | 微信小程序原生框架 |
| 部署 | 直接运行 / Docker（可选） |

## 快速开始

### 前置条件

- Python 3.8+
- 微信开发者工具（运行小程序）
- YOLOv8 扑克牌模型文件（`.pt` 格式，见"模型资源"一节）

### 1. 后端服务

```bash
# 克隆项目
git clone https://github.com/XiangdiMeng/poker-card-recognition.git
cd poker-card-recognition

# 安装 Python 依赖
pip install -r requirements.txt

# 将下载好的模型放到指定目录
# 路径：backend/model/poker-cards-yolov8.pt

# 检查环境（可选）
python backend/test_detect.py

# 启动后端服务（默认监听 0.0.0.0:8000）
python backend/api.py
```

服务启动后访问 [http://localhost:8000](http://localhost:8000) 可查看 API 根路径信息；
访问 [http://localhost:8000/docs](http://localhost:8000/docs) 查看 Swagger 交互文档。

### 2. 微信小程序

1. 打开**微信开发者工具**，导入 `miniprogram` 目录。
2. 在小程序代码中找到后端 API 地址配置，将其修改为你的后端服务地址（如 `http://192.168.x.x:8000`）。
3. 点击**编译**，在模拟器或真机上预览。

## 识别类别

共 52 个类别：13 点数 × 4 花色。

| 花色符号 | 代码 | 中文 | 英文 |
|---------|------|------|------|
| ♠ | s | 黑桃 | Spades |
| ♥ | h | 红心 | Hearts |
| ♣ | c | 梅花 | Clubs |
| ♦ | d | 方块 | Diamonds |

类别命名示例：`As`（黑桃A）、`10h`（红心10）、`Kd`（方块K）

模型支持多种类别名格式，`detect.py` 会自动解析：

| 格式 | 示例 |
|------|------|
| `<rank><suit>` | `As`, `10c`, `Kh` |
| `<rank>_<Suit>` | `A_Spades`, `10_Clubs` |
| `<rank> of <Suit>` | `Ace of Spades`, `10 of Clubs` |

## API 接口

### `GET /`

返回 API 基本信息。

### `GET /health`

健康检查，返回服务状态及模型是否已加载。

### `POST /api/detect`

上传图片进行扑克牌识别。

**请求**

| 参数 | 类型 | 说明 |
|------|------|------|
| `file` | `File` | 图片文件（jpg / png 等） |

**成功响应示例**

```json
{
  "success": true,
  "cards": [
    {
      "index": 1,
      "rank": "A",
      "suit": "s",
      "name": "黑桃A",
      "symbol": "A♠",
      "confidence": 0.983,
      "position": {"x": 120, "y": 240},
      "bbox": [80, 200, 160, 280]
    },
    {
      "index": 2,
      "rank": "10",
      "suit": "h",
      "name": "红心10",
      "symbol": "10♥",
      "confidence": 0.951,
      "position": {"x": 310, "y": 245},
      "bbox": [270, 205, 350, 285]
    }
  ],
  "count": 2,
  "process_time": 0.35
}
```

**失败响应示例**

```json
{
  "success": false,
  "error": "模型文件不存在: model/poker-cards-yolov8.pt",
  "message": "模型文件未找到，请下载模型文件到 backend/model/ 目录"
}
```

## 模型资源

### 数据集

- [Roboflow Universe](https://universe.roboflow.com/) — 搜索 "playing cards" 或 "poker cards"，选择 YOLOv8 格式下载
- [CSDN 扑克牌数据集](https://download.csdn.net/download/weixin_51154380/90947448)

### 预训练模型

从 Roboflow 或 CSDN 下载训练好的 `.pt` 模型文件，放到 `backend/model/` 目录，重命名为 `poker-cards-yolov8.pt`。

### 自行训练（可选）

参考 `docs/train_poker_model_colab.ipynb` 在 Google Colab 上使用 Roboflow 数据集训练，或直接运行 `backend/train.py`：

```bash
# 先从 Roboflow 下载 YOLOv8 格式数据集并解压
python backend/train.py
```

## 开发计划

- [x] 项目结构搭建
- [x] FastAPI 后端与 YOLO 推理接口
- [x] 扑克牌类别解析（支持多种命名格式）
- [x] 从左到右排序逻辑
- [x] 微信小程序前端（上传页 + 结果展示页）
- [x] 环境检查脚本
- [x] Colab 训练笔记本
- [ ] 模型权重文件发布
- [ ] Docker 一键部署
- [ ] 单元测试与 CI

## License

MIT
