"""
param_db.py - Spacecraft Parameter Catalog & Controllable Subsystem Simulators
"""

import time
import struct
import threading
from typing import Dict, List, Optional

RATE_DISABLED = 0
RATE_LOW = 1       # 0.2 Hz
RATE_MED = 2       # 1.0 Hz
RATE_HIGH = 3      # 4.0 Hz

RATE_LABELS = {
    RATE_DISABLED: "DISABLED",
    RATE_LOW: "0.2 Hz",
    RATE_MED: "1.0 Hz",
    RATE_HIGH: "4.0 Hz"
}

class Parameter:
    def __init__(self, pid: int, name: str, subsystem: str, fmt: str, unit: str, default_rate: int, is_safety_critical: bool = False):
        self.pid = pid
        self.name = name
        self.subsystem = subsystem
        self.fmt = fmt
        self.unit = unit
        self.current_rate = default_rate
        self.is_safety_critical = is_safety_critical
        self.latest_value = 0
        self.timestamp = 0.0

class ParameterDatabase:
    def __init__(self):
        self._lock = threading.Lock()
        self.manual_anomaly = False  # Controlled via GUI
        self.params: Dict[int, Parameter] = {
            # EPS Subsystem
            0x0001: Parameter(0x0001, "EPS_Batt_Voltage",   "EPS",     ">H", "V",    RATE_MED,  is_safety_critical=True),
            0x0002: Parameter(0x0002, "EPS_Solar_Current",  "EPS",     ">H", "mA",   RATE_MED),
            0x0003: Parameter(0x0003, "EPS_Batt_Temp",      "EPS",     ">h", "degC", RATE_LOW,  is_safety_critical=True),
            # ADCS Subsystem
            0x0010: Parameter(0x0010, "ADCS_Quat_Q0",       "ADCS",    ">h", "-",    RATE_HIGH),
            0x0011: Parameter(0x0011, "ADCS_Rate_Z",        "ADCS",    ">h", "deg/s",RATE_HIGH),
            # OBC Subsystem
            0x0020: Parameter(0x0020, "OBC_CPU_Temp",       "OBC",     ">h", "degC", RATE_MED),
            0x0021: Parameter(0x0021, "OBC_Heap_Free",      "OBC",     ">I", "Bytes",RATE_LOW),
            # COMM Subsystem
            0x0030: Parameter(0x0030, "COMM_Uplink_RSSI",   "COMM",    ">h", "dBm",  RATE_MED),
            0x0031: Parameter(0x0031, "COMM_PA_Temp",       "COMM",    ">h", "degC", RATE_LOW),
            # Payload Subsystem
            0x0040: Parameter(0x0040, "PL_Anomaly_Flag",    "PAYLOAD", ">B", "Flag", RATE_LOW),
            0x0041: Parameter(0x0041, "PL_Hotspot_Temp",    "PAYLOAD", ">H", "degC", RATE_LOW)
        }

    def update_value(self, pid: int, value):
        with self._lock:
            if pid in self.params:
                self.params[pid].latest_value = value
                self.params[pid].timestamp = time.monotonic()

    def get_parameter(self, pid: int) -> Optional[Parameter]:
        with self._lock:
            return self.params.get(pid)

    def get_pids_by_rate(self, rate: int) -> List[int]:
        with self._lock:
            return [p.pid for p in self.params.values() if p.current_rate == rate]


class SubsystemSimulator(threading.Thread):
    def __init__(self, db: ParameterDatabase):
        super().__init__(daemon=True)
        self.db = db
        self.running = True

    def run(self):
        step = 0
        while self.running:
            # EPS: Nominal bus fluctuations
            v_batt = int((8.18 + 0.12 * (step % 10) / 10.0) * 100)
            i_sol = int(340 + 40 * (step % 6))
            t_batt = int(21.5 * 10)
            self.db.update_value(0x0001, v_batt)
            self.db.update_value(0x0002, i_sol)
            self.db.update_value(0x0003, t_batt)

            # ADCS: Dynamic orientation & angular rates
            q0 = int(0.7071 * 10000)
            rate_z = int((0.06 * (step % 5) - 0.15) * 100)
            self.db.update_value(0x0010, q0)
            self.db.update_value(0x0011, rate_z)

            # OBC Health
            self.db.update_value(0x0020, int(38.8 * 10))
            self.db.update_value(0x0021, 156400)

            # COMM Transceiver
            self.db.update_value(0x0030, -93)
            self.db.update_value(0x0031, int(42.1 * 10))

            # Payload Anomaly: Managed by user control flag
            if self.db.manual_anomaly:
                self.db.update_value(0x0040, 1)                  # ANOMALY ACTIVE
                self.db.update_value(0x0041, int(72.4 * 10))    # 72.4 degC Hotspot
            else:
                self.db.update_value(0x0040, 0)                  # NOMINAL
                self.db.update_value(0x0041, int(23.5 * 10))    # 23.5 degC Ambient

            step += 1
            time.sleep(0.1)