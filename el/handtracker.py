import cv2  #openCV
from cvzone.HandTrackingModule import HandDetector #hand tracking
import numpy as np  #Z axis calculation
import cvzone  #handtrackingq
import Angles  #turret angles
import serial  #usb communication


# webcam
camera = cv2.VideoCapture(0)  #turn on webcam
camera.set(3, 1280)           #window width
camera.set(4,720)             #window height

# USB
serialcomm = serial.Serial('/dev/cu.usbmodem101', 9600)
serialcomm.timeout = 1

# Hand detector
detector = HandDetector(detectionCon=0.8, maxHands=1)

# find function
x = [472.08, 395.57, 338.04, 269.47, 232.60, 206.48, 189.55, 172.21,153.90, 137.77, 126.43, 119.64, 113.85, 106.19, 102.60, 93.73, 90.28
] #data set taken "distance_virtual"
y = [20,   25,  30,  35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, ] #data set taken "distance form hand to camera using measuring tape"
coff = np.polyfit(x,y,2)   # y = Ax2 + Bx + C
A, B, C = coff
#print(A, B, C)
A=0.0007961382827421715 
B=-0.6198032513101319 
C=141.10103272533868

while True:
    success, img = camera.read()
    hands, img = detector.findHands(img, draw=False)


    if hands:
        lmList = hands[0]['lmList']
        print(type(lmList))
        print(lmList)# Landmarks are specific points on the hand, such as the tips of fingers.
        bx, by, bw, bh = hands[0]['bbox']
        hand_x1, hand_y1, hand_z1 = lmList[5]   #https://www.geeksforgeeks.org/face-and-hand-landmarks-detection-using-python-mediapipe-opencv/
        hand_x2, hand_y2, hand_z2 = lmList[17]
        center_x = abs((hand_x2+hand_x1)/2)
        center_y = abs((hand_y2+hand_y1)/2)

        distance_virtual = (((hand_x2-hand_x1)**2) + ((hand_y2 - hand_y1)**2))**(1/2)  #dist b/w pt 5 & 17

        # Z axis calculation
        if distance_virtual > 395.57 :
            Z_real = (-0.067375*distance_virtual)+51.790565

        elif 172.21<distance_virtual <= 393.57:
            Z_real = (-0.217719*distance_virtual) + 63.238754

        else:
            Z_real = (A * (distance_virtual**2)) + (B * distance_virtual) + C

        # X, Y axis calculation based on the similar triangle concept
        scrnCenter_x = 512
        scrnCenter_y = 288
        X_virtual = -(center_x - scrnCenter_x)
        Y_virtual = -(center_y - scrnCenter_y)
        X_real = X_virtual * (6.3/distance_virtual)
        Y_real = Y_virtual * (6.3/distance_virtual)


        cvzone.putTextRect(img,f'{int(X_real)}cm {int(Y_real)}cm {int(Z_real)}cm', (bx, by))
        
        cv2.rectangle(img, (bx-5,by-5), (bx+bw+2, by+bh+2), (255,0,0), 2, 5)

        angles = Angles.turret(X_real, Y_real, Z_real)
        angles.offsets(0, -8.5, 4)
        angles.getAngles()

        # Z_real = A*(distance_virtual**2) + B*(distance_virtual) + C
        # print("d:", int(distance_virtual))
        # print("Z:", int(Z_real))
        #print("X:", int(X_real))
        #print("Y:", int(Y_real))
        #print(int(angles.getTheta_x()))
        #print(int(angles.getTheta_y()))

        motorX = "%" + "X" + str(int(angles.getTheta_x())+10) + "#"
        motorY = "%" + "Y" + str(int(angles.getTheta_y())+3) + "#"
        #print("MY", motorY)
        serialcomm.write(motorX.encode())
        #time.sleep(0.5)
        serialcomm.write(motorY.encode())
        #print(serialcomm.readline())

    cv2.imshow("win name", img)
        
        
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break