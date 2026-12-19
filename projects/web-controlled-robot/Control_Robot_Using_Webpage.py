from flask import Flask, redirect, url_for, request, render_template
import RPi.GPIO as GPIO     # GPIO library
import time

# from cv2 import *        # ❌ COMMENTED (video)
# import cv2               # ❌ COMMENTED

GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

Motor_In1 = 29
Motor_In2 = 31
Motor_In3 = 33
Motor_In4 = 35

GPIO.setup(Motor_In1, GPIO.OUT)
GPIO.setup(Motor_In2, GPIO.OUT)
GPIO.setup(Motor_In3, GPIO.OUT)
GPIO.setup(Motor_In4, GPIO.OUT)

GPIO.output(Motor_In1, False)
GPIO.output(Motor_In2, False)
GPIO.output(Motor_In3, False)
GPIO.output(Motor_In4, False)

# video_capture = cv2.VideoCapture(0)   # ❌ COMMENTED

Url_Address = "<raspberry-pi-ip>"
app = Flask(__name__)

# ---------------- ROUTES ----------------

@app.route('/Forward', methods=['POST', 'GET'])
def Forward():
    GPIO.output(Motor_In1, True)
    GPIO.output(Motor_In2, False)
    GPIO.output(Motor_In3, True)
    GPIO.output(Motor_In4, False)
    return render_template("temp.html", HTML_address=Url_Address)

@app.route('/Backward', methods=['POST', 'GET'])
def Backward():
    GPIO.output(Motor_In1, False)
    GPIO.output(Motor_In2, True)
    GPIO.output(Motor_In3, False)
    GPIO.output(Motor_In4, True)
    return render_template("temp.html", HTML_address=Url_Address)

@app.route('/left', methods=['POST', 'GET'])
def left():
    GPIO.output(Motor_In1, True)
    GPIO.output(Motor_In2, False)
    GPIO.output(Motor_In3, False)
    GPIO.output(Motor_In4, True)
    return render_template("temp.html", HTML_address=Url_Address)

@app.route('/right', methods=['POST', 'GET'])
def right():
    GPIO.output(Motor_In1, False)
    GPIO.output(Motor_In2, True)
    GPIO.output(Motor_In3, True)
    GPIO.output(Motor_In4, False)
    return render_template("temp.html", HTML_address=Url_Address)

@app.route('/stop', methods=['POST', 'GET'])
def stop():
    GPIO.output(Motor_In1, False)
    GPIO.output(Motor_In2, False)
    GPIO.output(Motor_In3, False)
    GPIO.output(Motor_In4, False)
    return render_template("temp.html", HTML_address=Url_Address)

@app.route('/')
def login():
    return render_template("temp.html", HTML_address=Url_Address)

if __name__ == '__main__':
    app.run(Url_Address, 8080, threaded=True)
