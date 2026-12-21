# Example Hardware 12 - the Raspberry Pi side: a small menu that controls the square wave of the microcontroller
# The microcontroller runs Example_Hardware_12_Square_wave.c (ATmega2560, 9600 baud 8N1). It makes a square wave on a pin
# and understands three text commands, each ended with a new line:   INC (longer period)  DEC (shorter)  GET (report).
# It also reports the period by itself every 10 seconds.
# This program shows a menu in the terminal: press 1, 2 or 3 (and Enter), the command goes to the microcontroller and
# its answer is printed on the screen. The answers (and the reports every 10 s) are printed by a second thread,
# because they can arrive at any time, also while the program waits for your key.
#
# Run:  python3 Example_Hardware_12_Square_wave_Control.py [port] [baud]
#       port: /dev/serial0 by default (the serial pins of the header), or /dev/ttyACM0 (the USB cable of an Arduino)
#       baud: 9600 by default (the same number as BAUD in the C program)
#
# Wiring to the header pins (set up the serial port first: Example_Hardware_11_Instructions.txt, loopback test):
#   Pi TXD (GPIO14)  ->  RX of the microcontroller (RX0, pin 0 of the Mega); direct: a 3.3 V "1" is high enough
#                        for a 5 V ATmega2560 (it needs about 3.0 V)
#   Pi RXD (GPIO15)  <-  TX of the microcontroller (TX0, pin 1 of the Mega); this one is a 5 V output and the pins of
#                        the Pi are NOT 5 V tolerant: use a voltage divider
#                            TX of the Mega ---[ 1 kOhm ]---+--- RXD of the Pi
#                                                           |
#                                                       [ 2 kOhm ]       5 V * 2 / (1 + 2) = 3.3 V
#                                                           |
#                                                          GND
#   GND of the Pi to GND of the microcontroller
# With the USB cable there is no wiring: the Arduino appears as /dev/ttyACM0 (do not use the pins 0 and 1 at the same
# time: they are the same UART). Opening the port resets an Arduino, so the program waits a little first.
#
# Concepts: a text protocol over a serial line, a reader thread next to the main loop, threading.Event to stop it,
#           a menu with input(), regular expressions, the relation period / frequency of a square wave

import re
import sys
import threading
import time

import serial                                           # pyserial

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/serial0"
BAUD = int(sys.argv[2]) if len(sys.argv) > 2 else 9600

MENU = {"1": ("INC", "longer period (+10 ms)"),
        "2": ("DEC", "shorter period (-10 ms)"),
        "3": ("GET", "ask for the period")}


def describe(line):
    """Adds the frequency to a line like 'OK PERIOD=110 ms' (period of the wave, 1000 / period in Hz)."""
    found = re.search(r"PERIOD=(\d+) ms", line)
    if found:
        line += f"   = {1000 / int(found.group(1)):.2f} Hz"
    return line


def reader(ser, stop):
    """Runs in its own thread: prints every line that arrives from the microcontroller."""
    while not stop.is_set():
        raw = ser.readline()                            # waits at most the timeout of the port, then returns b""
        if raw:
            print(f"\n  <- {describe(raw.decode(errors='replace').strip())}")


def print_menu():
    print()
    for key, (command, text) in MENU.items():
        print(f"  {key}  {command}  {text}")
    print("  q  quit")


try:
    ser = serial.Serial(PORT, BAUD, bytesize=serial.EIGHTBITS, parity=serial.PARITY_NONE,
                        stopbits=serial.STOPBITS_ONE, timeout=0.5)
except serial.SerialException as e:
    print(f"Cannot open {PORT}: {e}")
    if "Permission denied" in str(e):
        print("Your user is not allowed to use the port: sudo usermod -aG dialout $USER, then log out and in again.")
    elif "No such file" in str(e) or "FileNotFoundError" in str(e):
        print(f"{PORT} does not exist: see Example_Hardware_11_Instructions.txt (serial hardware), or check the USB cable.")
    sys.exit(1)

print(f"Serial port {PORT} at {BAUD} baud, 8N1")
time.sleep(2)                                           # an Arduino restarts when the port opens: let it start
ser.reset_input_buffer()

stop = threading.Event()
thread = threading.Thread(target=reader, args=(ser, stop), daemon=True)
thread.start()

try:
    ser.write(b"GET\n")                                 # to see at once whether somebody answers
    print("  -> GET")
    while True:
        print_menu()
        try:
            choice = input("Choice: ").strip().lower()
        except EOFError:                                # the input is closed (a file or a pipe)
            break
        if choice == "q":
            break
        if choice in MENU:
            command = MENU[choice][0]
            ser.write(command.encode() + b"\n")
            print(f"  -> {command}")
            time.sleep(0.3)                             # time for the answer to be printed before the menu returns
        elif choice:
            print("  Press 1, 2, 3 or q.")
except KeyboardInterrupt:
    print()
finally:
    stop.set()
    thread.join()
    ser.close()
    print("Closed.")

# Things to try:
#  - Press 1 several times and watch the LED (pin 13) of the board and the frequency that is printed. Where does the
#    microcontroller stop (MAX)? Which line of the C program decides it?
#  - Wait for the report every 10 seconds: which thread of the Pi prints it, and what would happen without the thread?
#  - Disconnect the wire and press 3. What do you see, and why is there no error message?
#  - Measure the wave with Example Hardware 08b on a second Pi, or an oscilloscope, and compare it with PERIOD.
