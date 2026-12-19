#!/usr/bin/python
#lcd lib
from signal import signal, SIGTERM, SIGHUP, pause
from rpi_lcd import LCD
#pip install rpi-lcd

import time
import os
import RPi.GPIO as GPIO
import Adafruit_DHT
from urllib.parse import urlparse
import paho.mqtt.client as paho
#pip install paho-mqtt
import os,sys


GPIO.setmode(GPIO.BOARD)
GPIO.setwarnings(False)

# Set sensor type : Options are DHT11,DHT22 or AM2302
sensor=Adafruit_DHT.DHT11

# Define GPIO to LCD mapping

lcd = LCD()

def safe_exit (signum, frame):
    exit(1)
signal(SIGTERM, safe_exit)
signal(SIGHUP,safe_exit)


DHT11_Sensor_Pin = 24 #gpio18 in board #on board pin 18
RELAY_PIN = 29                
SOIL_SENSOR_PIN = 31
Rain_SENSOR_PIN = 33   




GPIO.setup(RELAY_PIN,GPIO.OUT)   # Set pin function as output
GPIO.setup(SOIL_SENSOR_PIN,GPIO.IN)   # Set pin function as input
GPIO.setup(Rain_SENSOR_PIN,GPIO.IN)   # Set pin function as input


def on_connect(self, mosq, obj, rc):
    print("Connected with MQTT Server")
    
def on_publish(mosq, obj, mid):
    print("mid: " + str(mid))

def on_subscribe(mosq, obj, mid, granted_qos):
    print("Subscribed: " + str(mid) + " " + str(granted_qos))
    
mqttc = paho.Client()                        # object declaration
# Assign event callbacks
mqttc.on_connect = on_connect
mqttc.on_publish = on_publish
mqttc.on_subscribe = on_subscribe

url_str = os.environ.get('CLOUDMQTT_URL', 'tcp://broker.emqx.io:1883') 
url = urlparse(url_str)
mqttc.connect(url.hostname, url.port)
 
# Define delay between readings
delay = 5
#lcd_init()
lcd.text("welcome ",1)
time.sleep(2)
lcd.text("Smart Irrigation ",1)
lcd.text("Project",2)
time.sleep(2)
GPIO.output(RELAY_PIN,GPIO.HIGH)  #Relay OFf
motor_staus = 1
while 1:
    rc = mqttc.loop()
    Moisture_output = GPIO.input(SOIL_SENSOR_PIN)
    Rain_output = GPIO.input(Rain_SENSOR_PIN)
    print("Rain_output" + str(Rain_output))
    # Reading the DHT11 is very sensitive to timings and occasionally
    # the Pi might fail to get a valid reading. So check if readings are valid.
    # Use read_retry method. This will retry up to 15 times to
    # get a sensor reading (waiting 2 seconds between each retry).
    humidity, temperature = Adafruit_DHT.read_retry(sensor, DHT11_Sensor_Pin)
    if humidity is not None and temperature is not None:
        lcd.clear() # 000001 Clear display
        lcd.text("Temperature="+ str(temperature),1)
        lcd.text("Humidity ="+ str(humidity),2)
        mqttc.publish("hum",str(humidity))
        mqttc.publish("Tem",str(temperature))
        time.sleep(1)
        #print('Temp={0:0.1f}*C  Humidity={1:0.1f}% '.format(temperature, humidity))
    else:
        lcd.clear()
        lcd.text("Failed to connect",1)
        lcd.text("DHT11 sensor",2)
        time.sleep(1)
        break
    
    if(Rain_output == 1):
        if(((temperature > 30) and (humidity < 27)) or (Moisture_output == 1)):
            lcd.clear()
            lcd.text("Motor On",2)
            time.sleep(1)
            mqttc.publish("mot","1")
            GPIO.output(RELAY_PIN,GPIO.LOW)  #Relay ON
        else:
            lcd.clear()
            lcd.text("Motor OFF",2)
            time.sleep(1)
            mqttc.publish("mot","0")
            GPIO.output(RELAY_PIN,GPIO.HIGH)  #Relay ON
    else:
        GPIO.output(RELAY_PIN,GPIO.HIGH)  #Relay OFf
        mqttc.publish("mot","0")
        #Rain is detected do not start the motor
        lcd.clear()
        lcd.text("Rain Detected",1)
        lcd.text("Motor Stop",2)
        time.sleep(1)