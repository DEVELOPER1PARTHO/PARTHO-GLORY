import random, subprocess
import numpy as np, cv2


class Adb:
    def __init__(self, serial, jitter=9):
        self.serial = serial
        self.jitter = jitter
        self._size = None

    def _run(self, *args, timeout=25):
        return subprocess.run(["adb", "-s", self.serial, *args],
                              capture_output=True, timeout=timeout)

    def connect(self):
        subprocess.run(["adb", "connect", self.serial], capture_output=True)

    def size(self):
        if self._size is None:
            out = self._run("shell", "wm", "size").stdout.decode(errors="ignore")
            w, h = out.strip().split(":")[-1].split("x")
            self._size = (int(w), int(h))
        return self._size

    def tap(self, fx, fy, jitter=True):
        w, h = self.size()
        x, y = int(fx * w), int(fy * h)
        if jitter:
            x += random.randint(-self.jitter, self.jitter)
            y += random.randint(-self.jitter, self.jitter)
        self._run("shell", "input", "tap", str(x), str(y))

    def swipe(self, fx1, fy1, fx2, fy2, ms=350):
        w, h = self.size()
        self._run("shell", "input", "swipe",
                  str(int(fx1 * w)), str(int(fy1 * h)),
                  str(int(fx2 * w)), str(int(fy2 * h)), str(ms))

    def screenshot(self):
        png = self._run("exec-out", "screencap", "-p", timeout=20).stdout
        if not png:
            return None
        return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)

    def launch(self, pkg):
        self._run("shell", "monkey", "-p", pkg,
                  "-c", "android.intent.category.LAUNCHER", "1")

    def force_stop(self, pkg):
        self._run("shell", "am", "force-stop", pkg)

    def text(self, s):
        self._run("shell", "input", "text", s)

    def key(self, code):
        self._run("shell", "input", "keyevent", str(code))
