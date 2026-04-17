# 🚗 AutoBrake: Collision Avoidance System

An intelligent **real-time collision avoidance system** that combines **Computer Vision (YOLOv8)** and **Proximity Sensing (ESP32 + Ultrasonic Sensor)** to detect obstacles and automatically trigger braking.

---

## 🌟 Overview

AutoBrake is an end-to-end system that integrates:

* 📷 **ESP32-CAM live video streaming**
* 🤖 **YOLOv8 object detection (OpenCV pipeline)**
* 📡 **Sensor-based distance measurement (ESP32)**
* ⚡ **FastAPI + WebSocket backend for real-time communication**
* 📊 **Interactive dashboard with live feed & braking status**

The system continuously analyzes surroundings and decides whether to **warn or brake** based on real-time data.

---

## 🧠 Key Features

* 🔴 Real-time object detection using **YOLOv8 (Ultralytics)**
* 📡 Dual-layer safety using **Vision + Sensor fusion**
* ⚡ Low-latency communication using **WebSockets**
* 🎥 Live camera feed with bounding box overlays
* 🚨 Automatic braking logic (SAFE / WARNING / CRITICAL)
* 📊 Interactive dashboard with simulation + detection history
* 🧩 Modular backend architecture for scalability

---

## 🏗️ System Architecture

```
ESP32-CAM  --->  FastAPI Backend  --->  Web Dashboard
   │                │                    │
   │                │                    │
Video Stream     YOLOv8 + Logic     Live Visualization
   │                │                    │
Sensor Data ----> Decision Engine ---> UI Status
```

---

## 🔄 Workflow

1. ESP32-CAM streams video over Wi-Fi
2. Backend captures frames using OpenCV
3. YOLOv8 detects objects in real-time
4. ESP32 sends distance data (sensor input)
5. Backend fuses:

   * Vision detection
   * Distance threshold
6. System classifies state:

   * ✅ SAFE
   * ⚠️ WARNING
   * 🔴 CRITICAL
7. WebSocket sends data to dashboard
8. Dashboard updates:

   * Live video
   * Detection labels
   * Braking status
   * Simulation animation

---

## ⚙️ Tech Stack

### 🧠 AI / ML

* YOLOv8 (Ultralytics)
* OpenCV
* NumPy

### ⚙️ Backend

* FastAPI
* WebSockets
* Python (AsyncIO)

### 🌐 Frontend

* HTML, CSS, JavaScript
* Real-time UI updates

### 🔌 Hardware

* ESP32-CAM
* Ultrasonic Sensor (HC-SR04)
* Motor Driver (for braking simulation)

---

## 📁 Project Structure

```
AutoBrake/
│
├── backend/
│   ├── main.py          # FastAPI server
│   ├── vision.py        # YOLO + OpenCV pipeline
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│
├── README.md
├── requirements.txt
```

---

## 🚀 Setup Instructions

### 🔹 1. Clone Repository

```bash
git clone https://github.com/your-username/AutoBrake.git
cd AutoBrake
```

---

### 🔹 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 🔹 3. Update ESP32 Stream URL

In `vision.py`:

```python
self.cap = cv2.VideoCapture("http://<ESP32-IP>:81/stream")
```

---

### 🔹 4. Run Backend

```bash
uvicorn main:app --reload
```

---

### 🔹 5. Open Dashboard

Open `index.html` in browser.

---

## 📡 ESP32 Setup

* Upload ESP32-CAM streaming code
* Connect to Wi-Fi
* Note IP from Serial Monitor:

```
Camera Ready! Use 'http://192.168.x.x'
```

* Ensure both ESP32 & laptop are on same network

---

## 🧠 Decision Logic

| Condition                              | Action     |
| -------------------------------------- | ---------- |
| Object detected OR distance < critical | 🔴 BRAKE   |
| Distance < warning                     | ⚠️ WARNING |
| Else                                   | ✅ SAFE     |

---

## 📊 Dashboard Highlights

* 🎥 Live OpenCV stream
* 🟥 Detection bounding boxes
* 🏷️ Object labels + confidence
* 🧾 Detection history thumbnails
* 🚗 Animated driving simulation
* 🚨 Real-time braking status

---

## ⚡ Optimizations

* Frame resizing (640x480)
* Frame skipping (YOLO every N frames)
* Object filtering (relevant classes only)
* JPEG compression for faster streaming

---

## ⚠️ Challenges Faced

* 📡 ESP32 stream instability
* 🐢 YOLO latency vs real-time tradeoff
* 🔄 Synchronizing sensor + vision data
* 🌐 WebSocket reconnection handling

---

## 🔮 Future Improvements

* 📱 Mobile app integration
* 🚗 Real motor control instead of simulation
* ☁️ Cloud deployment
* 🧠 Lane detection + tracking
* 🔊 Voice alerts

---


