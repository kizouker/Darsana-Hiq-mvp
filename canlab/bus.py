"""One place that opens a CAN bus, whatever is on the other end.

virtual    : in-process bus, no hardware (demo, tests, CI)
socketcan  : Linux can0 / vcan0 (CANable, PEAK, Kvaser, a Pi CAN HAT ...)
waveshare  : Waveshare USB-CAN-A over its serial port (Mac or Linux)
"""
import can

BITRATE = 500_000  # typical powertrain HS-CAN speed


def open_bus(interface: str = "virtual", channel: str = "demo", listen_only: bool = False):
    if interface == "waveshare":
        from .waveshare import WaveshareBus
        return WaveshareBus(channel=channel, bitrate=BITRATE, listen_only=listen_only)
    if interface == "virtual":
        return can.Bus(interface="virtual", channel=channel, receive_own_messages=False)
    # socketcan: listen-only is set on the link itself, see docs/hardware.md
    return can.Bus(interface=interface, channel=channel)
