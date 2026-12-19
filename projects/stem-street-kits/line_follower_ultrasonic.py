import RPi.GPIO as GPIO
import time

# --- Pin Setup ---
GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

# Line sensors
LEFT_SENSOR = 21
RIGHT_SENSOR = 23
GPIO.setup(LEFT_SENSOR, GPIO.IN)
GPIO.setup(RIGHT_SENSOR, GPIO.IN)

# Motor pins
LEFT_FORWARD = 11
LEFT_BACKWARD = 13
RIGHT_FORWARD = 15
RIGHT_BACKWARD = 19

GPIO.setup(LEFT_FORWARD, GPIO.OUT)
GPIO.setup(LEFT_BACKWARD, GPIO.OUT)
GPIO.setup(RIGHT_FORWARD, GPIO.OUT)
GPIO.setup(RIGHT_BACKWARD, GPIO.OUT)

# Ultrasonic
TRIG = 16
ECHO = 18
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# Servo
SERVO = 12
GPIO.setup(SERVO, GPIO.OUT)
servo = GPIO.PWM(SERVO, 50)  # 50Hz
servo.start(0)

# --- Helper Functions ---
def distance(timeout=0.02):
    """Measure distance with ultrasonic (cm)"""
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    start = time.time()
    end = start

    # Wait for echo
    while GPIO.input(ECHO) == 0:
        start = time.time()
        if start - end > timeout:
            return 999
    while GPIO.input(ECHO) == 1:
        end = time.time()
        if end - start > timeout:
            return 999

    duration = end - start
    return (duration * 34300) / 2

def set_servo(angle):
    """Rotate servo to angle (0-180)"""
    duty = 2 + (angle/18)
    servo.ChangeDutyCycle(duty)
    time.sleep(0.3)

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

def left():
    GPIO.output(LEFT_FORWARD, False)
    GPIO.output(LEFT_BACKWARD, True)
    GPIO.output(RIGHT_FORWARD, True)
    GPIO.output(RIGHT_BACKWARD, False)

def right():
    GPIO.output(LEFT_FORWARD, True)
    GPIO.output(LEFT_BACKWARD, False)
    GPIO.output(RIGHT_FORWARD, False)
    GPIO.output(RIGHT_BACKWARD, True)

def backward():
    GPIO.output(LEFT_FORWARD, False)
    GPIO.output(LEFT_BACKWARD, True)
    GPIO.output(RIGHT_FORWARD, False)
    GPIO.output(RIGHT_BACKWARD, True)

# --- Main Loop ---
try:
    print("Line Follower + Obstacle Avoidance Robot Running...")
    while True:
        # Ultrasonic check
        dist = distance()
        print(f"Distance: {dist:.1f} cm")

        if dist < 25:  # Obstacle detected ahead
            stop()
            print("Obstacle ahead → scanning...")

            # Scan left & right
            set_servo(30)   # look left
            d_left = distance()
            set_servo(150)  # look right
            d_right = distance()
            set_servo(90)   # reset center

            print(f"Left: {d_left:.1f} cm | Right: {d_right:.1f} cm")

            # Decide detour
            if d_left > d_right:
                print("Turning left to avoid obstacle")
                left(); time.sleep(0.6)
                forward(); time.sleep(1.2)
                right(); time.sleep(0.6)
                forward(); time.sleep(1.0)
                right(); time.sleep(0.6)
                forward(); time.sleep(1.2)
                left(); time.sleep(0.6)
            else:
                print("Turning right to avoid obstacle")
                right(); time.sleep(0.6)
                forward(); time.sleep(1.2)
                left(); time.sleep(0.6)
                forward(); time.sleep(1.0)
                left(); time.sleep(0.6)
                forward(); time.sleep(1.2)
                right(); time.sleep(0.6)

            stop()
            print("Back on line...")
            time.sleep(0.5)

        else:
            # Line following mode
            if GPIO.input(LEFT_SENSOR) == 1 and GPIO.input(RIGHT_SENSOR) == 1:
                forward()
            elif GPIO.input(LEFT_SENSOR) == 0 and GPIO.input(RIGHT_SENSOR) == 1:
                left()
            elif GPIO.input(LEFT_SENSOR) == 1 and GPIO.input(RIGHT_SENSOR) == 0:
                right()
            else:
                stop()

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Exiting program...")

finally:
    servo.stop()
    GPIO.cleanup()
