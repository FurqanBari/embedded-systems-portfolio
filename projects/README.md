# Projects

Enriched 2026-12-19 from Furqan's Google Drive (see `../DRIVE_INVENTORY.md`). Items marked *(unverified)* come from his profile/CV and were not found in Drive. No employer-proprietary code, ID documents, or other people's photos are included. One hard-coded Wi-Fi credential found in the EV code was redacted to placeholders before copying.

## 1. Autonomous Structural Health Monitoring via BLE Mesh & Sensor Fusion — `ble-mesh-structural-health-monitoring/`
Final-year project at ITU (2024–2025), supervised by Dr. Rehan Ahmed. Multi-node BLE Mesh network, custom PCBs (Proteus project files in Drive), vibration/accelerometer/gyro sensing, ML damage detection. **2nd Position, SparkUp Innovation Summit FYP Showcase, 20 June 2025** — certificate photo in `../assets/sparkup-fyp-runner-up.jpg`, poster PDF in the project folder. Drive also holds the full FYP report, mid report, and BLE code folders (nRF Connect mesh work).

## 2. EV Energy Monitoring & Charging Firmware — `ev-energy-metering/`
STEM Street project. AT32F421 MCU + BL0939 energy-metering IC (UART register driver: RMS voltage/current, active power), ESP-01 Wi-Fi via AT commands with MQTT, dual relay control, application state machine. Source files copied from Drive: `bl0939.c/h`, `esp_at.c/h`, `relay.c/h`, `app_sm.c/h`, `board_config.h` (Wi-Fi credentials redacted), `main.c`. Drive also has EV station/app requirement documents and OCPP research.

## 3. Agri-IoT — `agri-iot/`
Raspberry Pi 4 agriculture monitoring: DHT11 temperature/humidity, soil-moisture and rain sensing, LCD display, MQTT publishing (`Master_sis.py`). Photos of the wired prototype in `../assets/agri-iot-1.jpg` / `agri-iot-2.jpg`; presentation (`Agri Iot.pptx`) remains in Drive.

## 4. STEM Street Learning Kits — `stem-street-kits/`
Python projects built/taught at STEM Street: MeArm RoboArm keyboard control (`roboarm.py`), thermal camera (`thermalcam.py`), ultrasonic obstacle avoidance (`ultrasonic_obstacle_avoidance.py`), and ultrasonic radar (`radar.py`). Drive folders also cover MicroBit & SenseHat, Pico smart plant watering, park sensor, and line-following robot lectures.

## 5. Wearable Safety Device Firmware Uplift (Powersoft19) — description only
STM32F401xC → STM32F411CEU6, CC2564B → CC2564C (Bluetooth 5.1), custom I2C driver for MPS MP3320A LED driver, dual-target CMake build; RF range 60–75 m → 100–120 m. Employer-proprietary — no code or documents published.

## 6. Yocto Embedded Linux Image (Powersoft19) — description only *(unverified in Drive)*
Custom Yocto 5.0 Scarthgap distribution for Raspberry Pi 3B: meta-layers/recipes, device-tree overlays, RootFS hardening.

## 7. Bare-Metal STM32 Firmware & Dual-Stage OTA Bootloader *(unverified in Drive — empty `bootloader` folder found)*
Custom linker scripts, startup assembly, CMSIS I2C/UART/DMA drivers on STM32F401CCU6, per profile.

## 8. SUPARCO / RESOLVE Space Camp 2026 — CubeSat Flight Software (OBDH) — `suparco-spacecamp-obdh/`
**4th Place out of 20 national qualifying teams**, Flight Software Hackathon, UET Lahore, 10 Oct 2026. Two-person ITU team: Furqan (OBDH/flight software) + Muhammad Nouman (Edge AI payload, credited to him). Experiment 04: CCSDS telecommand CLTU generator (PUS packet, TC frame, BCH(63,56), LFSR randomization, PyQt6 GUI, verification testbench). Experiment 05: OBDH housekeeping telemetry manager (5 subsystems, multi-rate scheduling, ECSS PUS packetization, safety interlocks, dashboard). Code, both experiment reports, extracted diagrams/GUI screenshots and participation certificate included; the joint team presentation is not reproduced (it also contains the teammate's ML work).

## 9. Professional Experience (Powersoft19) — `professional-experience/`
High-level descriptions only (no client code/documents): SolusGuard panic-button uplift, Industrial Scientific Cobain/SafeCore safety platforms, Aeroqual PDI, AccuFIT audit, RGX IAR/wolfSSL migration, Yocto Embedded Linux.

## University semester projects (added 2026-12-19, per Furqan's approval)
- **Smart Irrigation System** — `smart-irrigation-system/`: Raspberry Pi 3 + Proteus, soil-moisture/temperature/rain sensing, LCD driver, relay pump control.
- **Web-Controlled Robot** — `web-controlled-robot/`: Flask + RPi.GPIO browser-driven robot car.
- **Arduino AM Transmitter** — `arduino-am-transmitter/`: ATmega328P timer-register RF carrier + ADC amplitude modulation (CC BY-SA based design, license retained).
- **ECG Signal Processing (Signals & Systems CEP)** — `ecg-signal-processing/`: MATLAB FIR filtering in time/frequency domains, R-peak detection, heart-rate estimation.
- **Cyclic Executive Scheduling (Embedded Systems)** — `cyclic-executive-scheduling/`: MILP (PuLP) energy-minimal real-time scheduling, notebook + report.
- **PlantCam NDVI** — `plantcam-ndvi/`: STEM Street Pi NoIR NDVI plant-health imaging (OpenCV/Picamera2).
- STEM Street kits also gained `park_sensor.py` (Instructables-credited) and `line_follower_ultrasonic.py`.
