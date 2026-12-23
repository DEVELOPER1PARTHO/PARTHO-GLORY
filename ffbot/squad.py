import threading


class Squad:
    def __init__(self, members):
        self.members = members
        self.leader = members[0] if members else None
        self._phase = "idle"
        self._cv = threading.Condition()

    def set(self, phase):
        with self._cv:
            self._phase = phase
            self._cv.notify_all()

    def get(self):
        return self._phase

    def wait(self, phase, timeout):
        with self._cv:
            return self._cv.wait_for(lambda: self._phase == phase, timeout)
