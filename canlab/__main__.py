"""python -m canlab <command>

  demo      pretend car + gateway in one process. No hardware. Start here.
  gateway   decode a real bus:  --interface socketcan --channel can0
                                --interface waveshare --channel /dev/tty.usbserial-XXXX --listen-only
  sim       send the pretend car onto a real/virtual bus (e.g. vcan0) for another machine
  check     record N seconds, run the checks, write JUnit + HTML. Exit 1 on failure (CI).
"""
import argparse
import sys
import time

from .bus import open_bus
from .checks import html_report, junit_xml, run_checks
from .gateway import serve
from .recorder import Recorder
from .sim import FAULTS, CarSimulator


def main(argv=None):
    p = argparse.ArgumentParser(prog="canlab", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["demo", "gateway", "sim", "check"])
    p.add_argument("--interface", default="virtual")
    p.add_argument("--channel", default="demo")
    p.add_argument("--listen-only", action="store_true", help="never transmit (use this on a real car)")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--fault", action="append", default=[], choices=FAULTS)
    p.add_argument("--seconds", type=float, default=5.0)
    p.add_argument("--junit", default="reports/junit.xml")
    p.add_argument("--html", default="reports/report.html")
    a = p.parse_args(argv)

    if a.command == "demo":
        rx = open_bus("virtual", a.channel)
        sim = CarSimulator(open_bus("virtual", a.channel), a.fault).start()
        serve(Recorder(rx).start(), sim, a.host, a.port)

    elif a.command == "gateway":
        serve(Recorder(open_bus(a.interface, a.channel, a.listen_only)).start(), None, a.host, a.port)

    elif a.command == "sim":
        CarSimulator(open_bus(a.interface, a.channel), a.fault).start()
        print(f"sending pretend car on {a.interface}:{a.channel}  faults={a.fault or 'none'}  Ctrl-C to stop")
        while True:
            time.sleep(1)

    elif a.command == "check":
        rec = Recorder(open_bus(a.interface, a.channel, a.listen_only)).start()
        sim = None
        if a.interface == "virtual":  # nothing else on a virtual bus, so bring our own car
            sim = CarSimulator(open_bus("virtual", a.channel), a.fault).start()
        time.sleep(a.seconds)
        samples = rec.window(a.seconds + 1)
        if sim:
            sim.stop()
        rec.stop()
        results = run_checks(samples)
        from pathlib import Path
        for path, text in ((a.junit, junit_xml(results)), (a.html, html_report(results, len(samples)))):
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(text)
        for r in results:
            print(f"{'PASS' if r.passed else 'FAIL'}  {r.name:22} {r.detail}")
        print(f"{len(samples)} frames -> {a.junit}, {a.html}")
        sys.exit(0 if all(r.passed for r in results) else 1)


if __name__ == "__main__":
    main()
