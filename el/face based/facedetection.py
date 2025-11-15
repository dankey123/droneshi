"""import cv2
import numpy as np
import time

classifierFace  = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

videoCam = cv2.VideoCapture(0)

if not videoCam.isOpened():
    print("The camera is not accessible")
    exit()

buttonispressed = False
while (buttonispressed == False):
    ret, framework = videoCam.read()

    if ret == True:
        gray = cv2.cvtColor(framework, cv2.COLOR_BGR2GRAY)
        dafFace = classifierFace.detectMultiScale(gray, scaleFactor = 1.3, minNeighbors = 2)

        for (x, y, w, h) in dafFace:
            cv2.rectangle(framework, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        #print("Number of Faces detected: ", len(dafFace))
        teks = "Number of Faces Detected = " + str(len(dafFace))

        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(framework, teks, (0, 30), font, 1, (255, 0, 0), 1)

        cv2.imshow("Results", framework)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            buttonispressed = True
            break


videoCam.release()
cv2.destroyAllWindows()"""
import numpy as np
import cv2 as cv

cap = cv.VideoCapture(0)

ret, frame = cap.read()
bbox = cv.selectROI('select', frame, False)

x, y, w, h = bbox

roi = frame[y:y+h, x:x+w]
hsv_roi = cv.cvtColor(roi, cv.COLOR_BGR2HSV)
mask = cv.inRange(hsv_roi, np.array((0., 60., 32.)),
                  np.array((180., 255., 255.)))
roi_hist = cv.calcHist([hsv_roi], [0], mask, [180], [0, 180])
cv.normalize(roi_hist, roi_hist, 0, 255, cv.NORM_MINMAX)

term_crit = (cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 10, 1)

while(1):
    ret, frame = cap.read()

    if ret == True:
        hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
        dst = cv.calcBackProject([hsv], [0], roi_hist, [0, 180], 1)

        ret, track_window = cv.meanShift(dst, bbox, term_crit)

        x, y, w, h = track_window
        img2 = cv.rectangle(frame, (x, y), (x+w, y+h), 255, 2)
        cv.imshow('gfg', img2)

        k = cv.waitKey(30) & 0xff
        if k == 27:
            break
    else:
        break
cap.release()
cv.destroyAllWindows()