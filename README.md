# 🤚 Gesture-Controlled Robot Car

A touch-free robot car controlled entirely by hand gestures. A laptop webcam tracks finger count in real time using MediaPipe, publishes movement commands over MQTT, and an ESP32 drives the motors through an L298N driver — no remote, no app, no physical controller.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-ESP32%20%7C%20Python-orange)

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Features](#-features)
- [System Architecture](#️-system-architecture)
- [Hardware Requirements](#-hardware-requirements)
- [Software Requirements](#-software-requirements)
- [Installation Guide](#-installation-guide)
- [Configuration](#️-configuration)
- [Usage](#-usage)
- [Gesture Mapping](#-gesture-mapping)
- [File Structure](#-file-structure)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#️-roadmap)
- [License](#-license)

---

## 🎯 Project Overview

This project replaces traditional remote/app-based robot control with **computer-vision-driven gesture control**. A webcam feed is processed on a laptop using MediaPipe's Hand Landmarker to count extended fingers, which are mapped to drive commands and published over MQTT to an ESP32-powered robot car.

The system consists of:

1. **Vision layer (Python)** — captures webcam frames, detects hand landmarks, counts fingers
2. **Messaging layer (MQTT / Mosquitto)** — lightweight pub-sub broker relaying commands over WiFi
3. **Robot layer (ESP32 + L298N)** — subscribes to commands and drives two DC motors accordingly

---

## ✨ Features

- 👆 Real-time finger-count detection using MediaPipe Hand Landmarker
- 📡 Fully wireless control over WiFi + MQTT (no physical tether)
- ⚡ Low-latency command dispatch with debounce/cooldown logic
- 🔧 PWM-based speed control via L298N ENA/ENB channels
- 🖥️ On-screen live overlay of detected gesture and resulting action
- 🔌 Decoupled architecture — swap the input method (camera, glove, app) without touching robot-side code

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                  GESTURE-CONTROLLED ROBOT CAR                    │
└─────────────────────────────────────────────────────────────────┘

   ┌──────────────┐      ┌───────────────┐      ┌────────────────┐
   │   Webcam     │─────▶│   MediaPipe   │─────▶│  Finger Count   │
   │  (Laptop)    │      │ Hand Landmark │      │   Classifier    │
   └──────────────┘      └───────────────┘      └────────────────┘
                                                          │
                                                          ▼
                                                 ┌────────────────┐
                                                 │  MQTT Publish  │
                                                 │ (Mosquitto)    │
                                                 └────────────────┘
                                                          │
                                                       WiFi
                                                          │
                                                          ▼
                                                 ┌────────────────┐
                                                 │  ESP32 (Bot)   │
                                                 │  MQTT Subscribe│
                                                 └────────────────┘
                                                          │
                                                          ▼
                                                 ┌────────────────┐
                                                 │  L298N Driver  │
                                                 │  → DC Motors   │
                                                 └────────────────┘
```

---

## 🔧 Hardware Requirements

| Component | Quantity | Purpose |
|---|---|---|
| ESP32 DevKit | 1 | Main robot controller |
| L298N Motor Driver Module | 1 | Dual DC motor driver |
| BO/Geared DC Motors | 2 | Drive wheels |
| Caster wheel | 1 | Rear support wheel |
| Robot chassis | 1 | Frame |
| 7.4V Li-ion battery pack (2S) | 1 | Motor power (separate from ESP32 power) |
| Jumper wires | Multiple | Connections |
| USB cable | 1 | ESP32 programming/power |
| Laptop with webcam | 1 | Vision processing + MQTT broker |

### Pin Configuration (ESP32)

```
ESP32 Pin Configuration:
├─ GPIO32  : L298N ENA (left motor speed, PWM)
├─ GPIO33  : L298N ENB (right motor speed, PWM)
├─ GPIO26  : L298N IN1
├─ GPIO27  : L298N IN2
├─ GPIO14  : L298N IN3
├─ GPIO25  : L298N IN4
└─ GND     : Common ground with L298N and battery
```

---

## 💻 Software Requirements

### Python (vision + MQTT publisher)
- Python 3.9+
- `mediapipe`
- `opencv-python`
- `paho-mqtt`

### Arduino (ESP32 firmware)
- Arduino IDE 2.0+
- Board: **ESP32 Dev Module** (via Espressif board manager)
- Library: **PubSubClient** (Nick O'Leary)

### Broker
- **Mosquitto MQTT Broker** (runs locally on the laptop)

---

## 📦 Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/Iniyan-philomath/gesture-controlled-robot-car.git
cd gesture-controlled-robot-car
```

### Step 2: Install Python Dependencies

```bash
pip install -r python/requirements.txt
```

### Step 3: Download the MediaPipe Hand Landmarker Model

```bash
curl.exe -L -o python/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

### Step 4: Install and Start Mosquitto Broker

- Download from [mosquitto.org/download](https://mosquitto.org/download/)
- Install with default settings (installs as a Windows service, auto-starts)
- Verify it's running:
```bash
sc.exe query mosquitto
```

### Step 5: Flash the ESP32 (Bot)

1. Open `arduino/bot_esp32/bot_esp32.ino` in Arduino IDE
2. Install the **PubSubClient** library via Library Manager
3. Update WiFi credentials and broker IP (see [Configuration](#️-configuration))
4. Select **Tools → Board → ESP32 Dev Module**
5. Select the correct COM port
6. Click Upload

---

## ⚙️ Configuration

### WiFi & MQTT (Arduino — `bot_esp32.ino`)

```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* mqtt_server = "192.168.x.x";  // your laptop's IP
```

### MQTT Broker (Python — `gesture_bot.py`)

```python
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "gesturebot/command"
```

### Gesture Sensitivity

Adjust detection confidence in `gesture_bot.py` if gestures aren't registering reliably:

```python
min_hand_detection_confidence=0.6,
min_tracking_confidence=0.5
```

---

## 🚀 Usage

1. Ensure Mosquitto broker is running (auto-starts as a service)
2. Power on the robot's ESP32 — confirm WiFi + MQTT connection via Serial Monitor (115200 baud)
3. Run the gesture detection script:
```bash
python python/gesture_bot.py
```
4. Show gestures to the webcam (see [Gesture Mapping](#-gesture-mapping) below)
5. Press `q` to quit the script

---

## ✋ Gesture Mapping

| Gesture | Fingers Shown | Action |
|---|---|---|
| ☝️ | 1 finger | Forward |
| ✌️ | 2 fingers | Right turn |
| 🤟 | 3 fingers | Left turn |
| 🖐️ | 4 fingers | Reverse |
| ✊ | Closed fist | Stop |

---

## 📂 File Structure

```
gesture-controlled-robot-car/
├── arduino/
│   └── bot_esp32/
│       └── bot_esp32.ino          # ESP32 motor controller + MQTT subscriber
│
├── python/
│   ├── gesture_bot.py             # Webcam capture + MediaPipe + MQTT publisher
│   └── requirements.txt           # Python dependencies
│
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🔍 Troubleshooting

### ESP32 upload fails / "Wrong boot mode detected"

```
Solution:
1. Click Upload in Arduino IDE
2. When "Connecting..." appears, hold BOOT button
3. Release BOOT once "Writing at 0x..." starts
4. Lower upload speed to 115200 if issue persists
```

### mosquitto_pub / mosquitto_sub not recognized

```
Solution:
1. Add C:\Program Files\mosquitto to system PATH
2. Close and reopen terminal after editing PATH
3. Verify with: mosquitto_sub -h localhost -t gesturebot/command -v
```

### MediaPipe model fails with "Unable to open zip archive"

```
Solution:
1. Model file likely corrupted/incomplete during download
2. Delete and redownload using curl.exe -L (not PowerShell's curl alias)
3. Confirm file size is ~7-8 MB before running the script
```

### Bot doesn't respond to MQTT commands

```
Solution:
1. Confirm ESP32 and laptop are on the same WiFi network
2. Test manually: mosquitto_pub -h localhost -t gesturebot/command -m "forward"
3. Check Serial Monitor for "connected" MQTT status
4. Verify mqtt_server IP matches laptop's current IP (ipconfig)
```

---

## 🗺️ Roadmap

- [ ] Differential-speed curved turns (simultaneous forward + turn)
- [ ] Continuous speed control from gesture distance/scale
- [ ] Mobile app fallback control
- [ ] Obstacle avoidance with ultrasonic sensor
- [ ] On-board camera (remove laptop dependency)

---

## 📝 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Google MediaPipe](https://developers.google.com/mediapipe) — hand landmark detection
- [Eclipse Mosquitto](https://mosquitto.org/) — MQTT broker
- [Espressif Systems](https://www.espressif.com/) — ESP32 platform

---

**Built by Iniyan — Second-year EEE student, Saranathan College of Engineering**
