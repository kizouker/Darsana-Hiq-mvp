"""Waveshare USB-CAN-A as a python-can bus, over its serial port.

UNTESTED ON REAL HARDWARE. Written from the vendor's documented serial
protocol (the same family as other CH340 'USB-CAN analyzer' sticks).
Verify on the device: run `python -m canlab gateway --interface waveshare
--channel /dev/tty.usbserial-XXXX --listen-only` with the stick in loopback
or on a bench bus first.

Data frame (variable length):
  0xAA | type | id (2 bytes LE, or 4 if extended) | data (dlc) | 0x55
  type = 0b11 E R dddd   (E=extended, R=remote, dddd=dlc)
Settings frame (fixed 20 bytes):
  0xAA 0x55 0x12 speed frametype filter(4) mask(4) mode 0x01 0 0 0 0 checksum
  checksum = sum(bytes[2:19]) & 0xFF
  mode: 0 normal, 1 loopback, 2 silent (listen-only), 3 silent loopback
"""
import time

import can

SPEED_CODE = {1_000_000: 0x01, 800_000: 0x02, 500_000: 0x03, 400_000: 0x04,
              250_000: 0x05, 200_000: 0x06, 125_000: 0x07, 100_000: 0x08,
              50_000: 0x09, 20_000: 0x0A, 10_000: 0x0B, 5_000: 0x0C}


def settings_frame(bitrate: int, mode: int) -> bytes:
    b = bytearray([0xAA, 0x55, 0x12, SPEED_CODE[bitrate], 0x01,
                   0, 0, 0, 0, 0, 0, 0, 0, mode, 0x01, 0, 0, 0, 0])
    b.append(sum(b[2:19]) & 0xFF)
    return bytes(b)


def encode_frame(msg: can.Message) -> bytes:
    t = 0xC0 | (0x20 if msg.is_extended_id else 0) | (0x10 if msg.is_remote_frame else 0) | msg.dlc
    n = 4 if msg.is_extended_id else 2
    return bytes([0xAA, t]) + msg.arbitration_id.to_bytes(n, "little") + bytes(msg.data) + b"\x55"


class FrameParser:
    """Feed it bytes, get can.Message objects. Survives garbage and split reads."""

    def __init__(self):
        self.buf = bytearray()

    def feed(self, data: bytes):
        self.buf += data
        out = []
        while True:
            i = self.buf.find(0xAA)
            if i < 0:
                self.buf.clear()
                return out
            del self.buf[:i]
            if len(self.buf) < 2:
                return out
            t = self.buf[1]
            if t & 0xC0 != 0xC0:          # settings echo or noise: skip this 0xAA
                del self.buf[:1]
                continue
            ext, rtr, dlc = bool(t & 0x20), bool(t & 0x10), t & 0x0F
            n = 4 if ext else 2
            total = 2 + n + dlc + 1
            if len(self.buf) < total:
                return out
            if self.buf[total - 1] != 0x55:
                del self.buf[:1]
                continue
            fid = int.from_bytes(self.buf[2:2 + n], "little")
            data = bytes(self.buf[2 + n:2 + n + dlc])
            out.append(can.Message(arbitration_id=fid, data=data, is_extended_id=ext,
                                   is_remote_frame=rtr, dlc=dlc, timestamp=time.time()))
            del self.buf[:total]


class WaveshareBus(can.BusABC):
    def __init__(self, channel: str, bitrate: int = 500_000, listen_only: bool = False, **kw):
        import serial  # pyserial
        self.ser = serial.Serial(channel, 2_000_000, timeout=0.05)
        self.ser.write(settings_frame(bitrate, 2 if listen_only else 0))
        self.listen_only = listen_only
        self.parser = FrameParser()
        self.pending = []
        super().__init__(channel=channel, **kw)

    def _recv_internal(self, timeout):
        deadline = time.monotonic() + (timeout or 0)
        while not self.pending:
            self.pending.extend(self.parser.feed(self.ser.read(64)))
            if timeout is not None and time.monotonic() >= deadline:
                break
        return (self.pending.pop(0) if self.pending else None), False

    def send(self, msg, timeout=None):
        if self.listen_only:
            raise can.CanOperationError("listen-only: refusing to transmit")
        self.ser.write(encode_frame(msg))

    def shutdown(self):
        super().shutdown()
        self.ser.close()
