# EV Energy Monitoring & Charging Firmware

STEM Street project: energy metering and relay control for EV charging.

- **MCU:** AT32F421 (ARM Cortex-M4)
- **Metering:** BL0939 energy-metering IC over UART — RMS voltage/current, active power registers (`bl0939.c/h`)
- **Connectivity:** ESP-01 Wi-Fi via AT commands, MQTT publishing, SoftAP provisioning (`esp_at.c/h`)
- **Control:** dual relay driver (`relay.c/h`), application state machine (`app_sm.c/h`), board configuration (`board_config.h`)

Note: This is the early prototype firmware version. The current production iteration is maintained locally by the author and is not published here. Wi-Fi credentials in `board_config.h` are placeholders — set your own SSID/password or use SoftAP provisioning.
