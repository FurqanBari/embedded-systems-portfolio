# Arduino AM Transmitter (University Semester Project)

Low-power AM radio transmitter built on Arduino Nano/Uno (ATmega328P), using direct timer register programming — no libraries.

- Timer2 in CTC mode generates the RF carrier on pins D3/D11 (frequency selectable via OCR2 values)
- Timer1 fast-PWM + ADC free-running sampling (18.5 kS/s) amplitude-modulates the carrier from a microphone/audio input
- Interrupt-driven modulation: Timer1 overflow/compare ISRs gate the carrier output

Based on a Creative Commons Attribution-ShareAlike 4.0 licensed design (license notice retained in the source file), adapted for the course project carrier frequency.
