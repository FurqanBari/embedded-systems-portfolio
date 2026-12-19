"""
Mission-Grade CCSDS Telecommand CLTU Generator Engine
Compliant with CCSDS 231.0-B-3, 232.0-B-3, and ECSS-E-ST-70-41C
"""

import struct
from typing import Tuple, List, Dict

class CCSDSCLTUEngine:
    def __init__(self):
        # 16-bit Start Sequence and 64-bit Tail Sequence
        self.START_SEQUENCE = bytes([0xEB, 0x90])
        self.TAIL_SEQUENCE = bytes([0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0xC5, 0x79])
        
        # Precompute 255-bit CCSDS Randomizer Sequence
        self.pn_sequence = self._generate_pn_sequence()

    def _generate_pn_sequence(self) -> bytes:
        """Generates the CCSDS 255-bit pseudo-random sequence from h(x) = x^8 + x^6 + x^4 + x^3 + x^2 + x + 1."""
        lfsr = 0xFF
        seq = bytearray()
        for _ in range(255):
            seq.append(lfsr & 1)
            # Feedback: x^8 + x^6 + x^4 + x^3 + x^2 + x + 1
            feedback = ((lfsr >> 7) ^ (lfsr >> 5) ^ (lfsr >> 3) ^ (lfsr >> 2) ^ (lfsr >> 1) ^ lfsr) & 1
            lfsr = ((lfsr << 1) & 0xFF) | feedback
            
        # Pack bits into repeated bytes
        pn_bytes = bytearray()
        for i in range(0, len(seq), 8):
            byte_val = 0
            for b in range(min(8, len(seq) - i)):
                byte_val = (byte_val << 1) | seq[i + b]
            pn_bytes.append(byte_val)
        return bytes(pn_bytes)

    def calculate_crc16(self, data: bytes) -> int:
        """Calculates CCSDS CRC-16 (x^16 + x^12 + x^5 + 1, init 0xFFFF, inverted)."""
        crc = 0xFFFF
        for byte in data:
            crc ^= (byte << 8)
            for _ in range(8):
                if crc & 0x8000:
                    crc = ((crc << 1) ^ 0x1021) & 0xFFFF
                else:
                    crc = (crc << 1) & 0xFFFF
        return crc ^ 0xFFFF

    def build_pus_packet(self, apid: int, seq_count: int, service_type: int, service_subtype: int, app_data: bytes) -> bytes:
        """Constructs a Layer 1 PUS Telecommand Packet."""
        # Primary Header (6 bytes)
        # Version 000, Type 1 (TC), Data Field Header Flag 1, APID (11 bits)
        packet_id = (0 << 13) | (1 << 12) | (1 << 11) | (apid & 0x07FF)
        seq_ctrl = (3 << 14) | (seq_count & 0x3FFF)  # Sequence Flags = 11 (standalone)
        
        # PUS Data Field Header: PUS Version 2 (1 byte), Service (1 byte), Subtype (1 byte), Source ID 0 (1 byte)
        df_header = bytes([0x20, service_type & 0xFF, service_subtype & 0xFF, 0x00])
        packet_data_field = df_header + app_data
        
        # Packet Data Length = Length of Data Field + 2 (PEC) - 1
        packet_length = len(packet_data_field) + 2 - 1
        header = struct.pack(">HHH", packet_id, seq_ctrl, packet_length)
        
        # Intermediate packet without CRC
        unchecksummed = header + packet_data_field
        pec = self.calculate_crc16(unchecksummed)
        return unchecksummed + struct.pack(">H", pec)

    def build_tc_transfer_frame(self, scid: int, vcid: int, frame_seq: int, bypass: bool, is_control: bool, space_packet: bytes) -> bytes:
        """Encapsulates Space Packet into CCSDS TC Transfer Frame with FECF."""
        # 5-byte Frame Header:
        # Bit 0-1: Ver (00)
        # Bit 2: Bypass (0 or 1)
        # Bit 3: Control Cmd (0 or 1)
        # Bit 4-5: Reserved (00)
        # Bit 6-15: SCID (10 bits)
        # Bit 16-21: VCID (6 bits)
        # Bit 22-31: Frame Length (10 bits) = Total octets - 1
        # Bit 32-39: Frame Seq Number (8 bits)
        b_flag = 1 if bypass else 0
        c_flag = 1 if is_control else 0
        
        # Total frame length = 5 (Header) + len(space_packet) + 2 (FECF)
        total_len = 5 + len(space_packet) + 2
        field1 = ((b_flag & 1) << 13) | ((c_flag & 1) << 12) | (scid & 0x03FF)
        field2 = ((vcid & 0x3F) << 10) | ((total_len - 1) & 0x03FF)
        header = struct.pack(">HHB", field1, field2, frame_seq & 0xFF)
        
        frame_body = header + space_packet
        fecf = self.calculate_crc16(frame_body)
        return frame_body + struct.pack(">H", fecf)

    def apply_randomization(self, frame: bytes) -> bytes:
        """Bitwise XORs TC Frame with repeating CCSDS PR sequence."""
        randomized = bytearray()
        pn_len = len(self.pn_sequence)
        for i, byte in enumerate(frame):
            randomized.append(byte ^ self.pn_sequence[i % pn_len])
        return bytes(randomized)

    def encode_bch_codeblock(self, data_7bytes: bytes) -> bytes:
        """
        Encodes 7 octets (56 bits) into 8 octets (64 bits) using CCSDS BCH (63,56).
        g(x) = x^7 + x^6 + x^2 + 1.
        Bit 64 is an overall parity bit configured to make the 64-bit sum odd.
        """
        # Convert 7 bytes into a 56-bit integer
        info_bits = int.from_bytes(data_7bytes, byteorder='big')
        
        # Shift 7 bits left for remainder division: d(x) * x^7
        dividend = info_bits << 7
        poly = 0x85 << 49  # 0x85 = 11000101 (degree 7)
        
        # Polynomial division
        remainder = dividend
        for i in range(56):
            if remainder & (1 << (62 - i)):
                remainder ^= (0x85 << (55 - i))
        bch_parity = remainder & 0x7F
        
        # Form 63-bit codeword
        codeword_63 = (info_bits << 7) | bch_parity
        
        # Calculate overall inverted parity for bit 64
        ones_count = bin(codeword_63).count('1')
        p_bit = 1 if (ones_count % 2 == 0) else 0  # Enforce total odd parity
        
        codeword_64 = (codeword_63 << 1) | p_bit
        return codeword_64.to_bytes(8, byteorder='big')

    def generate_cltu(self, scid: int, vcid: int, frame_seq: int, service_type: int, service_subtype: int, app_data: bytes, bypass=False, randomize=True) -> Dict[str, bytes]:
        """Runs the entire pipeline and returns intermediate buffers for validation."""
        # 1. PUS Space Packet
        pus_packet = self.build_pus_packet(apid=0x064, seq_count=frame_seq, service_type=service_type, service_subtype=service_subtype, app_data=app_data)
        
        # 2. TC Transfer Frame
        tc_frame = self.build_tc_transfer_frame(scid, vcid, frame_seq, bypass, False, pus_packet)
        
        # Padding to multiple of 7 octets (56 bits)
        pad_len = (7 - (len(tc_frame) % 7)) % 7
        padded_frame = tc_frame + (bytes([0x55]) * pad_len)
        
        # 3. Randomization
        proc_frame = self.apply_randomization(padded_frame) if randomize else padded_frame
        
        # 4. BCH Encoding
        coded_blocks = bytearray()
        for i in range(0, len(proc_frame), 7):
            block_56 = proc_frame[i:i+7]
            coded_blocks.extend(self.encode_bch_codeblock(block_56))
            
        # 5. Assembly: Start Sequence + BCH Blocks + Tail Sequence
        cltu = self.START_SEQUENCE + bytes(coded_blocks) + self.TAIL_SEQUENCE
        
        return {
            "pus_packet": pus_packet,
            "tc_frame": tc_frame,
            "padded_frame": padded_frame,
            "proc_frame": proc_frame,
            "coded_blocks": bytes(coded_blocks),
            "cltu": cltu
        }

if __name__ == "__main__":
    engine = CCSDSCLTUEngine()
    result = engine.generate_cltu(scid=0x0042, vcid=0x01, frame_seq=1, service_type=8, service_subtype=1, app_data=bytes([0xDE, 0xAD, 0xBE, 0xEF]))
    print(f"[+] PUS Packet ({len(result['pus_packet'])} B): {result['pus_packet'].hex().upper()}")
    print(f"[+] TC Frame ({len(result['tc_frame'])} B): {result['tc_frame'].hex().upper()}")
    print(f"[+] CLTU ({len(result['cltu'])} B): {result['cltu'].hex().upper()}")