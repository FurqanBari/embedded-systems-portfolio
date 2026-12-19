"""
obdh_gui.py - Real-Time CubeSat OBDH Mission Control & Telemetry Dashboard
Framework: PyQt6
Includes Active FIFO Backlog Draining, Frame Inspection Freeze, and Anomaly Injection.
"""

import sys
import time
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton, QTextEdit, QTableWidget,
    QTableWidgetItem, QGroupBox, QGridLayout, QHeaderView, QProgressBar,
    QMessageBox
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QColor

from param_db import (
    ParameterDatabase, SubsystemSimulator,
    RATE_DISABLED, RATE_LOW, RATE_MED, RATE_HIGH
)
from scheduler import TelemetryManager, OBDHScheduler
from tc_handler import TelecommandHandler


class OBDHMissionControl(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CubeSat OBDH Telemetry Manager & TC Flight Console — RESOLVE 2026")
        self.resize(1340, 880)

        # 1. Initialize Flight Engine
        self.db = ParameterDatabase()
        self.simulator = SubsystemSimulator(self.db)
        self.simulator.start()

        self.tm = TelemetryManager(self.db)
        self.tc = TelecommandHandler(self.db)
        self.scheduler = OBDHScheduler(self.tm)
        self.scheduler.start()

        self.last_log_idx = 0
        self.freeze_hex_display = False

        # 2. Setup GUI Layout
        self.init_ui()

        # 3. Fast UI Refresh Timer (100 ms)
        self.ui_timer = QTimer(self)
        self.ui_timer.timeout.connect(self.update_dashboard)
        self.ui_timer.start(100)

        # 4. Downlink Drain Loop (Simulates RF Transmitter FIFO Flusher)
        self.drain_timer = QTimer(self)
        self.drain_timer.timeout.connect(self.process_downlink_channel)
        self.drain_timer.start(50)  # Flushes at 20 packets/sec when link is open

    def init_ui(self):
        central_widget = QWidget()
        main_layout = QHBoxLayout(central_widget)

        # ----------------------------------------------------------------------
        # LEFT PANEL: Multi-Rate Telemetry Streams
        # ----------------------------------------------------------------------
        left_panel = QVBoxLayout()

        header_box = QGroupBox("Spacecraft Bus Telemetry Status")
        hb_layout = QHBoxLayout(header_box)
        self.lbl_time = QLabel("OBC Monotonic Time: 0.00 s")
        self.lbl_time.setFont(QFont("Monospace", 10, QFont.Weight.Bold))
        self.lbl_status = QLabel("Flight Software: NOMINAL DOWNLINK ACTIVE")
        self.lbl_status.setStyleSheet("color: green; font-weight: bold;")
        hb_layout.addWidget(self.lbl_time)
        hb_layout.addWidget(self.lbl_status)
        left_panel.addWidget(header_box)

        # 4.0 Hz Table
        self.grp_high = QGroupBox("High-Rate Pool: 4.0 Hz (SID 0x0101 — 250 ms Tick)")
        self.grp_high.setStyleSheet("QGroupBox { font-weight: bold; color: #D32F2F; }")
        self.tbl_high = self._create_param_table()
        v1 = QVBoxLayout(self.grp_high)
        v1.addWidget(self.tbl_high)
        left_panel.addWidget(self.grp_high, 2)

        # 1.0 Hz Table
        self.grp_med = QGroupBox("Medium-Rate Pool: 1.0 Hz (SID 0x0102 — 1000 ms Tick)")
        self.grp_med.setStyleSheet("QGroupBox { font-weight: bold; color: #1976D2; }")
        self.tbl_med = self._create_param_table()
        v2 = QVBoxLayout(self.grp_med)
        v2.addWidget(self.tbl_med)
        left_panel.addWidget(self.grp_med, 2)

        # 0.2 Hz Table
        self.grp_low = QGroupBox("Low-Rate Pool: 0.2 Hz (SID 0x0103 — 5000 ms Tick)")
        self.grp_low.setStyleSheet("QGroupBox { font-weight: bold; color: #388E3C; }")
        self.tbl_low = self._create_param_table()
        v3 = QVBoxLayout(self.grp_low)
        v3.addWidget(self.tbl_low)
        left_panel.addWidget(self.grp_low, 2)

        main_layout.addLayout(left_panel, 6)

        # ----------------------------------------------------------------------
        # RIGHT PANEL: TC Uplink, Downlink FIFO, Hex Viewer, and Logs
        # ----------------------------------------------------------------------
        right_panel = QVBoxLayout()

        # Telecommand Uplink
        tc_box = QGroupBox("Ground Telecommand Uplink (PUS Service 128 / 3)")
        tc_grid = QGridLayout(tc_box)

        tc_grid.addWidget(QLabel("Select Telemetry Parameter:"), 0, 0)
        self.combo_param = QComboBox()
        for pid, p in sorted(self.db.params.items()):
            crit = " [CRITICAL]" if p.is_safety_critical else ""
            self.combo_param.addItem(f"0x{pid:04X} — {p.name} ({p.subsystem}){crit}", pid)
        tc_grid.addWidget(self.combo_param, 0, 1)

        tc_grid.addWidget(QLabel("Target Sampling Frequency:"), 1, 0)
        self.combo_rate = QComboBox()
        self.combo_rate.addItem("4.0 Hz (High Rate)", RATE_HIGH)
        self.combo_rate.addItem("1.0 Hz (Medium Rate)", RATE_MED)
        self.combo_rate.addItem("0.2 Hz (Low Rate)", RATE_LOW)
        self.combo_rate.addItem("0.0 Hz (Disabled)", RATE_DISABLED)
        tc_grid.addWidget(self.combo_rate, 1, 1)

        self.btn_send_tc = QPushButton("Transmit Rate Reconfiguration TC")
        self.btn_send_tc.setStyleSheet("background-color: #007ACC; color: white; font-weight: bold; padding: 6px;")
        self.btn_send_tc.clicked.connect(self.on_send_tc_clicked)
        tc_grid.addWidget(self.btn_send_tc, 2, 0, 1, 2)

        # Demo Automation Buttons
        demo_btn_layout = QHBoxLayout()
        self.btn_toggle_anomaly = QPushButton("Trigger Payload Burn Anomaly")
        self.btn_toggle_anomaly.setCheckable(True)
        self.btn_toggle_anomaly.setStyleSheet("background-color: #F57C00; color: white; font-weight: bold;")
        self.btn_toggle_anomaly.clicked.connect(self.on_toggle_anomaly)

        self.btn_demo_spike = QPushButton("Auto TC: Reconfigure 0x0041 -> 4Hz")
        self.btn_demo_spike.setStyleSheet("background-color: #388E3C; color: white; font-weight: bold;")
        self.btn_demo_spike.clicked.connect(self.on_demo_spike_clicked)

        self.btn_demo_fault = QPushButton("Safety Fault Injection: Batt -> Off")
        self.btn_demo_fault.setStyleSheet("background-color: #C2185B; color: white; font-weight: bold;")
        self.btn_demo_fault.clicked.connect(self.on_demo_fault_clicked)

        demo_btn_layout.addWidget(self.btn_toggle_anomaly)
        demo_btn_layout.addWidget(self.btn_demo_spike)
        demo_btn_layout.addWidget(self.btn_demo_fault)
        tc_grid.addLayout(demo_btn_layout, 3, 0, 1, 2)

        right_panel.addWidget(tc_box)

        # FIFO Downlink Buffer & Interruption Control
        buf_box = QGroupBox("Downlink Transmission & FIFO Ring Buffer")
        buf_layout = QVBoxLayout(buf_box)

        h_buf = QHBoxLayout()
        self.lbl_buf_count = QLabel("FIFO Buffer Queue: 0 / 500 Packets")
        self.lbl_buf_count.setFont(QFont("Monospace", 9, QFont.Weight.Bold))
        self.btn_toggle_dl = QPushButton("Simulate Radio Loss (Pause Downlink)")
        self.btn_toggle_dl.setCheckable(True)
        self.btn_toggle_dl.clicked.connect(self.on_toggle_downlink)
        h_buf.addWidget(self.lbl_buf_count)
        h_buf.addWidget(self.btn_toggle_dl)
        buf_layout.addLayout(h_buf)

        self.progress_buf = QProgressBar()
        self.progress_buf.setRange(0, 500)
        self.progress_buf.setValue(0)
        buf_layout.addWidget(self.progress_buf)
        right_panel.addWidget(buf_box)

        # PUS Hex Viewer with Freeze/Pause Feature
        hex_box = QGroupBox("Latest Downlinked PUS-3 Frame (Hex Stream)")
        hex_layout = QVBoxLayout(hex_box)

        h_hex = QHBoxLayout()
        self.lbl_hex_meta = QLabel("Frame Size: 0 Bytes | SID: None | CRC: 0x0000")
        self.btn_freeze_hex = QPushButton("Freeze Live Frame")
        self.btn_freeze_hex.setCheckable(True)
        self.btn_freeze_hex.setStyleSheet("font-weight: bold;")
        self.btn_freeze_hex.clicked.connect(self.on_freeze_hex_clicked)
        h_hex.addWidget(self.lbl_hex_meta)
        h_hex.addWidget(self.btn_freeze_hex)
        hex_layout.addLayout(h_hex)

        self.txt_hex = QTextEdit()
        self.txt_hex.setFont(QFont("Monospace", 8))
        self.txt_hex.setReadOnly(True)
        self.txt_hex.setMaximumHeight(75)
        hex_layout.addWidget(self.txt_hex)
        right_panel.addWidget(hex_box)

        # Live Flight Logs
        log_box = QGroupBox("PUS Execution Verification & Diagnostic Log Stream")
        log_layout = QVBoxLayout(log_box)
        self.txt_logs = QTextEdit()
        self.txt_logs.setFont(QFont("Monospace", 8))
        self.txt_logs.setReadOnly(True)
        log_layout.addWidget(self.txt_logs)
        right_panel.addWidget(log_box)

        main_layout.addLayout(right_panel, 5)
        self.setCentralWidget(central_widget)

    def _create_param_table(self) -> QTableWidget:
        tbl = QTableWidget(0, 5)
        tbl.setHorizontalHeaderLabels(["PID", "Parameter Name", "Subsystem", "Value", "Unit"])
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        return tbl

    def _populate_table(self, tbl: QTableWidget, pids: list):
        tbl.setRowCount(len(pids))
        for row, pid in enumerate(pids):
            p = self.db.get_parameter(pid)
            if not p:
                continue

            val_str = str(p.latest_value)
            if p.unit == "V":
                val_str = f"{p.latest_value / 100.0:.2f}"
            elif p.unit == "degC":
                val_str = f"{p.latest_value / 10.0:.1f}"
            elif p.unit == "deg/s":
                val_str = f"{p.latest_value / 100.0:.2f}"
            elif p.unit == "Flag":
                val_str = "ANOMALY (1)" if p.latest_value == 1 else "NOMINAL (0)"

            tbl.setItem(row, 0, QTableWidgetItem(f"0x{pid:04X}"))
            tbl.setItem(row, 1, QTableWidgetItem(p.name))
            tbl.setItem(row, 2, QTableWidgetItem(p.subsystem))

            val_item = QTableWidgetItem(val_str)
            val_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if p.pid == 0x0040 and p.latest_value == 1:
                val_item.setBackground(QColor("#FFCDD2"))  # Soft red highlight
            elif p.pid == 0x0041 and p.latest_value > 500:
                val_item.setBackground(QColor("#FFE0B2"))  # Soft orange for hot temperature
            tbl.setItem(row, 3, val_item)

            tbl.setItem(row, 4, QTableWidgetItem(p.unit))

    def update_dashboard(self):
        """Refreshes visual components every 100 ms."""
        now = time.monotonic()
        self.lbl_time.setText(f"OBC Monotonic Clock: {now:.2f} s")

        # 1. Update the 3 Rate Pools
        self._populate_table(self.tbl_high, self.db.get_pids_by_rate(RATE_HIGH))
        self._populate_table(self.tbl_med,  self.db.get_pids_by_rate(RATE_MED))
        self._populate_table(self.tbl_low,  self.db.get_pids_by_rate(RATE_LOW))

        # 2. Update FIFO Progress Meter
        buf_len = len(self.tm.downlink_buffer)
        self.lbl_buf_count.setText(f"FIFO Buffer Queue: {buf_len} / 500 Packets")
        self.progress_buf.setValue(buf_len)

        # 3. Stream Scheduler Output Logs
        current_logs = self.scheduler.telemetry_log
        if len(current_logs) > self.last_log_idx:
            for i in range(self.last_log_idx, len(current_logs)):
                self.txt_logs.append(current_logs[i])
            self.last_log_idx = len(current_logs)

    def process_downlink_channel(self):
        """Active consumer: Transmits/pops packets when the downlink is enabled."""
        if self.tm.downlink_enabled:
            if len(self.tm.downlink_buffer) > 0:
                # Pop oldest packet (FIFO) and downlink to Ground Station
                dispatched_pkt = self.tm.downlink_buffer.popleft()

                # Update the hex viewer if not frozen
                if not self.freeze_hex_display:
                    hex_str = " ".join(f"{b:02X}" for b in dispatched_pkt)
                    sid_val = (dispatched_pkt[14] << 8) | dispatched_pkt[15]
                    crc_val = dispatched_pkt[-2:].hex().upper()
                    self.lbl_hex_meta.setText(f"Frame Size: {len(dispatched_pkt)} Bytes | SID: 0x{sid_val:04X} | PEC/CRC: 0x{crc_val}")
                    self.txt_hex.setText(hex_str)

    def on_toggle_anomaly(self):
        """Toggles the simulated Payload Anomaly Flag and Hotspot Temp on demand."""
        if self.btn_toggle_anomaly.isChecked():
            self.db.manual_anomaly = True
            self.btn_toggle_anomaly.setText("Clear Payload Anomaly")
            self.btn_toggle_anomaly.setStyleSheet("background-color: #D32F2F; color: white; font-weight: bold;")
            self.txt_logs.append("<font color='red'><b>[PAYLOAD SENSOR]</b> Optical/Thermal edge detector reported active hotspot! Anomaly flag set to 1.</font>")
        else:
            self.db.manual_anomaly = False
            self.btn_toggle_anomaly.setText("Trigger Payload Burn Anomaly")
            self.btn_toggle_anomaly.setStyleSheet("background-color: #F57C00; color: white; font-weight: bold;")
            self.txt_logs.append("<font color='green'><b>[PAYLOAD SENSOR]</b> Hotspot normalized. Anomaly flag reset to 0.</font>")

    def on_freeze_hex_clicked(self):
        """Pauses the hex viewer updates so judges can inspect individual bytes."""
        if self.btn_freeze_hex.isChecked():
            self.freeze_hex_display = True
            self.btn_freeze_hex.setText("Resume Hex Stream")
            self.btn_freeze_hex.setStyleSheet("background-color: #7B1FA2; color: white; font-weight: bold;")
        else:
            self.freeze_hex_display = False
            self.btn_freeze_hex.setText("Freeze Live Frame")
            self.btn_freeze_hex.setStyleSheet("font-weight: bold;")

    def on_toggle_downlink(self):
        """Simulates ground station pass loss / link interruption."""
        if self.btn_toggle_dl.isChecked():
            self.tm.downlink_enabled = False
            self.btn_toggle_dl.setText("Resume Downlink (Drain Backlog)")
            self.btn_toggle_dl.setStyleSheet("background-color: #D32F2F; color: white; font-weight: bold;")
            self.lbl_status.setText("Flight Software: RADIO OCCULTATION (DOWNLINK BLOCKED)")
            self.lbl_status.setStyleSheet("color: red; font-weight: bold;")
            self.txt_logs.append("<font color='orange'><b>[COMM LINK]</b> Satellite lost ground station lock. Downlink suspended; accumulating in FIFO buffer.</font>")
        else:
            self.tm.downlink_enabled = True
            self.btn_toggle_dl.setText("Simulate Radio Loss (Pause Downlink)")
            self.btn_toggle_dl.setStyleSheet("")
            self.lbl_status.setText("Flight Software: NOMINAL DOWNLINK ACTIVE")
            self.lbl_status.setStyleSheet("color: green; font-weight: bold;")
            self.txt_logs.append("<font color='green'><b>[COMM LINK]</b> Radio contact re-established! Actively draining FIFO backlog to Ground Station.</font>")

    def on_send_tc_clicked(self):
        selected_pid = self.combo_param.currentData()
        target_rate = self.combo_rate.currentData()

        ok, msg, ack_pkt = self.tc.process_rate_change_tc(selected_pid, target_rate)
        color = "green" if ok else "red"
        self.txt_logs.append(f"<font color='{color}'><b>[GROUND TC]</b> {msg}</font>")
        self.txt_logs.append(f"<font color='gray'>[PUS-1 FRAME] {ack_pkt.hex().upper()}</font>")

        if not ok:
            QMessageBox.warning(self, "Telecommand Rejected", msg)

    def on_demo_spike_clicked(self):
        self.combo_param.setCurrentIndex(self.combo_param.findData(0x0041))
        self.combo_rate.setCurrentIndex(self.combo_rate.findData(RATE_HIGH))
        self.on_send_tc_clicked()

    def on_demo_fault_clicked(self):
        self.combo_param.setCurrentIndex(self.combo_param.findData(0x0001))
        self.combo_rate.setCurrentIndex(self.combo_rate.findData(RATE_DISABLED))
        self.on_send_tc_clicked()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OBDHMissionControl()
    window.show()
    sys.exit(app.exec())