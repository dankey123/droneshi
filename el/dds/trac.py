"""import cv2
import torch
import numpy as np
import cvzone
import Angles
import serial
from PIL import Image

# === WEBCAM SETUP ===
camera = cv2.VideoCapture(0)
camera.set(3, 1280)
camera.set(4, 720)

# === SERIAL COMMUNICATION ===
serialcomm = serial.Serial('/dev/cu.usbmodem101', 9600)
serialcomm.timeout = 1

# === POLYNOMIAL CALIBRATION COEFFICIENTS (from your data) ===
A = 0.00036184022268593766
B = -0.49794667794412606
C = 197.25283588497314

# === YOLOv5 DRONE DETECTION MODEL ===
model = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt', source='github')
classes = ['Drone']

# === MAIN LOOP ===
while True:
    success, img = camera.read()
    if not success:
        continue

    img_rgb = Image.fromarray(img[..., ::-1])  # BGR to RGB
    results = model(img_rgb, size=640)

    for result in results.xyxy[0]:
        x1, y1, x2, y2, conf, cls = result.tolist()
        if conf > 0.5 and classes[int(cls)] == 'Drone':
            x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2
            bbox_width = x2 - x1

            # === REAL DEPTH ESTIMATION (Z axis) ===
# Z axis calculation (camera to drone)
            if bbox_width > 431.67:
                Z_real = (-0.0621 * bbox_width) + 77.81
            elif bbox_width > 386.33 and bbox_width <= 431.67:
                Z_real = (-0.111 * bbox_width) + 98.91
            else:
                Z_real = (A * (bbox_width ** 2)) + (B * bbox_width) + C



            # === X, Y REAL-WORLD CALCULATION ===
            scrnCenter_x = 1280 // 2
            scrnCenter_y = 720 // 2
            X_virtual = -(cx - scrnCenter_x)
            Y_virtual = -(cy - scrnCenter_y)
            X_real = X_virtual * (19 / bbox_width)
            Y_real = Y_virtual * (19 / bbox_width)

            # === DISPLAY ===
            cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.circle(img, (cx, cy), 5, (0, 0, 255), -1)
            cvzone.putTextRect(img, f'X: {int(X_real)}cm Y: {int(Y_real)}cm Z: {int(Z_real)}cm', (x1, y2 + 20))

            # === ANGLE CALCULATION ===
            angles = Angles.turret(X_real, Y_real, Z_real)
            angles.offsets(-17, -6, 5)
            angles.getAngles()

            motorX = "%X" + str(int(angles.getTheta_x()) + 10) + "#"
            motorY = "%Y" + str(int(angles.getTheta_y()) + 3) + "#"
            serialcomm.write(motorX.encode())
            serialcomm.write(motorY.encode())
            break  # Only track one drone

    cv2.imshow("Drone Tracker", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
"""
import cv2
import torch
import numpy as np
import cvzone
import Angles
import serial
from PIL import Image

# === WEBCAM SETUP ===
camera = cv2.VideoCapture(0)
camera.set(3, 1280)
camera.set(4, 720)

# === SERIAL COMMUNICATION ===
serialcomm = serial.Serial('/dev/cu.usbmodem11101', 9600)
serialcomm.timeout = 1

# === POLYNOMIAL CALIBRATION COEFFICIENTS ===
A = 0.00036184022268593766
B = -0.49794667794412606
C = 197.25283588497314

# === YOLOv5 DRONE DETECTION MODEL ===
model = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt', source='github')
classes = ['Drone']

while True:
    success, img = camera.read()
    if not success:
        continue

    img_rgb = Image.fromarray(img[..., ::-1])  # BGR to RGB
    results = model(img_rgb, size=640)

    # === FIND DRONE WITH HIGHEST CONFIDENCE ===
    best_drone = None
    best_conf = 0

    for result in results.xyxy[0]:
        x1, y1, x2, y2, conf, cls = result.tolist()
        if conf > 0.5 and classes[int(cls)] == 'Drone':
            if conf > best_conf:
                best_conf = conf
                best_drone = [int(x1), int(y1), int(x2), int(y2)]

    if best_drone:
        x1, y1, x2, y2 = best_drone
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        bbox_width = x2 - x1

        # === REAL DEPTH ESTIMATION (Z axis) ===
        if bbox_width > 431.67:
            Z_real = (-0.0621 * bbox_width) + 77.81
        elif bbox_width > 386.33 and bbox_width <= 431.67:
            Z_real = (-0.111 * bbox_width) + 98.91
        else:
            Z_real = (A * (bbox_width ** 2)) + (B * bbox_width) + C

        # === X, Y REAL-WORLD CALCULATION ===
        scrnCenter_x = 1280 // 2
        scrnCenter_y = 720 // 2
        X_virtual = -(cx - scrnCenter_x)
        Y_virtual = -(cy - scrnCenter_y)
        X_real = X_virtual * (19 / bbox_width)
        Y_real = Y_virtual * (19 / bbox_width)

        # === DISPLAY ===
        cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
        cv2.circle(img, (cx, cy), 5, (0, 0, 255), -1)
        cvzone.putTextRect(img, f'X: {int(X_real)}cm Y: {int(Y_real)}cm Z: {int(Z_real)}cm', (x1, y2 + 20))

        # === ANGLE CALCULATION ===
        angles = Angles.turret(X_real, Y_real, Z_real)
        angles.offsets(-17, -6, 5)
        angles.getAngles()

        motorX = "%X" + str(int(angles.getTheta_x()) + 10) + "#"
        motorY = "%Y" + str(int(angles.getTheta_y()) + 3) + "#"

        # === SAFE SERIAL WRITE ===
        try:
            serialcomm.write(motorX.encode())
            serialcomm.write(motorY.encode())
        except Exception as e:
            print("Serial write failed:", e)

    cv2.imshow("Drone Tracker", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
