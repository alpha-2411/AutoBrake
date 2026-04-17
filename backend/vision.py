import cv2
import numpy as np
import datetime
from ultralytics import YOLO


class VisionProcessor:
    def __init__(self):
        self.cap = None
        self.has_camera = False

        # Frame skipping variables
        self.frame_count = 0
        self.last_results = []
        self.last_object_detected = False
        self.last_boxes = []

        # YOLO model
        self.model = YOLO("yolov8s.pt")   # better accuracy than yolov8n

    def initialize_camera(self):
        if self.cap is not None:
            return

        print("Opening ESP32 stream...")

        self.cap = cv2.VideoCapture("http://10.50.31.158:81/stream")

        if not self.cap.isOpened():
            print("❌ Failed to open ESP32 stream")
            self.has_camera = False
        else:
            print("✅ ESP32 stream connected")
            self.has_camera = True

    def process_frame(self):
        if not self.has_camera:
            return self._generate_blank_frame(), False, []

        ret, frame = self.cap.read()

        if not ret or frame is None:
            print("⚠️ Frame not received")
            return self._generate_blank_frame(), False, []

        # Resize for performance
        frame = cv2.resize(frame, (640, 480))

        # Improve brightness slightly
        frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=20)

        self.frame_count += 1

        # Run YOLO only every 3rd frame
        if self.frame_count % 3 == 0:
            results = self.model(frame, conf=0.5, verbose=False)

            object_detected = False
            detected_objects = []
            boxes_to_draw = []

            valid_objects = [
                "person",
                "car",
                "truck",
                "bus",
                "motorcycle",
                "bicycle",
                "dog",
                "cat"
            ]

            for r in results:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    label = self.model.names[cls_id]
                    confidence = float(box.conf[0])

                    if label.lower() not in valid_objects:
                        continue

                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    object_detected = True

                    detected_objects.append({
                        "label": label.upper(),
                        "confidence": round(confidence * 100)
                    })

                    boxes_to_draw.append((x1, y1, x2, y2, label, confidence))

            # Save latest detection results
            self.last_results = detected_objects
            self.last_object_detected = object_detected
            self.last_boxes = boxes_to_draw

        else:
            # Use previous detection result for skipped frames
            detected_objects = self.last_results
            object_detected = self.last_object_detected
            boxes_to_draw = self.last_boxes

        # Draw saved/latest boxes
        for x1, y1, x2, y2, label, confidence in boxes_to_draw:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)

            cv2.putText(
                frame,
                f"{label.upper()} ({confidence:.2f})",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2
            )

        # UI overlay text
        cv2.putText(
            frame,
            "ESP32 LIVE",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        status_text = "OBJECT DETECTED" if object_detected else "CLEAR"

        cv2.putText(
            frame,
            status_text,
            (10, 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255) if object_detected else (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            str(datetime.datetime.now().strftime("%H:%M:%S")),
            (10, 460),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        _, buffer = cv2.imencode(
            ".jpg",
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, 80]
        )

        return buffer.tobytes(), object_detected, detected_objects

    def _generate_blank_frame(self):
        frame = np.zeros((320, 416, 3), dtype=np.uint8)

        cv2.putText(
            frame,
            "NO CAMERA FEED",
            (80, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        _, buffer = cv2.imencode(".jpg", frame)
        return buffer.tobytes()

    def release(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

        self.has_camera = False