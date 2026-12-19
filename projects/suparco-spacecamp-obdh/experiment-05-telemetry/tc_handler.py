"""
tc_handler.py - Ground Telecommand Handler & PUS Service 1 Verification
Executes dynamic rate reconfiguration, safety checks, and ACK/NACK reporting.
"""

import time
import struct
from typing import Tuple
from param_db import ParameterDatabase, RATE_DISABLED, RATE_LOW, RATE_MED, RATE_HIGH, RATE_LABELS
from scheduler import compute_crc16, APID_OBDH

PUS_SVC_VERIFY = 1
PUS_SUB_ACK    = 1
PUS_SUB_NACK   = 2

class TelecommandHandler:
    def __init__(self, db: ParameterDatabase):
        self.db = db

    def process_rate_change_tc(self, pid: int, new_rate: int) -> Tuple[bool, str, bytes]:
        """
        Parses and validates a dynamic rate reconfiguration telecommand.
        Returns: (success_bool, human_readable_log, pus1_verification_packet)
        """
        param = self.db.get_parameter(pid)

        # 1. Error Check: Parameter does not exist in schema
        if not param:
            msg = f"NACK: Parameter ID 0x{pid:04X} not found in database."
            ack_pkt = self._build_pus1_packet(pid, PUS_SUB_NACK, err_code=0x01)
            return False, msg, ack_pkt

        # 2. Error Check: Unsupported rate frequency
        if new_rate not in [RATE_DISABLED, RATE_LOW, RATE_MED, RATE_HIGH]:
            msg = f"NACK: Rate ID {new_rate} is not supported."
            ack_pkt = self._build_pus1_packet(pid, PUS_SUB_NACK, err_code=0x02)
            return False, msg, ack_pkt

        # 3. Safety-Critical Check: Protect core spacecraft health telemetry
        if param.is_safety_critical and new_rate == RATE_DISABLED:
            msg = f"NACK: Safety Interlock Violation! Cannot deactivate critical parameter {param.name}."
            ack_pkt = self._build_pus1_packet(pid, PUS_SUB_NACK, err_code=0x03)
            return False, msg, ack_pkt

        # 4. Successful Parameter Relocation under Mutex
        with self.db._lock:
            old_rate = param.current_rate
            param.current_rate = new_rate

        msg = f"ACK: Migrated {param.name} (0x{pid:04X}) from {RATE_LABELS[old_rate]} -> {RATE_LABELS[new_rate]}."
        ack_pkt = self._build_pus1_packet(pid, PUS_SUB_ACK, err_code=0x00)
        return True, msg, ack_pkt

    def _build_pus1_packet(self, req_pid: int, subtype: int, err_code: int) -> bytes:
        """Constructs ECSS PUS Service 1 Verification Telemetry Packet."""
        now = int(time.time())
        sec_hdr = bytearray([0x20, PUS_SVC_VERIFY, subtype, 0x00])
        sec_hdr.extend(struct.pack(">I", now))
        
        # User Data: Echo Requested PID + Execution Error Code
        user_data = struct.pack(">HH", req_pid, err_code)
        body = sec_hdr + user_data
        
        pkt_id = (0 << 13) | (0 << 12) | (1 << 11) | (APID_OBDH & 0x07FF)
        seq_ctrl = (3 << 14) | 0x0001
        pri_hdr = struct.pack(">HHH", pkt_id, seq_ctrl, len(body) + 2 - 1)
        
        packet = pri_hdr + body
        crc = compute_crc16(packet)
        return bytes(packet + struct.pack(">H", crc))