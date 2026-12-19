"""
parse_downlink_hex.py - Standalone CCSDS / ECSS PUS-3 Telemetry Hex Decoder
RESOLVE Space Camp 2026 - Challenge 05 (Advanced OBDH)
"""

import sys
import struct
from datetime import datetime

# Telemetry Schema Definition (Matches param_db.py)
PARAM_SCHEMA = {
    0x0001: ("EPS_Batt_Voltage",   "EPS",     ">H", 0.01,  "V"),
    0x0002: ("EPS_Solar_Current",  "EPS",     ">H", 1.0,   "mA"),
    0x0003: ("EPS_Batt_Temp",      "EPS",     ">h", 0.1,   "degC"),
    0x0010: ("ADCS_Quat_Q0",       "ADCS",    ">h", 0.0001,"-"),
    0x0011: ("ADCS_Rate_Z",        "ADCS",    ">h", 0.01,  "deg/s"),
    0x0020: ("OBC_CPU_Temp",       "OBC",     ">h", 0.1,   "degC"),
    0x0021: ("OBC_Heap_Free",      "OBC",     ">I", 1.0,   "Bytes"),
    0x0030: ("COMM_Uplink_RSSI",   "COMM",    ">h", 1.0,   "dBm"),
    0x0031: ("COMM_PA_Temp",       "COMM",    ">h", 0.1,   "degC"),
    0x0040: ("PL_Anomaly_Flag",    "PAYLOAD", ">B", 1.0,   "Flag"),
    0x0041: ("PL_Hotspot_Temp",    "PAYLOAD", ">H", 0.1,   "degC")
}

SID_MAP = {
    0x0101: "High-Rate Telemetry Pool (4.0 Hz)",
    0x0102: "Medium-Rate Telemetry Pool (1.0 Hz)",
    0x0103: "Low-Rate Telemetry Pool (0.2 Hz)"
}

def compute_crc16(data: bytes) -> int:
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc ^ 0xFFFF

def decode_hex_stream(hex_string: str):
    clean_hex = hex_string.replace(" ", "").strip()
    try:
        raw = bytes.fromhex(clean_hex)
    except ValueError:
        print("[-] Error: String contains non-hexadecimal characters.")
        return

    if len(raw) < 18:
        print(f"[-] Error: Frame too short ({len(raw)} bytes). Minimum valid PUS-3 frame is 18 bytes.")
        return

    print("=" * 70)
    print("      CCSDS / ECSS PUS-3 DOWNLINK FRAME DECODER REPORT")
    print("=" * 70)

    # 1. CRC Checksum Verification
    calc_crc = compute_crc16(raw[:-2])
    frame_crc = struct.unpack(">H", raw[-2:])[0]
    crc_status = "[PASS] VALID" if calc_crc == frame_crc else "[FAIL] CORRUPTED"

    # 2. Parse CCSDS Primary Header (6 Bytes)
    pkt_id, seq_ctrl, pkt_len = struct.unpack(">HHH", raw[:6])
    version = (pkt_id >> 13) & 0x07
    pkt_type = "TM (Telemetry)" if ((pkt_id >> 12) & 0x01) == 0 else "TC (Telecommand)"
    sec_hdr_flag = (pkt_id >> 11) & 0x01
    apid = pkt_id & 0x07FF
    seq_flags = (seq_ctrl >> 14) & 0x03
    seq_count = seq_ctrl & 0x3FFF

    print("\n[1] CCSDS PRIMARY HEADER (6 Bytes):")
    print(f"    - Version:          {version}")
    print(f"    - Type:             {pkt_type}")
    print(f"    - Sec. Header Flag: {sec_hdr_flag} (Present)")
    print(f"    - APID:             0x{apid:03X} ({apid})")
    print(f"    - Sequence Counter: {seq_count} (Flags: {seq_flags})")
    print(f"    - Packet Length:    {pkt_len} ({pkt_len + 1} octets remaining)")

    # 3. Parse PUS Secondary Header (8 Bytes)
    pus_ver = (raw[6] >> 4) & 0x0F
    service = raw[7]
    subtype = raw[8]
    sec_time = struct.unpack(">I", raw[10:14])[0]
    frac_time = struct.unpack(">H", raw[14:16])[0]
    time_str = datetime.fromtimestamp(sec_time).strftime("%Y-%m-%d %H:%M:%S")

    print("\n[2] ECSS PUS SECONDARY HEADER (8 Bytes):")
    print(f"    - Standard Version: PUS-{pus_ver}")
    print(f"    - Service Type:     {service} (Housekeeping)")
    print(f"    - Service Subtype:  {subtype} (Housekeeping Parameter Report)")
    print(f"    - Time Tag:         {sec_time}.{frac_time:04d} ({time_str} UTC)")

    # 4. Parse Structure ID (SID)
    sid = struct.unpack(">H", raw[16:18])[0]
    sid_desc = SID_MAP.get(sid, "Custom / Unknown Telemetry Group")
    print("\n[3] TELEMETRY STRUCTURE IDENTITY:")
    print(f"    - Structure ID:     0x{sid:04X} -> {sid_desc}")

    # 5. Extract Parameter Fields
    print("\n[4] DECODED ENGINEERING TELEMETRY PARAMETERS:")
    idx = 18
    param_count = 0
    while idx < len(raw) - 2:
        pid = struct.unpack(">H", raw[idx:idx+2])[0]
        idx += 2

        if pid in PARAM_SCHEMA:
            name, sub, fmt, scale, unit = PARAM_SCHEMA[pid]
            val_len = struct.calcsize(fmt)
            raw_val = struct.unpack(fmt, raw[idx:idx+val_len])[0]
            idx += val_len

            eng_val = raw_val * scale
            if unit == "Flag":
                display_val = "ANOMALY (1)" if raw_val == 1 else "NOMINAL (0)"
            elif unit in ["V", "degC", "deg/s"]:
                display_val = f"{eng_val:.2f} {unit}"
            else:
                display_val = f"{eng_val:.0f} {unit}"

            print(f"    [{param_count+1:02d}] PID 0x{pid:04X} | {sub:<7} | {name:<20} : {display_val} (Raw: {raw_val})")
            param_count += 1
        else:
            print(f"    [!] Unknown PID: 0x{pid:04X} encountered at byte offset {idx-2}")
            break

    # 6. Checksum Result
    print("\n[5] FRAME INTEGRITY CHECK:")
    print(f"    - Extracted CRC:    0x{frame_crc:04X}")
    print(f"    - Calculated CRC:   0x{calc_crc:04X}")
    print(f"    - Verification:     {crc_status}")
    print("=" * 70)

if __name__ == "__main__":
    # Prompt the user for manual terminal input if no argument was passed
    user_input = input("[*] Enter CCSDS Telemetry Hex Stream (or press Enter for default): ").strip()
        
    if user_input:
        test_hex = user_input
    else:
        # Default sample frame if run directly
        test_hex = "0864C00100152003190067053810010100101B9F0011FFF4D4A2"
        print(f"[*] Parsing default demonstration frame:\n    {test_hex}\n")
    decode_hex_stream(test_hex)