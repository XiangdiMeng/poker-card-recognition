# Poker Card Recognition — WeChat Mini Program

[中文](./README.md) | English

An end-to-end poker card recognition system powered by **YOLOv8**. Users take a photo (or upload an image) of playing cards spread on a table via a WeChat Mini Program; the AI backend detects all cards and returns them **sorted from left to right**.

## What Is This Project?

This project consists of two parts:

1. **WeChat Mini Program (front-end)**: The user selects or photographs an image of playing cards, taps "Start Recognition", and the app uploads the image to the backend. The result page then displays every detected card's name, suit symbol, confidence score, and its left-to-right position.

2. **FastAPI Backend**: Receives the uploaded image, runs a fine-tuned YOLOv8 model for object detection, parses each detection into a standard card format (rank + suit), sorts cards by their horizontal centre coordinate, and returns a structured JSON response.

### Typical Use Cases

- **Board game assistant** — quickly log hand or table card information
- **Poker training** — record practice deals automatically
- **Competitive analysis** — auto-capture card layouts during events

## System Architecture

```
User's Phone (WeChat Mini Program)
    │  ① Choose photo / take a picture
    │  ② POST /api/detect  multipart/form-data
    ▼
FastAPI Backend (Python)
    │  ③ Read image with PIL → convert to BGR numpy array
    │  ④ YOLOv8 inference (confidence ≥ 0.5)
    │  ⑤ Parse class name (rank + suit)
    │  ⑥ Sort cards by centre-x from left to right
    │  ⑦ Return JSON result
    ▼
Mini Program Result Page
    └─ Display card list (symbol, Chinese name, confidence)
```

## Project Structure

```
poker-card-recognition/
├── backend/                 # Python backend
│   ├── model/              # YOLO model weights (download separately)
│   ├── api.py              # FastAPI routes and entry point
│   ├── detect.py           # CardDetector class + sorting logic
│   ├── config.py           # Model path, suit/rank mappings, etc.
│   ├── train.py            # Model training script (optional)
│   └── test_detect.py      # Environment & model check script
├── miniprogram/            # WeChat Mini Program
│   ├── pages/
│   │   ├── index/          # Home page: upload/photo + trigger recognition
│   │   └── result/         # Result page: card list + statistics
│   ├── app.js / app.json / app.wxss
│   └── sitemap.json
├── docs/                   # Docs & Colab training notebook
│   └── train_poker_model_colab.ipynb
├── requirements.txt        # Python dependencies
└── README.md               # Chinese README
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Object Detection | YOLOv8 (Ultralytics ≥ 8.0) |
| Backend Framework | FastAPI + Uvicorn |
| Image Processing | OpenCV + Pillow + NumPy |
| Front-end | WeChat Mini Program (native) |
| Deployment | Direct run / Docker (optional) |

## Quick Start

### Prerequisites

- Python 3.8+
- WeChat DevTools (to run the mini program)
- A YOLOv8 poker-card model file (`.pt`) — see **Model Resources** below

### 1. Backend

```bash
# Clone the repo
git clone https://github.com/XiangdiMeng/poker-card-recognition.git
cd poker-card-recognition

# Install Python dependencies
pip install -r requirements.txt

# Place the downloaded model at:
# backend/model/poker-cards-yolov8.pt

# (Optional) Check the environment
python backend/test_detect.py

# Start the backend (listens on 0.0.0.0:8000 by default)
python backend/api.py
```

Once running:
- Root info: [http://localhost:8000](http://localhost:8000)
- Interactive Swagger docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. WeChat Mini Program

1. Open **WeChat DevTools** and import the `miniprogram` directory.
2. Update the backend API URL in the mini program configuration to match your server address (e.g. `http://192.168.x.x:8000`).
3. Click **Compile** and preview in the simulator or on a real device.

## Card Categories

52 categories: 13 ranks × 4 suits.

| Symbol | Code | English |
|--------|------|---------|
| ♠ | s | Spades |
| ♥ | h | Hearts |
| ♣ | c | Clubs |
| ♦ | d | Diamonds |

Example class names: `As` (Ace of Spades), `10h` (Ten of Hearts), `Kd` (King of Diamonds).

The model supports multiple class-name formats; `detect.py` parses them automatically:

| Format | Example |
|--------|---------|
| `<rank><suit>` | `As`, `10c`, `Kh` |
| `<rank>_<Suit>` | `A_Spades`, `10_Clubs` |
| `<rank> of <Suit>` | `Ace of Spades`, `10 of Clubs` |

## API Reference

### `GET /`

Returns basic API information.

### `GET /health`

Health check — returns service status and whether the model is loaded.

### `POST /api/detect`

Upload an image for poker card recognition.

**Request**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file` | `File` | Image file (jpg, png, etc.) |

**Success response example**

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

**Error response example**

```json
{
  "success": false,
  "error": "Model file not found: model/poker-cards-yolov8.pt",
  "message": "Model file missing. Please download it to the backend/model/ directory."
}
```

## Model Resources

### Datasets

- [Roboflow Universe](https://universe.roboflow.com/) — search "playing cards" or "poker cards", download in YOLOv8 format
- [CSDN Poker Card Dataset](https://download.csdn.net/download/weixin_51154380/90947448)

### Pre-trained Weights

Download a `.pt` model file from Roboflow or CSDN, place it in `backend/model/`, and rename it to `poker-cards-yolov8.pt`.

### Train Your Own Model (Optional)

See `docs/train_poker_model_colab.ipynb` for a step-by-step guide on training with Google Colab, or run the local training script:

```bash
# First download a YOLOv8-format dataset from Roboflow and extract it
python backend/train.py
```

## Roadmap

- [x] Project scaffolding
- [x] FastAPI backend with YOLO inference endpoint
- [x] Card class-name parser (supports multiple naming formats)
- [x] Left-to-right sorting logic
- [x] WeChat Mini Program (upload page + result page)
- [x] Environment check script
- [x] Colab training notebook
- [ ] Release model weights
- [ ] Docker one-click deployment
- [ ] Unit tests & CI

## License

MIT
