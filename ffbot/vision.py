import os, time
import cv2


class Vision:
    def __init__(self, template_dir, threshold=0.86):
        self.dir = template_dir
        self.th = threshold
        self._cache = {}

    def _load(self, name):
        if name not in self._cache:
            path = os.path.join(self.dir, f"{name}.png")
            self._cache[name] = cv2.imread(path) if os.path.exists(path) else None
        return self._cache[name]

    def found(self, frame, name):
        tpl = self._load(name)
        if frame is None or tpl is None:
            return False
        res = cv2.matchTemplate(frame, tpl, cv2.TM_CCOEFF_NORMED)
        return float(res.max()) >= self.th

    def any_found(self, frame, names):
        return any(self.found(frame, n) for n in names)

    def wait(self, adb, names, timeout, poll=1.0):
        end = time.time() + timeout
        while time.time() < end:
            frame = adb.screenshot()
            for n in names:
                if self.found(frame, n):
                    return n
            time.sleep(poll)
        return None
