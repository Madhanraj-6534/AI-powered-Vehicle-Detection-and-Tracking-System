# 🚗 Vehicle Detection System

Real-time vehicle detection and tracking using **YOLOv8 + ByteTrack + OpenCV**, built with **Streamlit**.

---

## Features

| Feature | Details |
|---|---|
| 🎯 Detection | YOLOv8 (nano / small / medium / large) |
| 🔁 Tracking | ByteTrack multi-object tracker |
| 📹 Video input | Upload MP4, AVI, MOV, MKV, WebM |
| 📷 Live camera | Real-time webcam detection |
| 📊 Analytics | Interactive Plotly charts, CSV export |
| 🗄️ Storage | SQLite – persistent session history |
| 🎨 UI | Professional light theme, fully responsive |

---

## Quick Start

### 1. Prerequisites

- **Python 3.10** (recommended)
- A webcam (optional, for live camera mode)

### 2. Install dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

> **Note:** `ultralytics` will automatically download the YOLOv8 model weights
> on first use (~6 MB for nano). An internet connection is required the first time.

### 3. Run the app

```bash
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Project Structure

```
vehicle_detection/
├── app.py                     # Main Streamlit entry point
├── requirements.txt
├── .streamlit/
│   └── config.toml            # Theme & server settings
├── pages/
│   ├── home.py                # Dashboard
│   ├── video_detection.py     # Upload & detect
│   ├── live_camera.py         # Webcam detection
│   ├── analytics.py           # Charts & export
│   └── settings.py            # Config & DB management
├── utils/
│   ├── database.py            # SQLite CRUD
│   ├── detector.py            # YOLOv8 + ByteTrack wrapper
│   ├── helpers.py             # Frame utils, formatting
│   └── styles.py              # Global CSS injection
├── data/
│   └── detections.db          # Auto-created on first run
└── models/                    # Downloaded model weights cache
```

---

## Detection Classes

Cars, Motorcycles, Buses, Trucks, Bicycles (COCO dataset IDs 2, 3, 5, 7, 1).

---

## Mock Mode

If `ultralytics` is not installed or the YOLO model fails to load, the detector
automatically falls back to **mock mode** which generates synthetic bounding boxes.
This is useful for UI testing without a GPU.

---

## Configuration

All runtime settings (confidence threshold, IoU, model size, frame skip, etc.)
are available in the **sidebar** on each detection page.

Database is stored at `data/detections.db` and can be cleared from the **Settings** page.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Camera not found | Try Camera index 1 or 2 in Settings |
| CUDA out of memory | Switch to `yolov8n` or CPU mode |
| Slow processing | Increase "Process every N frames" slider |
| plotly not found | `pip install plotly pandas` |
