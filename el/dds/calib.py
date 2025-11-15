import cv2
import torch
from PIL import Image

# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt', source='github')
classes = ['Drone']

# Webcam setup
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# Calibration data
pixel_values = []
real_distances = []

distance_cm = float(input("Enter starting distance in cm: "))
sample_count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    img = Image.fromarray(frame[..., ::-1])
    results = model(img, size=640)

    for result in results.xyxy[0]:
        x1, y1, x2, y2, conf, cls = result.tolist()
        if conf > 0.5 and classes[int(cls)] == 'Drone':
            x1, y1, x2, y2 = map(int, [x1, y1, x2, y2])
            bbox_width = x2 - x1
            cx = (x1 + x2) // 2
            cy = (y1 + y2) // 2

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
            cv2.putText(frame, f"{bbox_width}px @ {distance_cm:.1f}cm", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('a'):
                pixel_values.append(bbox_width)
                real_distances.append(distance_cm)
                print(f"{bbox_width:.2f}px at {distance_cm:.1f}cm")
                sample_count += 1
                if sample_count == 3:
                    sample_count = 0
                    distance_cm += 5
                    print(f"Move drone to {distance_cm:.1f}cm")

            break  # Only log one detection per frame

    cv2.imshow("Calibration Mode", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print("\nPixel Widths:", pixel_values)
print("Distances (cm):", real_distances)
