# SUPARCO / RESOLVE Space Camp 2026 — CubeSat Flight Software (OBDH)

**Result: 4th Place out of 20 national qualifying teams** — Flight Software Hackathon, Space Camp 2026, held at the University of Engineering and Technology (UET), Lahore, 10 October 2026 (World Space Week), hosted by SUPARCO / RESOLVE.

Two-person ITU team: **Furqan Bari** (onboard flight software / OBDH) and **Muhammad Nouman** (Edge AI payload — optical/thermal detection and multimodal sensor fusion). This folder contains Furqan's OBDH work only; the Edge AI payload work is Nouman's and is credited to him, not reproduced here.

![Space Camp 2026 certificate](images/space-camp-certificate.jpg)

## Experiment 04 — CCSDS Telecommand CLTU Generator (`experiment-04-cltu/`)
Ground-segment telecommand chain per CCSDS 232.0-B-3 / 231.0-B-3 and ECSS PUS-C:
- PUS space packet formatting with CRC-16 packet error control (`ccsds_cltu_engine.py`)
- TC transfer frame assembly, octet-boundary alignment/padding, frame error control
- BCH(63,56) channel coding with overall parity bit and CCSDS pseudo-randomization (LFSR)
- CLTU assembly with start/tail sequences, `.bin`/`.hex` export, PyQt6 GUI (`cltu_gui.py`) and CLI verification testbench (`verify_cltu.py`)

![CLTU pipeline](images/cltu-pipeline.png)
![CLTU generator GUI](images/cltu-gui.png)

## Experiment 05 — OBDH Housekeeping Telemetry Manager (`experiment-05-telemetry/`)
Onboard telemetry acquisition, dynamic rate scheduling and ECSS PUS packetization (Service 3 housekeeping, Service 1 verification):
- Parameter database across 5 subsystems (EPS, ADCS, OBC, COMM, Payload) with thread-safe blackboard (`param_db.py`)
- Deterministic multi-rate scheduler (4.0 / 1.0 / 0.2 Hz pools) with monotonic time-wheel and PUS packetizer (`scheduler.py`)
- Telecommand handler with runtime rate regrouping and safety interlocks (`tc_handler.py`)
- Circular FIFO downlink buffer, hex stream decoder (`parse_downlink_hex.py`), real-time PyQt6 mission-control dashboard (`obdh_gui.py`)

![OBDH architecture](images/obdh-architecture.png)
![OBDH telemetry dashboard](images/obdh-dashboard.png)

## Reports
- `Experiment-04-Report.docx` — CLTU generator design, packet/frame/codeblock structures and verification results
- `Experiment-05-Report.docx` — telemetry manager architecture, scheduling, packet layouts and test results

Diagrams extracted from the reports/presentation are in `images/`.
