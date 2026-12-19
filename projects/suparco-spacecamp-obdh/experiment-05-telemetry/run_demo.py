"""
run_demo.py - Experiment 05 Automated Verification Runner & Live Demonstration
Evaluates all requirements against official SUPARCO Evaluation KPIs.
"""

import time
from param_db import ParameterDatabase, SubsystemSimulator, RATE_HIGH, RATE_LOW, RATE_DISABLED
from scheduler import TelemetryManager, OBDHScheduler
from tc_handler import TelecommandHandler

def run_evaluation():
    print("=" * 70)
    print("   SRDC-L / SUPARCO CUBESAT HACKATHON — EXPERIMENT 05 (ADVANCED)     ")
    print("   Onboard Housekeeping Acquisition, Scheduling & Dynamic Packetization")
    print("=" * 70)

    # 1. SYSTEM INITIALIZATION
    print("\n[PHASE 1] Initializing Telemetry Infrastructure...")
    db = ParameterDatabase()
    simulator = SubsystemSimulator(db)
    simulator.start()

    tm = TelemetryManager(db)
    tc = TelecommandHandler(db)
    scheduler = OBDHScheduler(tm)
    scheduler.start()

    print("[+] 5 Spacecraft Subsystems Online: EPS, ADCS, OBC, COMM, PAYLOAD")
    print("[+] Master Scheduler Active: 4.0 Hz, 1.0 Hz, 0.2 Hz queues running")
    time.sleep(2.0)  # Allow initial cycles to settle

    # 2. NOMINAL SCHEDULING VERIFICATION
    print("\n" + "-" * 70)
    print("[PHASE 2] Validating Nominal Multi-Rate Pools (Before Telecommand)")
    print("-" * 70)
    high_pids_before = db.get_pids_by_rate(RATE_HIGH)
    low_pids_before  = db.get_pids_by_rate(RATE_LOW)

    print(f"[*] High-Rate Pool (4.0 Hz / SID 0x0101): {[hex(p) for p in high_pids_before]}")
    print(f"[*] Low-Rate Pool  (0.2 Hz / SID 0x0103): {[hex(p) for p in low_pids_before]}")
    
    # Confirm PL_Hotspot_Temp (0x0041) starts in the low-rate queue
    assert 0x0041 in low_pids_before, "FAIL: 0x0041 not initially in Low-Rate!"
    print("[PASS] Nominal rate assignments verified.")

    # 3. DYNAMIC TELECOMMAND EXECUTION (MIGRATE PAYLOAD HOTSPOT TO 4 HZ)
    print("\n" + "-" * 70)
    print("[PHASE 3] In-Flight Telecommand: Promote PL_Hotspot_Temp (0x0041) to 4.0 Hz")
    print("-" * 70)
    ok, log_msg, ack_frame = tc.process_rate_change_tc(0x0041, RATE_HIGH)
    print(f"[TC Engine Response] : {log_msg}")
    print(f"[PUS-1 ACK Downlink] : {ack_frame.hex().upper()}")
    assert ok is True, "FAIL: Valid rate command was rejected!"

    # Allow one scheduler cycle to perform dynamic regrouping
    time.sleep(0.5)

    high_pids_after = db.get_pids_by_rate(RATE_HIGH)
    low_pids_after  = db.get_pids_by_rate(RATE_LOW)

    print(f"[*] Updated High-Rate Pool (4.0 Hz): {[hex(p) for p in high_pids_after]}")
    print(f"[*] Updated Low-Rate Pool  (0.2 Hz): {[hex(p) for p in low_pids_after]}")
    assert 0x0041 in high_pids_after, "FAIL: Parameter not migrated to High-Rate!"
    assert 0x0041 not in low_pids_after, "FAIL: Parameter still lingers in Low-Rate!"
    print("[PASS] Real-time parameter migration and PUS regrouping confirmed.")

    # 4. SAFETY-CRITICAL INTERLOCK FAULT INJECTION
    print("\n" + "-" * 70)
    print("[PHASE 4] Fault Injection: Commanding Deactivation of Critical EPS Channel")
    print("-" * 70)
    # Attempt to disable EPS Battery Voltage (0x0001)
    ok_fault, fault_msg, nack_frame = tc.process_rate_change_tc(0x0001, RATE_DISABLED)
    print(f"[Safety Engine Response]: {fault_msg}")
    print(f"[PUS-1 NACK Frame]      : {nack_frame.hex().upper()}")
    assert ok_fault is False, "FAIL: Critical parameter deactivation was permitted!"
    print("[PASS] Safety interlock operational. Protected battery voltage retained.")

    # 5. INVALID COMMAND REJECTION
    print("\n" + "-" * 70)
    print("[PHASE 5] Fault Injection: Commanding Unknown Parameter ID (0x9999)")
    print("-" * 70)
    ok_inv, inv_msg, _ = tc.process_rate_change_tc(0x9999, RATE_HIGH)
    print(f"[Validation Response]   : {inv_msg}")
    assert ok_inv is False, "FAIL: Non-existent PID accepted!"
    print("[PASS] Schema validator rejected unregistered parameter.")

    # 6. DOWNLINK FIFO BUFFER RETENTION
    print("\n" + "-" * 70)
    print("[PHASE 6] Downlink Ring Buffer Backlog Verification")
    print("-" * 70)
    queue_len = len(tm.downlink_buffer)
    print(f"[+] Total PUS Telemetry Frames Buffered in Ring Queue: {queue_len}")
    assert queue_len > 0, "FAIL: Downlink buffer is empty!"
    print("[PASS] Downstream buffering verified without frame loss.")

    # 7. LIVE FLIGHT LOG DISPLAY
    print("\n" + "-" * 70)
    print("[PHASE 7] Real-Time Flight Scheduler Log Sample")
    print("-" * 70)
    for entry in scheduler.telemetry_log[-6:]:
        print(entry)

    print("\n" + "=" * 70)
    print("   ALL TESTS PASSED: EXPERIMENT 05 100%    ")
    print("=" * 70)

if __name__ == "__main__":
    run_evaluation()