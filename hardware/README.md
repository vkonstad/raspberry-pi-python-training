# hardware

The Raspberry Pi examples (GPIO, PWM, inputs, ADS1115, the serial port and a microcontroller). Run them on the Pi, from
this folder. Setup (the virtual environment sees the `RPi.GPIO` of the system):

```
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
```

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
| 11 | `Example_Hardware_11_Serial_Loopback.py`, `Example_Hardware_11_Serial_Loopback.c` | the serial port with a loopback wire, or with an ATmega2560 that sends every byte back (the `.c` file); see `Example_Hardware_11_Instructions.txt` |
| 12 | `Example_Hardware_12_Square_wave.c`, `Example_Hardware_12_Square_wave_Control.py` | a microcontroller (ATmega2560) makes a square wave; a menu on the Pi changes its period over the serial line; the 5 V TX of the Mega needs a voltage divider (1 kOhm + 2 kOhm) before the RXD pin of the Pi, see the header of the script |

Files that support the examples, in this folder: `requirements.txt`, and `db_config.py` for 09a / 09b. Those two need the
database container: start it from the folder `docker` (`cd ../docker`, `docker compose up -d`; see `../docker/README.md`).

Notes:
- Tested on a Raspberry Pi 3 with Raspberry Pi OS (Debian 13, Python 3.13), **without any hardware attached**, so the
  Python side is checked but not the signals or the ADS1115. On this system `RPi.GPIO` is the `rpi-lgpio` replacement.
  The C programs (11, 12) are for an ATmega2560 (Arduino Mega 2560); Example 11 compiled with `avr-gcc`, it was not run on a board.
- If a library is missing, try `sudo apt install python3-<name>` (for example `python3-guizero`).
- 09 and 10 need I2C: `sudo raspi-config` -> Interface Options -> I2C. 09 also needs the MariaDB container.
- The hardware PWM of 08a comes from the kernel and must be switched on once with a line in `config.txt`; the
  `pigpio` daemon is not available on Raspberry Pi OS trixie. The steps are in `Example_Hardware_08_Instructions.txt`.
- Hardware 11 and 12 use the serial port: switch it on and the login on it off first (`Example_Hardware_11_Instructions.txt`).
