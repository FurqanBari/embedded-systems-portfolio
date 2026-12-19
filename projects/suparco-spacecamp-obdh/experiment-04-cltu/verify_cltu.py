"""
Automated Layer Verification Suite
Validates Start Sequence, Tail Sequence, BCH Parity, and CRC-16 Checksums
"""

from ccsds_cltu_engine import CCSDSCLTUEngine

def test_cltu_compliance():
    engine = CCSDSCLTUEngine()
    res = engine.generate_cltu(
        scid=0x0042, vcid=0x00, frame_seq=0, 
        service_type=8, service_subtype=1, 
        app_data=b"\xAA\xBB\xCC", randomize=True
    )
    cltu = res["cltu"]

    # 1. Start Sequence Check (0xEB90)
    assert cltu[:2] == bytes([0xEB, 0x90]), "FAIL: Start Sequence does not match 0xEB90"
    print("[PASS] Synchronization Start Sequence: 0xEB90")

    # 2. Tail Sequence Check (0xC5C5C5C5C5C5C579)
    assert cltu[-8:] == bytes([0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0x79]), "FAIL: Tail Sequence incorrect"
    print("[PASS] Acquisition Tail Sequence: 0xC5C5C5C5C5C5C579")

    # 3. Block Structure (Must be 2 + 8*N + 8 bytes)
    codeblocks_part = cltu[2:-8]
    assert len(codeblocks_part) % 8 == 0, "FAIL: BCH codeblocks are not aligned to 64 bits"
    print(f"[PASS] BCH Coding Alignment: {len(codeblocks_part) // 8} Codeblocks (64 bits each)")

    # 4. Parity Bit Check
    for i in range(0, len(codeblocks_part), 8):
        block = codeblocks_part[i:i+8]
        val = int.from_bytes(block, byteorder='big')
        assert bin(val).count('1') % 2 == 1, f"FAIL: Codeblock {i//8} failed odd parity check"
    print("[PASS] Systematic Odd Parity Check across all BCH codeblocks")

    # 5. TC Frame CRC Verification
    tc_frame = res["tc_frame"]
    calc_crc = engine.calculate_crc16(tc_frame[:-2])
    frame_crc = int.from_bytes(tc_frame[-2:], byteorder='big')
    assert calc_crc == frame_crc, "FAIL: TC Frame FECF/CRC-16 mismatch"
    print(f"[PASS] TC Frame FECF (CRC-16): Calculated 0x{calc_crc:04X} == Frame 0x{frame_crc:04X}")

if __name__ == "__main__":
    test_cltu_compliance()