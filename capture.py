import sys, os, cv2
from ffbot.adb import Adb

os.makedirs("templates", exist_ok=True)
serial, name = sys.argv[1], sys.argv[2]
frame = Adb(serial).screenshot()
x, y, w, h = [int(v) for v in cv2.selectROI(name, frame)]
cv2.imwrite(f"templates/{name}.png", frame[y:y+h, x:x+w])
print("সেভড:", name, w, "x", h)
