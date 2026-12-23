import random, threading, time

from .flows import Flows
from . import logbus

IDLE, BOOT, LOGIN, GUILD, LOBBY, QUEUE, MATCH, EXIT, COOLDOWN, DONE = (
    "idle", "boot", "login", "guild", "lobby", "queue",
    "match", "exit", "cooldown", "done")


class Worker(threading.Thread):
    def __init__(self, index, adb, vision, layout, cfg, squad, stats, stop_evt):
        super().__init__(daemon=True)
        self.index, self.adb, self.vision, self.cfg = index, adb, vision, cfg
        self.flows = Flows(adb, vision, layout, cfg)
        self.squad, self.stats, self.stop_evt = squad, stats, stop_evt
        self.state = IDLE
        self.matches = 0
        self.est_points = 0.0
        self.is_leader = False
        self.errors = 0

    def _log(self, msg):
        logbus.log(f"[{self.adb.serial}] {msg}")

    def _bump(self, seconds):
        rate = self.cfg["farm"]["ap_per_minute"] * len(self.squad.members)
        self.est_points += rate * (seconds / 60.0)
        self.stats["points"] = round(
            sum(w.est_points for w in self.squad.members), 1)

    def _cooldown(self):
        lo, hi = self.cfg["farm"]["cooldown"]
        end = time.time() + random.uniform(lo, hi)
        while time.time() < end and not self.stop_evt.is_set():
            time.sleep(1)

    def _recover(self):
        self.errors += 1
        self._log(f"রিকভারি #{self.errors}")
        self.adb.force_stop(self.cfg["game"]["package"])
        time.sleep(random.uniform(4, 9))

    def run(self):
        self.is_leader = (self.squad.leader is self)
        while not self.stop_evt.is_set():
            try:
                if self.est_points >= self.cfg["farm"]["daily_cap_per_account"]:
                    self.state = DONE
                    self._log("ক্যাপ শেষ")
                    return

                if self.state in (IDLE, BOOT):
                    self.state = BOOT
                    self.flows.boot()
                    self.state = LOGIN
                    if not self.flows.login():
                        self._recover()
                        self.state = BOOT
                        continue
                    self.state = GUILD
                    self.flows.join_guild(self.cfg["guild"]["id"])
                    self.state = LOBBY
                    self._log("লবিতে")

                elif self.state == LOBBY:
                    if self.is_leader:
                        self.flows.open_squad()
                        time.sleep(2)
                        self.flows.invite()
                        self.squad.set(QUEUE)
                        time.sleep(1)
                        self.flows.ready_and_start()
                        self.state = QUEUE
                    else:
                        if not self.squad.wait(QUEUE, 90):
                            continue
                        self.flows.t("accept")
                        time.sleep(1.5)
                        self.flows.ready_and_start()
                        self.state = QUEUE

                elif self.state == QUEUE:
                    if not self.vision.wait(self.adb, ["jump", "in_match"], 240):
                        self._log("কিউ টাইমআউট")
                        self.squad.set("idle")
                        self.state = LOBBY
                        continue
                    self.flows.drop()
                    self.state = MATCH
                    start = time.time()

                elif self.state == MATCH:
                    self.flows.hide() if self.is_leader else self.flows.die_fast()
                    limit = self.cfg["farm"]["max_match_seconds"]
                    while time.time() - start < limit:
                        if not self.flows.in_match():
                            break
                        time.sleep(5)
                    self._bump(time.time() - start)
                    self.matches += 1
                    self.stats["matches"] = sum(
                        w.matches for w in self.squad.members)
                    self.state = EXIT

                elif self.state == EXIT:
                    if not self.flows.exit_to_lobby():
                        self._recover()
                        self.state = BOOT
                        continue
                    self.state = COOLDOWN
                    self._cooldown()
                    self.squad.set("idle")
                    self.state = LOBBY

            except Exception as e:
                self._log(f"এরর: {e}")
                self._recover()
                self.state = BOOT
            time.sleep(0.5)
