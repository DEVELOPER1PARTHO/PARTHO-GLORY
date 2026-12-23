import argparse, csv, json, os, threading, time
import yaml

from ffbot.adb import Adb
from ffbot.vision import Vision
import names

CFG = yaml.safe_load(open("config.yaml", encoding="utf-8"))
LAYOUT = yaml.safe_load(open("layout.yaml", encoding="utf-8"))
VISION = Vision(CFG["game"]["template_dir"], CFG["game"]["threshold"])
PKG = CFG["game"]["package"]
LOCK = threading.Lock()
FIELDS = ["serial", "name", "uid", "device", "created_at", "bound"]


def next_number():
    with LOCK:
        p = "state.json"
        st = json.load(open(p)) if os.path.exists(p) else {"next": 1}
        n = st["next"]
        st["next"] = n + 1
        json.dump(st, open(p, "w"))
        return n


def save_row(row):
    with LOCK:
        new = not os.path.exists("accounts.csv")
        with open("accounts.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)


def read_uid(adb):
    try:
        import pytesseract
    except ImportError:
        return ""
    try:
        f = adb.screenshot()
        h, w = f.shape[:2]
        crop = f[int(h * .08):int(h * .16), int(w * .30):int(w * .70)]
        t = pytesseract.image_to_string(
            crop, config="--psm 7 -c tessedit_char_whitelist=0123456789")
        return "".join(c for c in t if c.isdigit())
    except Exception:
        return ""


def clear_name(adb):
    adb.key(123)
    for _ in range(24):
        adb.key(67)


def create_one(adb, args):
    n = next_number()
    name = names.make(args.prefix, n, args.style)
    print(f"[{adb.serial}] #{n:03d} → {name}")
    adb.force_stop(PKG)
    time.sleep(1)
    adb._run("shell", "pm", "clear", PKG)
    time.sleep(2)
    adb.launch(PKG)
    if not VISION.wait(adb, ["login_guest"], 150):
        raise RuntimeError("লগইন স্ক্রিন নেই")
    adb.tap(*LAYOUT["login_guest"])
    if not VISION.wait(adb, ["lobby_home"], 180):
        raise RuntimeError("লবি নেই")
    if not args.no_rename:
        try:
            adb.tap(*LAYOUT["profile"]); time.sleep(2)
            adb.tap(*LAYOUT["rename_btn"]); time.sleep(1.5)
            adb.tap(*LAYOUT["name_field"]); time.sleep(1)
            clear_name(adb)
            adb.text(name)
            time.sleep(1)
            adb.tap(*LAYOUT["confirm"]); time.sleep(2)
            adb.key(4); time.sleep(1)
        except Exception as e:
            print(f"[{adb.serial}] rename বাদ: {e}")
    uid = read_uid(adb)
    save_row({"serial": n, "name": name, "uid": uid, "device": adb.serial,
              "created_at": time.strftime("%Y-%m-%d %H:%M:%S"), "bound": "no"})
    print(f"[{adb.serial}] সেভড → {name} (UID: {uid or 'ম্যানুয়াল'})")
    if args.bind_wait:
        print(f"[{adb.serial}] >>> {name} বাইন্ড করো ({args.bind_wait}s)")
        time.sleep(args.bind_wait)


def loop(serial, args):
    adb = Adb(serial, CFG["farm"]["jitter"])
    adb.connect()
    ok = 0
    for i in range(args.count):
        try:
            create_one(adb, args)
            ok += 1
        except Exception as e:
            print(f"[{serial}] ব্যর্থ ({i+1}/{args.count}): {e}")
            adb.force_stop(PKG)
            time.sleep(8)
    print(f"[{serial}] শেষ {ok}/{args.count}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--device", nargs="+", required=True)
    p.add_argument("--count", type=int, default=10)
    p.add_argument("--style", choices=["word", "prefix", "number"], default="word")
    p.add_argument("--prefix", default="Glory")
    p.add_argument("--bind-wait", type=int, default=0)
    p.add_argument("--no-rename", action="store_true")
    a = p.parse_args()
    os.makedirs("templates", exist_ok=True)
    ts = [threading.Thread(target=loop, args=(s, a), daemon=True) for s in a.device]
    [t.start() for t in ts]
    [t.join() for t in ts]
    print("শেষ। accounts.csv দেখো।")


if __name__ == "__main__":
    main()
