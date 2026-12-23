import threading

from .adb import Adb
from .squad import Squad
from .vision import Vision
from .worker import Worker, DONE
from . import logbus


class Supervisor:
    def __init__(self, cfg, layout):
        self.cfg, self.layout = cfg, layout
        self.vision = Vision(cfg["game"]["template_dir"],
                             cfg["game"]["threshold"])
        self.stop_evt = threading.Event()
        self.stats = {"points": 0, "matches": 0, "done": 0, "running": False}
        self.squads = []
        self._lock = threading.Lock()

    def start(self):
        with self._lock:
            if self.stats["running"]:
                return
            self.stop_evt.clear()
            self.stats.update(points=0, matches=0, done=0, running=True)
            size = int(self.cfg["farm"]["accounts_per_squad"])
            serials = [d["serial"] for d in self.cfg["devices"]]

            for i in range(0, len(serials) - size + 1, size):
                adbs = [Adb(s, self.cfg["farm"]["jitter"])
                        for s in serials[i:i + size]]
                for a in adbs:
                    a.connect()
                squad = Squad([])
                members = [Worker(i + j, adbs[j], self.vision, self.layout,
                                  self.cfg, squad, self.stats, self.stop_evt)
                           for j in range(size)]
                squad.members = members
                squad.leader = members[0]
                for w in members:
                    w.squad = squad
                    w.start()
                self.squads.append(squad)
            logbus.log(f"START — {len(self.squads)} স্কোয়াড")

    def stop(self):
        self.stop_evt.set()
        self.stats["running"] = False
        logbus.log("STOP")

    def reset(self):
        self.stop()
        with self._lock:
            self.squads = []
            self.stats.update(points=0, matches=0, done=0)
        logbus.log("রিসেট")

    def snapshot(self):
        workers = [w for s in self.squads for w in s.members]
        self.stats["done"] = sum(1 for w in workers if w.state == DONE)
        out = dict(self.stats)
        out["workers"] = [{"serial": w.adb.serial, "state": w.state,
                           "matches": w.matches, "points": round(w.est_points),
                           "errors": w.errors} for w in workers]
        return out
