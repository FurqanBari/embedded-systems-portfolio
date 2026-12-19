"""
PyQt6 CLTU Generator & Layer Inspector
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QSpinBox, QCheckBox, QPushButton, 
    QTextEdit, QTabWidget, QFileDialog, QGroupBox, QGridLayout
)
from PyQt6.QtGui import QFont
from ccsds_cltu_engine import CCSDSCLTUEngine

class CLTUApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CCSDS Telecommand CLTU Generator — SRDC-L / RESOLVE")
        self.resize(1100, 750)
        self.engine = CCSDSCLTUEngine()
        self.latest_outputs = {}
        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        layout = QHBoxLayout(main_widget)
        
        # Left Panel: Controls & Input
        controls_group = QGroupBox("TC / PUS Configuration")
        grid = QGridLayout(controls_group)
        
        grid.addWidget(QLabel("Spacecraft ID (SCID):"), 0, 0)
        self.scid_in = QSpinBox()
        self.scid_in.setRange(0, 1023)
        self.scid_in.setValue(66)
        grid.addWidget(self.scid_in, 0, 1)

        grid.addWidget(QLabel("Virtual Channel ID (VCID):"), 1, 0)
        self.vcid_in = QSpinBox()
        self.vcid_in.setRange(0, 63)
        self.vcid_in.setValue(1)
        grid.addWidget(self.vcid_in, 1, 1)

        grid.addWidget(QLabel("Frame Sequence No:"), 2, 0)
        self.seq_in = QSpinBox()
        self.seq_in.setRange(0, 255)
        self.seq_in.setValue(0)
        grid.addWidget(self.seq_in, 2, 1)

        grid.addWidget(QLabel("PUS Service Type:"), 3, 0)
        self.svc_in = QSpinBox()
        self.svc_in.setRange(0, 255)
        self.svc_in.setValue(8) # Function Management
        grid.addWidget(self.svc_in, 3, 1)

        grid.addWidget(QLabel("PUS Subtype:"), 4, 0)
        self.sub_in = QSpinBox()
        self.sub_in.setRange(0, 255)
        self.sub_in.setValue(1)
        grid.addWidget(self.sub_in, 4, 1)

        grid.addWidget(QLabel("Command Payload (Hex):"), 5, 0)
        self.payload_in = QLineEdit("01020304")
        grid.addWidget(self.payload_in, 5, 1)

        self.bypass_check = QCheckBox("Bypass Flag (Type-B Expedited)")
        grid.addWidget(self.bypass_check, 6, 0, 1, 2)

        self.rand_check = QCheckBox("Apply CCSDS Pseudo-Randomization")
        self.rand_check.setChecked(True)
        grid.addWidget(self.rand_check, 7, 0, 1, 2)

        self.gen_btn = QPushButton("Generate CCSDS CLTU")
        self.gen_btn.setStyleSheet("background-color: #007ACC; color: white; font-weight: bold; padding: 8px;")
        self.gen_btn.clicked.connect(self.process_generation)
        grid.addWidget(self.gen_btn, 8, 0, 1, 2)

        self.export_bin_btn = QPushButton("Export CLTU (.bin)")
        self.export_bin_btn.clicked.connect(self.export_binary)
        grid.addWidget(self.export_bin_btn, 9, 0, 1, 2)

        self.export_hex_btn = QPushButton("Export CLTU (.hex)")
        self.export_hex_btn.clicked.connect(self.export_hex)
        grid.addWidget(self.export_hex_btn, 10, 0, 1, 2)

        layout.addWidget(controls_group, 1)

        # Right Panel: Multi-Stage Inspector Tabs
        self.tabs = QTabWidget()
        self.tab_pus = QTextEdit()
        self.tab_tc = QTextEdit()
        self.tab_coded = QTextEdit()
        self.tab_cltu = QTextEdit()
        
        font = QFont("Monospace", 9)
        for t in [self.tab_pus, self.tab_tc, self.tab_coded, self.tab_cltu]:
            t.setFont(font)
            t.setReadOnly(True)

        self.tabs.addTab(self.tab_pus, "1. PUS Space Packet")
        self.tabs.addTab(self.tab_tc, "2. TC Transfer Frame")
        self.tabs.addTab(self.tab_coded, "3. BCH Codeblocks")
        self.tabs.addTab(self.tab_cltu, "4. Complete CLTU")

        layout.addWidget(self.tabs, 2)
        self.setCentralWidget(main_widget)

    def _format_dump(self, data: bytes) -> str:
        hex_dump = " ".join(f"{b:02X}" for b in data)
        bin_dump = " ".join(f"{b:08b}" for b in data)
        return f"--- HEXADECIMAL ({len(data)} Octets) ---\n{hex_dump}\n\n--- BINARY STREAM ---\n{bin_dump}"

    def process_generation(self):
        try:
            payload = bytes.fromhex(self.payload_in.text().replace(" ", ""))
        except ValueError:
            payload = b""

        self.latest_outputs = self.engine.generate_cltu(
            scid=self.scid_in.value(),
            vcid=self.vcid_in.value(),
            frame_seq=self.seq_in.value(),
            service_type=self.svc_in.value(),
            service_subtype=self.sub_in.value(),
            app_data=payload,
            bypass=self.bypass_check.isChecked(),
            randomize=self.rand_check.isChecked()
        )

        self.tab_pus.setText(self._format_dump(self.latest_outputs["pus_packet"]))
        self.tab_tc.setText(self._format_dump(self.latest_outputs["tc_frame"]))
        self.tab_coded.setText(self._format_dump(self.latest_outputs["coded_blocks"]))
        self.tab_cltu.setText(self._format_dump(self.latest_outputs["cltu"]))

    def export_binary(self):
        if "cltu" not in self.latest_outputs:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Binary CLTU", "telecommand.bin", "Binary Files (*.bin)")
        if path:
            with open(path, "wb") as f:
                f.write(self.latest_outputs["cltu"])

    def export_hex(self):
        if "cltu" not in self.latest_outputs:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Hex CLTU", "telecommand.hex", "Hex Text Files (*.hex)")
        if path:
            with open(path, "w") as f:
                f.write(self.latest_outputs["cltu"].hex().upper())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CLTUApp()
    window.show()
    sys.exit(app.exec())