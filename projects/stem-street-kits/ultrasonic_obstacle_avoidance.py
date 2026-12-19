import RPi.GPIO as GPIO
import time
from ultrasonicsensor import ultrasonicRead

# Motor pin setup
LEFT_FORWARD = 7
LEFT_BACKWARD = 11
RIGHT_FORWARD = 13
RIGHT_BACKWARD = 15

# Ultrasonic pins
TRIG = 16
ECHO = 18

GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

# Motor setup
GPIO.setup(LEFT_FORWARD, GPIO.OUT)
GPIO.setup(LEFT_BACKWARD, GPIO.OUT)
GPIO.setup(RIGHT_FORWARD, GPIO.OUT)
GPIO.setup(RIGHT_BACKWARD, GPIO.OUT)

# Ultrasonic setup
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

def stop():
    GPIO.output(LEFT_FORWARD, False)
    GPIO.output(LEFT_BACKWARD, False)
    GPIO.output(RIGHT_FORWARD, False)
    GPIO.output(RIGHT_BACKWARD, False)

def forward():
    GPIO.output(LEFT_FORWARD, True)
    GPIO.output(LEFT_BACKWARD, False)
    GPIO.output(RIGHT_FORWARD, True)
    GPIO.output(RIGHT_BACKWARD, False)

def backward():
    GPIO.output(LEFT_FORWARD, False)
    GPIO.output(LEFT_BACKWARD, True)
    GPIO.output(RIGHT_FORWARD, False)
    GPIO.output(RIGHT_BACKWARD, True)

def turn_left():
    GPIO.output(LEFT_FORWARD, False)
    GPIO.output(LEFT_BACKWARD, True)
    GPIO.output(RIGHT_FORWARD, True)
    GPIO.output(RIGHT_BACKWARD, False)

def turn_right():
    GPIO.output(LEFT_FORWARD, True)
    GPIO.output(LEFT_BACKWARD, False)
    GPIO.output(RIGHT_FORWARD, False)
    GPIO.output(RIGHT_BACKWARD, True)

try:
    while True:
        distance = ultrasonicRead(GPIO, TRIG, ECHO)
        print(f"Distance: {distance} cm")

        if distance == -1:
            stop()  # error reading
        elif distance > 30:
            forward()
        elif 10 < distance <= 30:
            turn_right()
            time.sleep(0.4)
        else:  # distance <= 10
            backward()
            time.sleep(0.5)
            turn_left()
            time.sleep(0.5)

        time.sleep(0.1)

finally:
    stop()
    GPIO.cleanup()
