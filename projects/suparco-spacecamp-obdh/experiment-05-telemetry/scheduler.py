"""
scheduler.py - Deterministic Multi-Rate Telemetry Scheduler & PUS Packetizer
Implements independent 4 Hz, 1 Hz, and 0.2 Hz queues with PUS-C packetization.
"""

import time
import struct
import threading
import collections
from typing import Optional, List, Dict
from param_db import ParameterDatabase, RATE_HIGH, RATE_MED, RATE_LOW

APID_OBDH = 0x064
PUS_SVC_HK = 3
PUS_SUB_HK_REPORT = 25

# Unique Structure IDs (SID) representing different sampling pools
SID_HIGH = 0x0101  # 4.0 Hz
SID_MED  = 0x0102  # 1.0 Hz
SID_LOW  = 0x0103  # 0.2 Hz

SID_LOOKUP = {
    RATE_HIGH: SID_HIGH,
    RATE_MED:  SID_MED,
    RATE_LOW:  SID_LOW
}

def compute_crc16(data: bytes) -> int:
    """CCSDS / ECSS CRC-16-CCITT."""
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc ^ 0xFFFF

class TelemetryManager:
    """Assembles ECSS PUS Service 3 packets and manages downlink buffering."""
    def __init__(self, db: ParameterDatabase):
        self.db = db
        self.seq_counter = 0
        self.lock = threading.Lock()
        self.downlink_buffer = collections.deque(maxlen=500)
        self.downlink_enabled = True

    def assemble_pus_packet(self, rate_id: int) -> Optional[bytes]:
        with self.lock:
            pids = self.db.get_pids_by_rate(rate_id)
            if not pids:
                return None  # No parameters registered for this rate

            sid = SID_LOOKUP.get(rate_id, 0xFFFF)
            now = time.time()
            sec = int(now)
            frac = int((now - sec) * 65536)

            # 1. Application Data: Structure ID (SID) + [PID, Value] pairs
            user_data = bytearray(struct.pack(">H", sid))
            for pid in pids:
                param = self.db.get_parameter(pid)
                if param:
                    user_data.extend(struct.pack(">H", pid))
                    user_data.extend(struct.pack(param.fmt, param.latest_value))

            # 2. PUS Secondary Header (8 Bytes): PUS-C, Service 3, Subtype 25, Source 0, Time
            pus_sec_hdr = bytearray([0x20, PUS_SVC_HK, PUS_SUB_HK_REPORT, 0x00])
            pus_sec_hdr.extend(struct.pack(">IH", sec, frac))

            packet_body = pus_sec_hdr + user_data
            packet_len = len(packet_body) + 2 - 1  # Body + 2B PEC - 1

            # 3. CCSDS Primary Header (6 Bytes)
            packet_id = (0 << 13) | (0 << 12) | (1 << 11) | (APID_OBDH & 0x07FF)
            seq_ctrl = (3 << 14) | (self.seq_counter & 0x3FFF)
            self.seq_counter = (self.seq_counter + 1) % 16384
            pri_hdr = struct.pack(">HHH", packet_id, seq_ctrl, packet_len)

            packet_uncheck = pri_hdr + packet_body
            pec = compute_crc16(packet_uncheck)
            complete_packet = packet_uncheck + struct.pack(">H", pec)

            # Downlink buffering mechanism
            self.downlink_buffer.append(complete_packet)
            return bytes(complete_packet)


class OBDHScheduler(threading.Thread):
    """Monotonic time-wheel scheduler driving 4 Hz, 1 Hz, and 0.2 Hz acquisition."""
    def __init__(self, tm: TelemetryManager):
        super().__init__(daemon=True)
        self.tm = tm
        self.running = True

        # Exact target periods
        self.period_high = 0.25   # 4.0 Hz
        self.period_med  = 1.00   # 1.0 Hz
        self.period_low  = 5.00   # 0.2 Hz

        self.next_high = time.monotonic()
        self.next_med  = time.monotonic()
        self.next_low  = time.monotonic()

        self.telemetry_log = []

    def run(self):
        while self.running:
            now = time.monotonic()

            # High-Rate Queue (4.0 Hz)
            if now >= self.next_high:
                pkt = self.tm.assemble_pus_packet(RATE_HIGH)
                if pkt:
                    self._record("4.0 Hz (SID 0x0101)", pkt)
                self.next_high = now + self.period_high

            # Medium-Rate Queue (1.0 Hz)
            if now >= self.next_med:
                pkt = self.tm.assemble_pus_packet(RATE_MED)
                if pkt:
                    self._record("1.0 Hz (SID 0x0102)", pkt)
                self.next_med = now + self.period_med

            # Low-Rate Queue (0.2 Hz)
            if now >= self.next_low:
                pkt = self.tm.assemble_pus_packet(RATE_LOW)
                if pkt:
                    self._record("0.2 Hz (SID 0x0103)", pkt)
                self.next_low = now + self.period_low

            time.sleep(0.005)  # Fine-grained sleep yielding CPU cycles

    def _record(self, label: str, pkt: bytes):
        ts = time.strftime("%H:%M:%S", time.localtime())
        log_entry = f"[{ts}] [{label}] Frame Generated | Size: {len(pkt)} Bytes | Checksum: {pkt[-2:].hex().upper()}"
        self.telemetry_log.append(log_entry)