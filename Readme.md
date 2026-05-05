# 🚗 AutoBrake: Real-Time Collision Avoidance System

An intelligent **collision avoidance system** that combines **computer vision (YOLOv8)** and **sensor-based control** using a dual-ESP architecture. The system detects obstacles in real time and simulates automatic braking while independently controlling a vehicle via sensors and Bluetooth.

---

## 📌 Project Overview

AutoBrake is designed as a **two-pipeline system**:

### 🔹 1. Vision Pipeline (Perception System)
- ESP32-CAM streams live video over Wi-Fi  
- Backend (FastAPI + OpenCV + YOLOv8) processes frames  
- Objects are detected in real-time  
- Results are sent to a web dashboard via WebSockets  

### 🔹 2. Control Pipeline (Actuation System)
- ESP32 (Dev Board) reads sensor data (Ultrasonic + IR)  
- Controls motors via L298N motor driver  
- Sends telemetry via Bluetooth to mobile app  

---

## 🧠 System Architecture


<p align="center">
  <img src="images\system_architecture.png" width="800"/>
  <br>
  <em>AutoBrake Dual-Pipeline Architecture</em>
</p>

---

## ⚙️ Tech Stack

### 💻 Software
- Python
- FastAPI (Backend API)
- WebSockets (Real-time streaming)
- OpenCV (Image processing)
- YOLOv8 (Object Detection - Ultralytics)
- HTML, CSS, JavaScript (Dashboard UI)

### 🔌 Hardware
- ESP32-CAM (OV2640 Camera)
- ESP32 Dev Board
- Ultrasonic Sensor (HC-SR04)
- IR Proximity Sensor
- L298N Motor Driver
- DC Motors + Wheels
- Li-Po Battery (7.4V)

---

## 🚀 Features

- 🔴 Real-time object detection using YOLOv8  
- 📡 Live video streaming from ESP32-CAM  
- ⚡ Low-latency WebSocket communication  
- 📊 Interactive dashboard with detection overlays  
- 🚗 Autonomous braking simulation logic  
- 📶 Bluetooth-based telemetry monitoring  
- 🔁 Dual safety system (Vision + Sensors)

---

## 🧩 Working Principle

### 1. Vision-Based Detection
- ESP32-CAM streams frames over HTTP  
- FastAPI backend processes frames using YOLOv8  
- Detects objects like:
  - Person
  - Car
  - Dog
  - Bicycle  
- If detected → System status = **CRITICAL**

---

### 2. Sensor-Based Detection
- Ultrasonic sensor measures distance  
- IR sensor acts as backup  
- Logic:
  - Distance < 40 cm → **CRITICAL**
  - Distance < 80 cm → **WARNING**
  - Else → **SAFE**

---

### 3. Braking Logic
- If CRITICAL:
  - Motor speed decreases
  - Vehicle stops
- If SAFE:
  - Vehicle resumes motion

---

### 4. Dashboard Visualization
- Live video feed
- Bounding box overlays
- Status indicator:
  - 🟢 CLEAR
  - 🟡 WARNING
  - 🔴 BRAKING
- Recent detection snapshots

---

### 5. Bluetooth Communication
- ESP32 sends sensor data via Bluetooth  
- Mobile app (Serial Bluetooth Terminal) receives:
  - Distance readings
  - Status updates  

---

## ⚠️ Current Limitation

- Vision system **does NOT directly control motors**
- Control system works independently via sensors  

> This is an **open-loop system** between perception and actuation.

---

## 🔮 Future Improvements

- 🔗 ESP-to-ESP communication (Wi-Fi / MQTT)
- 🤖 Fully autonomous braking (closed-loop system)
- 📍 Object distance estimation using vision
- 📱 Dedicated mobile app
- 🚘 Integration into real vehicle prototype

---

## 🛠️ Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/your-username/AutoBrake.git
cd AutoBrake
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Backend

```bash
uvicorn main:app --reload --port 8001
```

### 4. Open Dashboard

```text
http://localhost:8001
```

---

## 📡 ESP32-CAM Setup

* Upload camera streaming code
* Connect to Wi-Fi
* Use stream URL:

```text
http://<ESP32-IP>:81/stream
```

---

## 📶 Bluetooth Setup

* Pair ESP32 with mobile
* Open Serial Bluetooth Terminal app
* Monitor real-time data

---


## 👨💻 Author

**Moksh Sonigara**

---

## ⭐ Final Note

This project demonstrates a **hybrid approach to collision avoidance** by combining:

* Vision-based intelligence
* Sensor-based reliability

> Designed for scalability toward **fully autonomous braking systems** 🚗
