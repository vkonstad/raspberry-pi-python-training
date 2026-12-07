Some entry-level examples towards understanding python, with raspberry pi as a target.

Static IP settings on raspberry pi included (`static_on_pi.txt`).

New to Linux? See the one-page `Linux_cheat_sheet.md` (SSH, files, permissions, packages, systemd, network).
When you are ready, `Linux_lab.md` is a 30 minute hands-on exercise (apt, htop, stress-ng) done entirely in the console.

## Setup

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Linux / Raspberry Pi)
pip install -r requirements.txt
```

`Example 01` explains what this does and checks that your environment is set up correctly.

## Order of the simple (non-hardware) examples

| # | File | Topic |
|---|------|-------|
| 00 | `Example_00_Hello.py` | Python works on my machine |
| 01 | `Example_01_Virtual_Environment.py` | venv, pip, requirements.txt |
| 02 | `Example_02_Basic_Input.py` | input, loops, exceptions |
| 03 | `Example_03_Arguments.py` | command-line arguments |
| 04 | `Example_04_Lists_and_Dictionaries.py` | the core data structures |
| 05 | `Example_05_JSON_and_CSV.py` | saving and loading data |
| 06 | `Example_06_Simple_Tables.py` | reading tables with pandas, plots |
| 07 | `Example_07_Simple_timing.py` | functions, measuring time |
| 08 | `Example_08_Simple_Threading.py` | threads |
| 09 | `Example_09_Pandas.py` | vectorized vs row-by-row processing |
| 10 | `Example_10_MySQL.py` | databases (needs the MariaDB container, below) |
| 11 | `Example_11a_Socket_Server.py`, `Example_11b_Socket_Client.py` | TCP client / server |
| 12 | `Example_12_CPU_Temperature_to_SQLite.py` | SQLite, runs on the Pi only; used by the cron / systemd tasks of the Linux lab |

Also: `Misc_example_01_UI.py`, a small window made with `guizero` (it needs a screen).

## Hardware examples (Raspberry Pi only)

| # | File | Topic |
|---|------|-------|
| 00 | `Example_Hardware_00_GPIO_from_terminal.txt` | handling the pins from the terminal (`pinout`, `pinctrl`) |
| 01, 01b | `Example_Hardware_01_GPIO.py`, `Example_Hardware_01b_GPIO_gpiozero.py` | blinking an LED with `RPi.GPIO` and with `gpiozero` |
| 02 | `Example_Hardware_02_PWM.py` | software PWM on an LED |
| 03 | `Example_Hardware_03_Input.py` | reading a button by polling |
| 04, 05, 06 | `Example_Hardware_04_Input_callback.py`, `Example_Hardware_05_Input_callback_2.py`, `Example_Hardware_06_Input_callback_3.py` | callbacks: the LED follows the button, toggle, and a callback that sends events to the main program through a queue |
| 07 | `Example_Hardware_07_Input_and_Output_Threads.py` | a button, a blinking LED and a fading LED (PWM) in three threads |
| 08a, 08b | `Example_Hardware_08a_PWM_Generator.py`, `Example_Hardware_08b_PWM_Frequency_Measurement.py` | software and hardware PWM, measured with two Pis; see `Example_Hardware_08_Instructions.txt` |
| 09a, 09b | `Example_Hardware_09a_ADS1115_to_MySQL.py`, `Example_Hardware_09b_Read_from_MySQL.py` | an ADS1115 value stored in the database every second, and read back; see `Example_Hardware_09_Instructions.txt` |
| 10 | `Example_Hardware_10_ADS1115_Threshold.py` | continuous reading of the ADS1115, moving average and a threshold with hysteresis |
| 11 | `Example_Hardware_11_Serial_Loopback.py` | the serial port with a loopback wire (later: a microcontroller); see `Example_Hardware_11_Instructions.txt` |

Notes:
- Tested on a Raspberry Pi 3 with Raspberry Pi OS (Debian 13, Python 3.13), **without any hardware attached**, so the
  Python side is checked but not the signals or the ADS1115. On this system `RPi.GPIO` is the `rpi-lgpio` replacement.
- If a library is missing, try `sudo apt install python3-<name>` (for example `python3-guizero`).
- 09 and 10 need I2C: `sudo raspi-config` -> Interface Options -> I2C. 09 also needs the MariaDB container (below).
- The hardware PWM of 08a comes from the kernel and must be switched on once with a line in `config.txt`; the
  `pigpio` daemon is not available on Raspberry Pi OS trixie. The steps are in `Example_Hardware_08_Instructions.txt`.

## Dashboards (not finished yet)

`Example_Dashboard_01_iotplotter.py` sends simulated values and the values of a DHT11 sensor (GPIO4) to a feed of
iotplotter.com. It works with a real feed; the steps (account, settings file, virtual environment, DHT11) are in
`Example_Dashboard_01a_Instructions.txt`. The DHT11 reading itself has not been tried with a sensor yet.

`Example_Dashboard_02a_DHT11_to_MySQL.py` stores a DHT11 reading in the database, and cron starts it every minute
(`Example_Dashboard_02a_Instructions.txt`). `Example_Dashboard_02b_Instructions.txt` shows how to start Grafana in a
container and connect it to that database to draw the values. The container steps, cron, the Grafana connection
and the storing in the database were tried on a Raspberry Pi 3 with a simulated sensor, not with a real DHT11.
(The menus of the Grafana web pages were not tried, only its API.)

`Example_Dashboard_03_streamlit.py` is not part of the course material yet. To continue with it we need:
- **streamlit** for Dashboard 03: it is not in the `apt` repositories of Raspberry Pi OS trixie, so it has to be installed
  with `pip` in a virtual environment (`requirements.txt` lists it; not tried on the Pi yet).
- **The MariaDB container running** (below) and **the data to show**: Dashboard 03 reads its own table `measurements`
  (filled with its "Add Measurement" button); to chart the ADS1115 values it has to read the table `AdcReading` that
  Example Hardware 09a fills.
- A decision on what Dashboard 03 should show.

## MariaDB (in Docker) for examples 10, Hardware 09 and Dashboard 02, and the streamlit dashboard

The database runs in a ready-made container, so nothing is installed on your machine except Docker
(Docker Desktop on Windows/macOS, or `docker.io` / Docker Engine on Linux). On a Raspberry Pi,
`Example_10_Mariadb_Test_Setup.txt` shows how to install Docker and start the database with `docker run`.
The same `docker-compose.yml` also defines a Grafana container for Dashboard 02b: it is only started with
`docker compose --profile grafana up -d`.

Start it, from the folder of this repository:

```
docker compose up -d
```

The first start downloads the image and creates the database `EmbeddedLab` with the user `labuser`
(see `docker-compose.yml`). Check that it is running and healthy:

```
docker compose ps
```

Useful commands:

```
docker compose logs mariadb                                        # what the database says
docker exec -it embedded-lab-db mariadb -ulabuser -plabpass EmbeddedLab   # SQL console, try: SHOW TABLES; SELECT * FROM Sensor;
docker compose down                                                # stop it (your data is kept)
docker compose down -v                                             # stop it and delete the data
```

Connection settings live in `db_config.py`, the defaults match the container
(`localhost`, port `3306`, `labuser`, `labpass`, `EmbeddedLab`). Override them with the environment
variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, e.g. to connect to a database on another machine.
The passwords in `docker-compose.yml` are for this lab only. Do not commit real passwords to the repository.
