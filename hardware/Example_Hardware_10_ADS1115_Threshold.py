# Example Hardware 10 - ADS1115 Threshold
# Reads the ADS1115 continuously (10 times per second), smooths the readings with a moving
# average and compares the average with a threshold: above it the LED is on and an alert is printed,
# below it the LED is off. Once per second the current values are printed. Stop with Ctrl+C.
# Wiring and setup: as in Example Hardware 09a (the voltage to measure on A0), plus an LED on LED_GPIO.
#
# Two ideas that appear in almost every sensor program:
#   - moving average: the last readings are averaged, so noise does not trigger false alerts
#   - hysteresis: the alert switches on above HIGH_V but off only below LOW_V (a lower value),
#     so a value hovering around one threshold does not make the LED flicker
#
# Concepts: continuous conversion of the ADS1115, moving average with collections.deque,
#           threshold comparison with hysteresis, drift-free timing, output driven by a measurement

import time
from collections import deque
from datetime import datetime
from smbus2 import SMBus
import RPi.GPIO as GPIO

I2C_BUS = 1
ADS_ADDRESS = 0x48
REG_CONVERSION = 0x00
REG_CONFIG = 0x01

# 0x4283 = 0 100 001 0 100 0 0 0 11 : input A0 against GND, range +-4.096 V,
#          CONTINUOUS conversion (the ADS1115 keeps measuring by itself), 128 samples/s
CONFIG = 0x4283
FULL_SCALE_V = 4.096

LED_GPIO = 20
SAMPLE_PERIOD_S = 0.1       # a reading every 0.1 s
AVERAGE_OF = 10             # the average of the last 10 readings (the last second)
HIGH_V = 2.0                # the alert starts above this average ...
LOW_V = 1.8                 # ... and ends below this one
PRINT_EVERY = 10            # print every 10th reading: once per second


def read_volts(bus):
    """Returns the latest conversion result in volts."""
    data = bus.read_i2c_block_data(ADS_ADDRESS, REG_CONVERSION, 2)
    raw = int.from_bytes(bytes(data), "big", signed=True)
    return raw * FULL_SCALE_V / 32768


GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_GPIO, GPIO.OUT)

readings = deque(maxlen=AVERAGE_OF)      # when full, adding a reading drops the oldest one
alert = False

try:
    with SMBus(I2C_BUS) as bus:
        bus.write_i2c_block_data(ADS_ADDRESS, REG_CONFIG, [CONFIG >> 8, CONFIG & 0xFF])
        time.sleep(0.02)                 # wait for the first conversion
        print(f"Alert above {HIGH_V} V, back to normal below {LOW_V} V (Ctrl+C to stop)")

        next_time = time.monotonic()
        count = 0
        while True:
            try:
                readings.append(read_volts(bus))
            except OSError as e:
                print("I2C error:", e)   # skip this reading and try again
            else:
                average = sum(readings) / len(readings)

                if not alert and average > HIGH_V:
                    alert = True
                    print(f"{datetime.now():%H:%M:%S}  ALERT: average {average:.3f} V is above {HIGH_V} V")
                elif alert and average < LOW_V:
                    alert = False
                    print(f"{datetime.now():%H:%M:%S}  back to normal: average {average:.3f} V is below {LOW_V} V")
                GPIO.output(LED_GPIO, alert)

                count += 1
                if count % PRINT_EVERY == 0:
                    print(f"{datetime.now():%H:%M:%S}  value {readings[-1]:.3f} V  "
                          f"average {average:.3f} V  {'ALERT' if alert else 'normal'}")

            next_time += SAMPLE_PERIOD_S
            time.sleep(max(0, next_time - time.monotonic()))
except FileNotFoundError:
    print(f"The I2C bus {I2C_BUS} does not exist: is I2C enabled (raspi-config)?")
except KeyboardInterrupt:
    print()
finally:
    GPIO.cleanup()

# Things to try:
#  - Turn the potentiometer slowly around 2 V. Where does the alert start, where does it end? Why not at the same value?
#  - Set AVERAGE_OF to 1 and then to 50. What happens to the noise, and to the reaction time?
#  - Set LOW_V equal to HIGH_V (no hysteresis) and turn the potentiometer around that value.
#  - Compare with Example Hardware 09a: single conversions on request versus continuous conversion.
