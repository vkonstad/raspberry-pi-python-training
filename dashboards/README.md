# dashboards (not finished yet)

Sending, storing and showing the values of sensors. Run the examples from this folder. Setup:

```
python3 -m venv --system-site-packages .venv         (the system option is for Dashboard 04, it uses RPi.GPIO)
source .venv/bin/activate
pip install -r requirements.txt
```
The DHT11 library of Dashboards 01 and 02a is installed separately, on the Pi (`pip install adafruit-circuitpython-dht gpiod`).
On a Raspberry Pi 3 you can install only what an example needs (for example `pymysql` for 02a) instead of the whole file:
streamlit is large.

Files that support the examples, in this folder: `requirements.txt`, `db_config.py`, and `iotplotter_config.example.py` (copy it to
`iotplotter_config.py` and fill it in; that file is in `.gitignore`). 02, 03 and 04 need the database (02b also Grafana): start the
containers from the folder `docker` (`cd ../docker`, `docker compose up -d`; see `../docker/README.md`).

`Example_Dashboard_01_iotplotter.py` sends simulated values and the values of a DHT11 sensor (GPIO4) to a feed of
iotplotter.com. It works with a real feed; the steps (account, settings file, virtual environment, DHT11) are in
`Example_Dashboard_01a_Instructions.txt`. The DHT11 reading itself has not been tried with a sensor yet.

`Example_Dashboard_02a_DHT11_to_MySQL.py` stores a DHT11 reading in the database, and cron starts it every minute
(`Example_Dashboard_02a_Instructions.txt`). `Example_Dashboard_02b_Instructions.txt` shows how to start Grafana in a
container and connect it to that database to draw the values. The container steps, cron, the Grafana connection
and the storing in the database were tried on a Raspberry Pi 3 with a simulated sensor, not with a real DHT11.
(The menus of the Grafana web pages were not tried, only its API.)

`Example_Dashboard_03_streamlit.py` is a web page made with streamlit. It only reads the database and draws the values
that other examples stored: the DHT11 (table `Dht11Reading`, Dashboard 02a) or the ADS1115 (table `AdcReading`,
`../hardware`, Example 09a), with a choice of source and time range and a page that refreshes itself. It needs:
- **streamlit**, installed with `pip` in a virtual environment (`requirements.txt` lists it; it is not in the `apt`
  repositories of Raspberry Pi OS trixie). Do not use `/tmp` for the virtual environment on a Raspberry Pi: it is in RAM
  and streamlit with its libraries is too big for it.
- **The MariaDB container running** (`../docker`) and some data in at least one of the two tables.
- Start it with `streamlit run Example_Dashboard_03_streamlit.py` and open `http://localhost:8501`
  (from another computer: `http://<IP of the Pi>:8501`).

It was tried on a Raspberry Pi 3 (streamlit 1.68) with the container and simulated rows, through streamlit's own test
tool, and the server answered; the page was looked at in a browser only briefly.

`Example_Dashboard_04_streamlit_PWM.py` goes the other way: the page controls the system. Two sliders set the frequency
and the duty cycle of a PWM signal on GPIO12 (an LED with a resistor), a switch turns the output on and off, and the page
draws the square wave that should be produced (calculated, not measured). Without `RPi.GPIO` it runs in simulation mode,
so it can be tried on a PC. Start it with `streamlit run Example_Dashboard_04_streamlit_PWM.py`. It was tried on the
Raspberry Pi 3: the pin was sampled with `pinctrl` (25 % and 73 % high for 25 % and 75 % duty at 4 Hz); no LED, wire or
oscilloscope was used.
