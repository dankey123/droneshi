import cv2
from cvzone.HandTrackingModule import HandDetector

cap = cv2.VideoCapture(0)
detector = HandDetector(detectionCon=0.8, maxHands=1)

while True:
    success, img = cap.read()
    hands, _ = detector.findHands(img, draw=True)

    if hands:
        lmList = hands[0]['lmList']
        x1, y1, _ = lmList[5]
        x2, y2, _ = lmList[17]

        distance_virtual = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
        if cv2.waitKey(1) == ord('l'):
            print(f"Pixel Distance: {distance_virtual:.2f}")

    cv2.imshow("Calib", img)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
