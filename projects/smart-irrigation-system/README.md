# Smart Irrigation System (University Semester Project)

Raspberry Pi 3 based automated irrigation controller, designed and simulated in Proteus (2021).

- Soil-moisture and temperature sensing via SPI ADC channels
- Rain sensor input — watering is skipped when rain is detected
- 16x2 LCD status display (4-bit GPIO interface, hand-written driver)
- Relay-driven water pump/motor control with threshold logic

`Smart_irrigation_system.py` is the controller firmware (Proteus Python for Raspberry Pi). The Proteus project file and third-party sensor simulation libraries from the original archive are not redistributed here.
