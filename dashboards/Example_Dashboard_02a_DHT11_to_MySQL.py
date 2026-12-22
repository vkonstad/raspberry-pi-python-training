# Example Dashboard 02a - DHT11 to MySQL
# Reads the DHT11 (data wire on GPIO4) ONCE and stores the temperature and the humidity in the MySQL / MariaDB
# database, then the program ends. It is made to be started every minute by cron:
# see Example_Dashboard_02a_Instructions.txt (database, virtual environment, crontab).
# Connection settings: db_config.py (the MariaDB container, see ../docker/README.md)
#
# Concepts: a cron job (a program that does one thing and ends), sensor retries, inserting into a database
#           (Example 10), logging (Example 12), UTC time stamps

import logging
import sys
import time
from datetime import datetime, timezone

import pymysql

from db_config import DB_CONFIG

DHT_TRIES = 5               # the DHT11 often fails to answer: try a few times, 2 seconds apart

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    import adafruit_dht
    import board
except Exception as e:      # cron does not use your virtual environment unless the command says so
    logging.error("The DHT11 library is not available (is the virtual environment used?): %s", e)
    sys.exit(1)


def read_dht11():
    """Returns (temperature, humidity) or None when the DHT11 does not answer."""
    dht = adafruit_dht.DHT11(board.D4)
    try:
        for _ in range(DHT_TRIES):
            try:
                temperature, humidity = dht.temperature, dht.humidity
                if temperature is not None and humidity is not None:
                    return temperature, humidity
            except (RuntimeError, OverflowError):       # a failed read; OverflowError when nothing answers
                pass
            time.sleep(2)
        return None
    finally:
        dht.exit()                                      # release GPIO4


def store(temperature, humidity):
    # The time is stored in UTC: Grafana expects the DATETIME values of the database in UTC
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute("CREATE TABLE IF NOT EXISTS Dht11Reading "
                           "(id INT AUTO_INCREMENT PRIMARY KEY, timestamp DATETIME, temperature FLOAT, humidity FLOAT)")
            cursor.execute("INSERT INTO Dht11Reading (timestamp, temperature, humidity) VALUES (%s, %s, %s)",
                           (now, temperature, humidity))
        connection.commit()
    finally:
        connection.close()


def main():
    reading = read_dht11()
    if reading is None:
        logging.warning("The DHT11 did not answer in %d tries: nothing stored this time", DHT_TRIES)
        return 1
    temperature, humidity = reading
    try:
        store(temperature, humidity)
    except pymysql.MySQLError as e:
        logging.error("Could not store the values: %s", e)
        return 1
    logging.info("Stored %s C and %s %% humidity", temperature, humidity)
    return 0


sys.exit(main())
