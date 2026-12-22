Some entry-level examples towards understanding python, with raspberry pi as a target.

Every folder below is complete on its own: it holds the examples and every file they need (`requirements.txt`,
`db_config.py`, `sample.csv`, ...). Open a terminal **in the folder** of the examples you work with
and run them from there. Each folder has its own `README.md` with the order of the examples and the setup.

| Folder | What is in it |
|--------|---------------|
| `python_basics/` | Examples 00-09: Python, venv, input, lists and dictionaries, JSON/CSV, pandas, timing, threads |
| `linux/` | the Linux cheat sheet, the 30 minute console lab, the static IP settings of the Pi, and the two scripts the lab uses |
| `database/` | Example 10: Python and a MySQL / MariaDB database |
| `docker/` | the containers (MariaDB, Grafana): one `docker-compose.yml`, and what to start for which example |
| `network/` | Example 11: a TCP server and client with sockets |
| `hardware/` | the Raspberry Pi examples: GPIO, PWM, inputs, ADS1115, serial port and a microcontroller |
| `dashboards/` | iotplotter, DHT11 to the database with cron, Grafana, and streamlit pages (monitoring and control) |

A suggested order: `python_basics` -> `linux` -> `docker` -> `database` -> `network` -> `hardware` -> `dashboards`.

## Setup (the same in every folder)

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Linux / Raspberry Pi)
pip install -r requirements.txt
```

`python_basics/Example_01_Virtual_Environment.py` explains what this does and checks that your environment is set up
correctly. The `requirements.txt` of a folder lists only what that folder needs. The virtual environment (`.venv`) is
created inside the folder you work in.

Notes that apply to the whole repository:
- The examples were tried on a Raspberry Pi 3 with Raspberry Pi OS (Debian 13, Python 3.13), without any hardware
  attached for the `hardware/` and `dashboards/` folders. The details are in the README of each folder.
- Everything about containers is in `docker/`. The examples that need the database say so, and what to start is
  listed in `docker/README.md`.
- `db_config.py` (the connection settings of the database) and `Example_07_Simple_timing.py` are copies: `db_config.py` is in
  `database/`, `hardware/` and `dashboards/` (Python imports it from the folder of the script), `Example_07` is in
  `python_basics/` and `linux/`. If you change one, change the others too.
- Real passwords and API keys never go into the repository (`iotplotter_config.py` is in `.gitignore`).
