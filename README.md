# Wildlife Intrusion Detection & Alert System

Real-time detection and tracking of wild animals near forest boundaries, with automated email alerts and a hardware alert bridge for on-site notification.

## Problem Statement

Human-wildlife conflict near forest boundaries (crop damage, livestock loss, human injury) often goes unnoticed until it's too late, because boundary areas aren't continuously monitored by people. This project builds an automated pipeline that watches camera footage, detects and tracks wild animals (tiger, lion, leopard, elephant, etc.) in real time, and immediately notifies forest officials — both digitally (email) and physically (a local hardware alert) — so intrusions can be acted on as they happen rather than discovered after the fact.

## My Contribution

The vision pipeline (`vision/`) builds on the open-source [YOLOv8-DeepSORT-Object-Tracking](https://github.com/MuhammadMoinFaisal/YOLOv8-DeepSORT-Object-Tracking) framework (GPL-3.0). On top of that base, this project adds:

- **Custom-trained animal detector**: fine-tuned YOLOv8 on a curated wildlife dataset (see [Results](#results) below), rather than the stock COCO/vehicle classes.
- **Detection instrumentation**: per-frame confidence logging and CSV export of tracked detections (`predict2.py`), used downstream by the alerting system.
- **Label pipeline**: `convert_labels.py` converts Roboflow segmentation-polygon labels into YOLO bounding-box format for training.
- **Automated email alerting** (`alerts/email_alert.py`): sends an SMTP notification to forest officials when an intrusion is detected.
- **Embedded hardware bridge** (`embedded/arduino_serial.py`): reads detected-animal events and streams them to an Arduino over serial, driving a local physical alert.

## Results

Evaluated on the held-out validation split of the custom wildlife dataset:

| Metric | Value |
|---|---|
| Precision | 89.67% |
| Recall | 0.85 |
| F1 Score | 0.74 |
| mAP@0.5 | 0.784 |

## Repository Structure

```
vision/       YOLOv8 detection + DeepSORT tracking pipeline
embedded/     Arduino serial bridge for physical/on-site alerts
alerts/       Email (SMTP) notification module
docs/         Architecture diagram + demo (added separately, see docs/README.md)
```

Note: `embedded/` currently contains only the Python-side serial bridge. The Arduino sketch (`.ino`) that runs on the board itself is not included in this repo.

## Setup

### 1. Clone and install dependencies

```bash
git clone <this-repo-url>
cd wildlife-detection-system
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
pip install -e vision/
```

### 2. Get the dataset and weights

This repo does not include the raw dataset or trained model weights.

- Dataset: [Animal Detection YOLOv8 (Roboflow)](https://universe.roboflow.com/class-bmrn6/animal-detection-yolov8/dataset/4) — download and place it at `vision/ultralytics/yolo/v8/detect/Animal-detection-yolov8-4/`, matching the layout referenced in `data.yaml`.
- Weights: train your own with `train.py`, or supply a `.pt` checkpoint of your own.

### 3. Configure email alerts

```bash
cp .env.example .env
# edit .env with your sender/receiver addresses and a Gmail App Password
```

`alerts/email_alert.py` reads `ALERT_SENDER_EMAIL`, `ALERT_RECEIVER_EMAIL`, and `ALERT_SENDER_APP_PASSWORD` from the environment — never commit real credentials.

### 4. Run detection + tracking

```bash
cd vision/ultralytics/yolo/v8/detect
python predict.py model=<path-to-weights>.pt source=<video-or-stream>
```

### 5. (Optional) Arduino alert bridge

```bash
cd embedded
python arduino_serial.py
```

Update the `port` argument in `ArduinoCommunicator` to match your board's serial port.

## Acknowledgments

- Base detection/tracking framework: [MuhammadMoinFaisal/YOLOv8-DeepSORT-Object-Tracking](https://github.com/MuhammadMoinFaisal/YOLOv8-DeepSORT-Object-Tracking) (GPL-3.0)
- Tracking: [DeepSORT](https://github.com/nwojke/deep_sort) (via the ZQPei/deep_sort_pytorch implementation bundled in `vision/`)
- Dataset: [Animal Detection YOLOv8, Roboflow Universe](https://universe.roboflow.com/class-bmrn6/animal-detection-yolov8/dataset/4)

## License

GPL-3.0 — see [LICENSE](LICENSE). Required because this project builds on and redistributes modified GPL-3.0-licensed code from the base YOLOv8 framework above.
