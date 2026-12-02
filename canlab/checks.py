"""The 'task runner': signal checks over recorded CAN traffic.

Input  : a list of Sample(t, frame_id, name, signals)
Output : CheckResult list, JUnit XML (for CI) and an HTML report (for humans)

Each check is a plain function. Add one = add a function to CHECKS.
"""
import html
import time
from dataclasses import dataclass
from xml.etree import ElementTree as ET


@dataclass
class Sample:
    t: float
    frame_id: int
    name: str
    signals: dict


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def _of(samples, name):
    return [s for s in samples if s.name == name]


def check_all_messages_seen(samples):
    expected = {"EcmHeartbeat", "EngineData", "VehicleSpeed", "BodyStatus"}
    missing = expected - {s.name for s in samples}
    return not missing, f"missing: {sorted(missing)}" if missing else "all 4 messages seen"


def check_heartbeat_period(samples, limit=0.150):
    hb = _of(samples, "EcmHeartbeat")
    if len(hb) < 2:
        return False, f"only {len(hb)} heartbeat frames - ECU silent?"
    worst = max(b.t - a.t for a, b in zip(hb, hb[1:]))
    # a heartbeat that stopped before the window ended is also a gap
    if samples:
        worst = max(worst, samples[-1].t - hb[-1].t)
    return worst <= limit, f"worst gap {worst * 1000:.0f} ms (limit {limit * 1000:.0f} ms)"


def check_alive_counter(samples):
    hb = _of(samples, "EcmHeartbeat")
    bad = sum(1 for a, b in zip(hb, hb[1:])
              if b.signals["AliveCounter"] != (a.signals["AliveCounter"] + 1) % 16)
    return bad == 0, f"{bad} counter errors in {len(hb)} frames"


def check_coolant_range(samples, low=-40, high=120):
    temps = [s.signals["CoolantTemp"] for s in _of(samples, "EngineData")]
    if not temps:
        return False, "no EngineData"
    return low <= max(temps) <= high and min(temps) >= low, f"min {min(temps):.0f} / max {max(temps):.0f} degC"


def check_speed_plausible(samples, max_step=30.0):
    sp = [s.signals["Speed"] for s in _of(samples, "VehicleSpeed")]
    if len(sp) < 2:
        return False, "no VehicleSpeed"
    jump = max(abs(b - a) for a, b in zip(sp, sp[1:]))
    return jump <= max_step, f"largest jump {jump:.1f} km/h between frames (limit {max_step})"


CHECKS = [check_all_messages_seen, check_heartbeat_period, check_alive_counter,
          check_coolant_range, check_speed_plausible]


def run_checks(samples):
    results = []
    for fn in CHECKS:
        try:
            ok, detail = fn(samples)
        except Exception as exc:  # a crashing check is a failed check, not a crashed runner
            ok, detail = False, f"check crashed: {exc!r}"
        results.append(CheckResult(fn.__name__.removeprefix("check_"), bool(ok), detail))
    return results


def junit_xml(results, suite="can-signal-checks") -> str:
    ts = ET.Element("testsuite", name=suite, tests=str(len(results)),
                    failures=str(sum(not r.passed for r in results)))
    for r in results:
        tc = ET.SubElement(ts, "testcase", classname=suite, name=r.name)
        if not r.passed:
            ET.SubElement(tc, "failure", message=r.detail).text = r.detail
        else:
            ET.SubElement(tc, "system-out").text = r.detail
    return ET.tostring(ts, encoding="unicode")


def html_report(results, n_frames: int, title="CAN signal checks") -> str:
    rows = "".join(
        f"<tr class={'ok' if r.passed else 'bad'}><td>{'PASS' if r.passed else 'FAIL'}</td>"
        f"<td>{html.escape(r.name)}</td><td>{html.escape(r.detail)}</td></tr>" for r in results)
    verdict = "PASS" if all(r.passed for r in results) else "FAIL"
    return f"""<!doctype html><meta charset=utf-8><title>{title}</title>
<style>body{{font:15px system-ui;margin:24px;background:#fff;color:#111}}
table{{border-collapse:collapse}}td{{padding:6px 12px;border-bottom:1px solid #ddd}}
.ok td:first-child{{color:#0a7d32;font-weight:700}}.bad td:first-child{{color:#c0222b;font-weight:700}}</style>
<h1>{title}: {verdict}</h1>
<p>{n_frames} frames analysed, {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
<table>{rows}</table>"""
