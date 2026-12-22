# Example Hardware 09a - ADS1115 to MySQL
# Reads an analog voltage from an ADS1115 (16-bit analog-to-digital converter, I2C) once per
# second and stores it in a table of the MySQL / MariaDB database (see Example 10 and db_config.py).
# Stop with Ctrl+C.
#
# Wiring (the Pi works with 3.3 V, never feed the input with more than the supply voltage):
#   ADS1115 VDD -> 3.3 V,  GND -> GND,  SCL -> SCL,  SDA -> SDA,  ADDR -> GND (address 0x48)
#   the voltage to measure (e.g. the middle pin of a potentiometer between 3.3 V and GND) -> A0
# Setup:
#   sudo raspi-config  ->  Interface Options  ->  I2C  ->  enable
#   i2cdetect -y 1                   (the ADS1115 appears as 48)
#   pip install smbus2 pymysql       (inside the venv, see Example 01)
#   the MariaDB container must be running, see ../docker/README.md
#
# Concepts: I2C registers, raw value to volts, once-per-second timing without drift,
#           inserting into a database (Example 10), logging (Example 12), error handling

import logging
import sys
import time
from datetime import datetime
import pymysql
from smbus2 import SMBus

from db_config import DB_CONFIG

I2C_BUS = 1
ADS_ADDRESS = 0x48
REG_CONVERSION = 0x00       # the register with the result
REG_CONFIG = 0x01           # the register that sets the input, the range, the speed

# 0xC383 = 1 100 001 1 100 0 0 0 11
#          |  |   |  |  |         |
#          |  |   |  |  |         +- comparator disabled
#          |  |   |  |  +----------- 128 samples per second
#          |  |   |  +-------------- single conversion on request
#          |  |   +----------------- range +-4.096 V
#          |  +--------------------- input A0 against GND
#          +------------------------ start a conversion now
CONFIG = 0xC383
FULL_SCALE_V = 4.096        # the range selected above
PERIOD_S = 1                # one value every second

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def read_adc(bus):
    """Starts one conversion and returns (raw value, volts)."""
    bus.write_i2c_block_data(ADS_ADDRESS, REG_CONFIG, [CONFIG >> 8, CONFIG & 0xFF])
    time.sleep(0.01)                                  # one conversion takes about 8 ms at 128 samples/s
    data = bus.read_i2c_block_data(ADS_ADDRESS, REG_CONVERSION, 2)
    raw = int.from_bytes(bytes(data), "big", signed=True)     # 16 bits, positive or negative
    return raw, raw * FULL_SCALE_V / 32768


def store(connection, raw, volts):
    connection.ping(reconnect=True)                   # reconnects if the connection was lost meanwhile
    with connection.cursor() as cursor:
        cursor.execute("INSERT INTO AdcReading (timestamp, raw, volts) VALUES (%s, %s, %s)",
                       (datetime.now(), raw, volts))
    connection.commit()


try:
    connection = pymysql.connect(**DB_CONFIG)
except pymysql.MySQLError as e:
    sys.exit(f"Cannot connect to the database: {e}")

with connection.cursor() as cursor:
    cursor.execute("CREATE TABLE IF NOT EXISTS AdcReading "
                   "(id INT AUTO_INCREMENT PRIMARY KEY, timestamp DATETIME, raw INT, volts FLOAT)")
connection.commit()

try:
    with SMBus(I2C_BUS) as bus:
        logging.info("Started: one value every %s s (Ctrl+C to stop)", PERIOD_S)
        next_time = time.monotonic()
        while True:
            try:
                raw, volts = read_adc(bus)
                store(connection, raw, volts)
                logging.info("raw=%6d  %.4f V  stored", raw, volts)
            except (OSError, pymysql.MySQLError):
                # a problem with the ADS1115 or the database: log it and try again with the next value
                logging.exception("Could not read or store the value")
            next_time += PERIOD_S                     # the next time is counted from the plan, not from now
            time.sleep(max(0, next_time - time.monotonic()))
except FileNotFoundError:
    logging.error("The I2C bus %s does not exist: is I2C enabled (raspi-config)?", I2C_BUS)
except KeyboardInterrupt:
    logging.info("Stopped")
finally:
    connection.close()

# Things to try:
#  - Turn the potentiometer and watch the volts. Compare with a multimeter.
#  - Stop the database (docker compose stop mariadb, in the folder docker) for a few seconds and start it again. What happens to the values?
#  - The program schedules the next reading from "next_time", not with time.sleep(1). Why does it matter?
#  - Read another input (A1, A2, A3) or another range: which bits of CONFIG change?
#  - Draw the stored values in the streamlit dashboard of Example Dashboard 03.
