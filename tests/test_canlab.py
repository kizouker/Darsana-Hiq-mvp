import time
import uuid

import can
import pytest

from canlab.bus import open_bus
from canlab.checks import junit_xml, run_checks
from canlab.recorder import Recorder
from canlab.sim import CarSimulator
from canlab.waveshare import FrameParser, encode_frame, settings_frame


def record(faults=(), seconds=1.5):
    ch = f"t-{uuid.uuid4()}"
    rec = Recorder(open_bus("virtual", ch)).start()
    sim = CarSimulator(open_bus("virtual", ch), faults).start()
    time.sleep(seconds)
    sim.stop()
    rec.stop()
    return {r.name: r for r in run_checks(rec.window(seconds + 1))}


def test_healthy_car_passes():
    res = record()
    assert all(r.passed for r in res.values()), res


@pytest.mark.parametrize("fault,check", [
    ("overheat", "coolant_range"),
    ("stale", "heartbeat_period"),
    ("counter", "alive_counter"),
    ("spike", "speed_plausible"),
])
def test_each_fault_is_caught(fault, check):
    res = record([fault])
    assert not res[check].passed, res[check]


def test_junit_marks_failures():
    xml = junit_xml(list(record(["overheat"]).values()))
    assert 'failures="1"' in xml


def test_waveshare_roundtrip_and_garbage():
    msgs = [can.Message(arbitration_id=0x101, data=b"\x01\x02\x03", is_extended_id=False),
            can.Message(arbitration_id=0x18DAF110, data=b"\xff" * 8, is_extended_id=True)]
    stream = b"\x00\x13garbage" + b"".join(encode_frame(m) for m in msgs)
    p = FrameParser()
    out = p.feed(stream[:7]) + p.feed(stream[7:])  # split read
    assert [(m.arbitration_id, m.data, m.is_extended_id) for m in out] == \
           [(m.arbitration_id, m.data, m.is_extended_id) for m in msgs]


def test_settings_frame_checksum():
    f = settings_frame(500_000, 2)
    assert len(f) == 20 and f[3] == 0x03 and f[13] == 2 and f[19] == sum(f[2:19]) & 0xFF
