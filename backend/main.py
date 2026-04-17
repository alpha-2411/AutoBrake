import asyncio
import json
import base64
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from backend.vision import VisionProcessor

app = FastAPI(title="AutoBrake Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vision = VisionProcessor()
connected_clients = set()

sensor_data = {
    "speed": 15.5,
    "distance": 1500,
    "isBraking": False,
    "status": "SAFE"
}

sensor_data_real = {
    "distance": 1500
}

CRITICAL_DISTANCE = 40
WARNING_DISTANCE = 80


# SENSOR INPUT
@app.post("/sensor")
async def receive_sensor(request: Request):
    data = await request.json()
    sensor_data_real["distance"] = data.get("distance", 1500)
    return {"status": "ok"}


# STARTUP
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(broadcast_telemetry())


@app.on_event("shutdown")
def shutdown_event():
    vision.release()


# WEBSOCKET
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.add(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connected_clients.discard(websocket)  # ✅ FIXED


# MAIN LOOP
async def broadcast_telemetry():
    global sensor_data

    while True:
        if len(connected_clients) == 0:
            if vision.has_camera:
                vision.release()
            await asyncio.sleep(0.2)
            continue

        if not vision.has_camera and vision.cap is None:
            vision.initialize_camera()

        frame_bytes, object_detected, detected_objects = vision.process_frame()
        frame_base64 = base64.b64encode(frame_bytes).decode('utf-8')

        import random

        sensor_data["distance"] = sensor_data_real["distance"]

        # Speed variation
        if not sensor_data["isBraking"]:
            sensor_data["speed"] += random.uniform(-0.5, 0.5)
            sensor_data["speed"] = max(10, min(20, sensor_data["speed"]))

        distance = sensor_data["distance"]

        # 🔥 DECISION LOGIC
        if object_detected:
            sensor_data["status"] = "CRITICAL"
            sensor_data["isBraking"] = True

        elif distance < CRITICAL_DISTANCE:
            sensor_data["status"] = "CRITICAL"
            sensor_data["isBraking"] = True

        elif distance < WARNING_DISTANCE:
            sensor_data["status"] = "WARNING"
            sensor_data["isBraking"] = False

        else:
            sensor_data["status"] = "SAFE"
            sensor_data["isBraking"] = False

        # BRAKING
        if sensor_data["isBraking"]:
            sensor_data["speed"] -= 3.5

            if sensor_data["speed"] <= 0:
                sensor_data["speed"] = 0

            if sensor_data["speed"] > 0:
                sensor_data["distance"] -= sensor_data["speed"] * 0.1

            sensor_data["distance"] = max(20, sensor_data["distance"])

            if sensor_data["speed"] == 0:
                await asyncio.sleep(1)
                sensor_data["isBraking"] = False
                sensor_data["status"] = "SAFE"
                sensor_data["speed"] = 15.5

        payload = {
            "type": "telemetry",
            "data": {
                "speed": round(sensor_data["speed"], 1),
                "distance": round(sensor_data["distance"], 1),
                "isBraking": sensor_data["isBraking"],
                "status": sensor_data["status"],
                "visionAlert": object_detected,
                "detectedObjects": detected_objects,
                "videoFrame": f"data:image/jpeg;base64,{frame_base64}"
            }
        }

        payload_str = json.dumps(payload)

        for client in list(connected_clients):
            try:
                await client.send_text(payload_str)
            except:
                connected_clients.discard(client)  # ✅ FIXED

        await asyncio.sleep(0.1)