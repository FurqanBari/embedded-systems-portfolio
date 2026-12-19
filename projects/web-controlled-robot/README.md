# Web-Controlled Robot (University Semester Project)

Raspberry Pi robot car driven from a browser over Wi-Fi.

- Flask web server (`Control_Robot_Using_Webpage.py`) with routes for forward / backward / left / right / stop
- L298N-style dual H-bridge motor control via `RPi.GPIO`
- Simple HTML control page in `templates/temp.html`

Set `Url_Address` in the script to your Raspberry Pi's IP address before running.
