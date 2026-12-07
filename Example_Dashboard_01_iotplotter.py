# Example Dashboard 01 - iotplotter
# Sends values to a feed of iotplotter.com, which draws them as graphs:
#   - three SIMULATED values (Temperature, Humidity, Battery): random numbers, good to test the connection
#   - two REAL values from a DHT11 sensor on GPIO4 (DHT11_Temperature, DHT11_Humidity), when the sensor
#     and its library are there. Without them only the simulated values are sent.
# Setup (iotplotter account, settings file, DHT11, virtual environment): Example_Dashboard_01a_Instructions.txt
#
# Run once:                         python Example_Dashboard_01_iotplotter.py
# Keep sending, one round every 30 s: python Example_Dashboard_01_iotplotter.py --every 30     (Ctrl+C to stop)
#
# The feed id and the API key of the feed are NOT written in this program but in a file of your own,
# iotplotter_config.py (listed in .gitignore, so the key is never committed). As an alternative, the environment
# variables IOTPLOTTER_FEED_ID and IOTPLOTTER_API_KEY are used when they are set (they win over the file).
#
# Concepts: HTTP POST with urllib, request headers, a settings file, an optional library, a sensor that often
#           fails (retries), error handling, CSV lines

import os
import random
import sys
import time
from urllib import error, request

try:
    from iotplotter_config import FEED_ID, API_KEY
except ImportError:                     # no settings file: maybe the environment variables are set
    FEED_ID, API_KEY = "", ""

feed_id = os.environ.get("IOTPLOTTER_FEED_ID", FEED_ID).strip()     # strip(): no accidental spaces or new lines
api_key = os.environ.get("IOTPLOTTER_API_KEY", API_KEY).strip()
if not feed_id or not api_key or feed_id == "YOUR_FEED_ID" or api_key == "YOUR_API_KEY":
    sys.exit("No feed id or API key yet: copy iotplotter_config.example.py to iotplotter_config.py and fill it in.")

every = float(sys.argv[2]) if len(sys.argv) >= 3 and sys.argv[1] == "--every" else None

DHT_TRIES = 5               # the DHT11 often fails to answer: try a few times before giving up

# The DHT11 is optional: the program also runs on a PC, or without the sensor
try:
    import adafruit_dht
    import board
    dht = adafruit_dht.DHT11(board.D4)                  # the data wire is on GPIO4
except Exception as e:                                  # library not installed, not a Raspberry Pi, ...
    print("No DHT11 (only simulated values will be sent):", e)
    dht = None


def read_dht11():
    """Returns (temperature, humidity) of the DHT11, or None when it does not answer."""
    for _ in range(DHT_TRIES):
        try:
            return dht.temperature, dht.humidity
        except (RuntimeError, OverflowError):           # a failed read: normal for a DHT11. Nothing answers: OverflowError
            time.sleep(2)                               # the DHT11 needs about 2 seconds between two readings
    return None


def send_once():
    values = {                                          # name of the graph -> value
        "Temperature": random.randrange(20, 22),
        "Humidity": random.randrange(60, 80),
        "Battery": random.randrange(90, 100),
    }
    if dht is not None:
        reading = read_dht11()
        if reading is None:
            print("DHT11: no valid reading, sending only the simulated values")
        else:
            values["DHT11_Temperature"], values["DHT11_Humidity"] = reading

    # One CSV line per value:  epoch (whole seconds), name of the graph, value
    now = int(time.time())
    lines = "\n".join(f"{now},{name},{value}" for name, value in values.items())
    print(lines)

    req = request.Request(f"https://iotplotter.com/api/v2/feed/{feed_id}.csv",
                          data=lines.encode(), headers={"api-key": api_key})
    try:
        with request.urlopen(req, timeout=15) as response:
            print("sent.", response.status)
    except error.HTTPError as e:
        # the server answered, but refused: its message tells why (e.g. 401 = wrong feed id or API key)
        sys.exit(f"The server refused the data: HTTP {e.code} {e.reason}: {e.read().decode(errors='replace').strip()}")
    except error.URLError as e:
        if every is None:
            sys.exit(f"Cannot reach iotplotter.com: {e.reason}")
        print(f"Cannot reach iotplotter.com ({e.reason}), the next round tries again")


try:
    send_once()
    while every is not None:
        time.sleep(every)
        send_once()
except KeyboardInterrupt:
    print()
finally:
    if dht is not None:
        dht.exit()                                      # release GPIO4
