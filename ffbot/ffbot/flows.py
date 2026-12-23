import random, time


class Flows:
    def __init__(self, adb, vision, layout, cfg):
        self.adb, self.vision, self.cfg = adb, vision, cfg
        self.layout = layout
        self.pkg = cfg["game"]["package"]

    def t(self, name):
        fx, fy = self.layout[name]
        self.adb.tap(fx, fy)

    def boot(self):
        self.adb.force_stop(self.pkg)
        time.sleep(2)
        self.adb.launch(self.pkg)

    def login(self):
        if self.vision.wait(self.adb, ["lobby_home"], 90):
            return True
        if self.vision.found(self.adb.screenshot(), "login_guest"):
            self.t("login_guest")
        return bool(self.vision.wait(self.adb, ["lobby_home"], 120))

    def join_guild(self, guild_id):
        if self.vision.found(self.adb.screenshot(), "in_guild"):
            return True
        self.t("guild_tab")
        time.sleep(2)
        self.t("guild_search")
        time.sleep(1)
        self.adb.text(guild_id)
        time.sleep(1)
        self.t("join_btn")
        return bool(self.vision.wait(self.adb, ["in_guild"], 30))

    def open_squad(self):
        self.t("play")
        time.sleep(2)
        self.t("mode_br")
        time.sleep(1)
        self.t("squad")

    def invite(self):
        self.t("invite")
        time.sleep(1.5)
        self.t("friend_tab")
        time.sleep(1)
        for _ in range(3):
            self.t("accept")
            time.sleep(1.2)

    def ready_and_start(self):
        self.t("ready")
        time.sleep(1)
        self.t("start")

    def drop(self):
        spot = random.choice(self.cfg["farm"]["landing_spots"])
        self.adb.swipe(0.5, 0.5, spot[0], spot[1], 500)
        self.t("jump")

    def die_fast(self):
        for _ in range(6):
            self.adb.swipe(0.5, 0.6, 0.5, 0.35, 200)
            self.t("fire")
            time.sleep(0.6)

    def hide(self):
        time.sleep(3)
        self.adb.swipe(0.5, 0.5, 0.5, 0.45, 400)

    def in_match(self):
        return not self.vision.any_found(
            self.adb.screenshot(), ["lobby_home", "result_ok"])

    def exit_to_lobby(self):
        for _ in range(3):
            self.t("exit")
            time.sleep(1.5)
            if self.vision.wait(self.adb, ["lobby_home"], 12):
                return True
            self.t("result_ok")
            time.sleep(1)
        return False
