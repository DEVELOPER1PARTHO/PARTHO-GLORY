import collections, threading, time

_lock = threading.Lock()
_lines = collections.deque(maxlen=400)


def log(msg):
    with _lock:
        _lines.append(f"{time.strftime('%H:%M:%S')}  {msg}")
    print(msg, flush=True)


def tail(n=120):
    with _lock:
        return list(_lines)[-n:]
