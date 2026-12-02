"""Reads frames off a bus, decodes them with the DBC, keeps a rolling window
and updates Prometheus metrics. Used by the gateway and the check CLI."""
import collections
import threading
import time

import can
import cantools
from prometheus_client import Counter, Gauge

from . import DBC_PATH
from .checks import Sample

FRAMES = Counter("can_frames_total", "CAN frames received", ["message"])
DECODE_ERRORS = Counter("can_decode_errors_total", "Frames that could not be decoded", ["frame_id"])
SIGNAL = Gauge("can_signal_value", "Latest decoded signal value", ["message", "signal"])
AGE = Gauge("can_message_age_seconds", "Seconds since a message was last seen", ["message"])


class Recorder:
    def __init__(self, bus: can.BusABC, window_s: float = 30.0):
        self.bus = bus
        self.db = cantools.database.load_file(DBC_PATH)
        self.samples = collections.deque()
        self.window_s = window_s
        self.latest = {}       # message name -> signals
        self.last_seen = {}    # message name -> monotonic time
        self._lock = threading.Lock()
        self._stop = threading.Event()

    def handle(self, msg: can.Message):
        now = time.monotonic()
        try:
            m = self.db.get_message_by_frame_id(msg.arbitration_id)
            sig = m.decode(msg.data, decode_choices=False)
        except Exception:
            DECODE_ERRORS.labels(hex(msg.arbitration_id)).inc()
            return
        FRAMES.labels(m.name).inc()
        for k, v in sig.items():
            SIGNAL.labels(m.name, k).set(float(v))
        with self._lock:
            self.latest[m.name] = sig
            self.last_seen[m.name] = now
            self.samples.append(Sample(now, msg.arbitration_id, m.name, sig))
            while self.samples and now - self.samples[0].t > self.window_s:
                self.samples.popleft()

    def window(self, seconds: float):
        now = time.monotonic()
        with self._lock:
            return [s for s in self.samples if now - s.t <= seconds]

    def snapshot(self):
        now = time.monotonic()
        with self._lock:
            ages = {k: now - v for k, v in self.last_seen.items()}
            for k, a in ages.items():
                AGE.labels(k).set(a)
            return {"signals": dict(self.latest), "age_s": ages}

    def run(self):
        while not self._stop.is_set():
            msg = self.bus.recv(timeout=0.2)
            if msg is not None:
                self.handle(msg)

    def start(self):
        threading.Thread(target=self.run, daemon=True, name="recorder").start()
        return self

    def stop(self):
        self._stop.set()
        time.sleep(0.25)
        self.bus.shutdown()
