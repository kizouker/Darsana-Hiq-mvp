"""A pretend car: two ECUs (engine + body) sending frames on a CAN bus.

Faults can be switched on while it runs, so a demo can break something
and the checks, Grafana and CI can show it:

  overheat : coolant climbs to 135 degC
  stale    : the engine heartbeat stops (ECU "dies")
  counter  : the alive counter freezes (ECU hangs but still talks)
  spike    : vehicle speed jumps 0 -> 250 km/h between two frames
"""
import math
import threading
import time

import can
import cantools

from . import DBC_PATH

FAULTS = ("overheat", "stale", "counter", "spike")

# message name -> period in seconds
SCHEDULE = {"EcmHeartbeat": 0.100, "EngineData": 0.050, "VehicleSpeed": 0.050, "BodyStatus": 0.500}


class CarSimulator:
    def __init__(self, bus: can.BusABC, faults=()):
        self.bus = bus
        self.db = cantools.database.load_file(DBC_PATH)
        self.faults = set(faults)
        self._stop = threading.Event()
        self._thread = None
        self._t0 = time.monotonic()
        self._counter = 0
        self._spike_toggle = False

    # ---- what the car is doing at time t (seconds since start) ----
    def signals(self, t: float) -> dict:
        cycle = t % 40.0  # 40 s city loop: stand still, accelerate, cruise, brake
        if cycle < 5:
            speed = 0.0
        elif cycle < 15:
            speed = 9.0 * (cycle - 5)
        elif cycle < 30:
            speed = 90.0 + 5 * math.sin(cycle)
        elif cycle < 38:
            speed = 90.0 * (38 - cycle) / 8
        else:
            speed = 0.0
        if "spike" in self.faults:
            self._spike_toggle = not self._spike_toggle
            speed = 250.0 if self._spike_toggle else 0.0
        rpm = 800 + speed * 28
        coolant = min(90.0, 20 + t * 1.5)
        if "overheat" in self.faults:
            coolant = 135.0
        parked = speed == 0.0
        return {
            "EcmHeartbeat": {"AliveCounter": self._counter, "EcmState": 1},
            "EngineData": {"EngineSpeed": rpm, "CoolantTemp": coolant,
                           "ThrottlePos": min(100.0, speed * 0.8)},
            "VehicleSpeed": {"Speed": speed},
            "BodyStatus": {"DoorFL": int(parked and cycle > 1), "DoorFR": 0,
                           "DoorRL": 0, "DoorRR": 0, "Trunk": int(parked and cycle > 39),
                           "Headlights": 2},
        }

    def frame(self, name: str, t: float) -> can.Message:
        msg = self.db.get_message_by_name(name)
        data = msg.encode(self.signals(t)[name])
        return can.Message(arbitration_id=msg.frame_id, data=data, is_extended_id=False)

    def step(self, name: str, t: float):
        if name == "EcmHeartbeat":
            if "stale" in self.faults:
                return
            if "counter" not in self.faults:
                self._counter = (self._counter + 1) % 16
        self.bus.send(self.frame(name, t))

    # ---- background thread ----
    def _run(self):
        next_due = {name: 0.0 for name in SCHEDULE}
        while not self._stop.is_set():
            t = time.monotonic() - self._t0
            for name, period in SCHEDULE.items():
                if t >= next_due[name]:
                    self.step(name, t)
                    next_due[name] = t + period
            time.sleep(0.005)

    def start(self):
        self._thread = threading.Thread(target=self._run, daemon=True, name="car-sim")
        self._thread.start()
        return self

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1)
        self.bus.shutdown()

    def set_fault(self, name: str, on: bool):
        if name not in FAULTS:
            raise ValueError(f"unknown fault {name!r}, choose from {FAULTS}")
        (self.faults.add if on else self.faults.discard)(name)
