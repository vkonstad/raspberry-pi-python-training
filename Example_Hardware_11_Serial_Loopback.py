# Example Hardware 11 - Serial Loopback
# Tests the serial port of the Raspberry Pi with a LOOPBACK: a wire between the TXD and the RXD pin of the header
# (GPIO14 and GPIO15, "pinout" shows where) sends everything the program writes straight back to the program.
# The program sends 10 messages, reads them back, compares them and prints the round trip time of each one.
# If the serial port works for you, all 10 come back. If not, the program tells what to check.
# Setup and what to do when it does not work: Example_Hardware_11_Instructions.txt
#
# Run:  python3 Example_Hardware_11_Serial_Loopback.py [port] [baud]
#       port: /dev/serial0 by default; "loop://" is a loopback inside pyserial (no wire needed, to try the program)
#       baud: 115200 by default
# The wire can be replaced by a microcontroller that sends every byte back (Example_Hardware_11_Serial_Loopback.c,
# ATmega2560): the same program then talks to it.
#
# Concepts: the serial port (UART), 8N1, pyserial, timeouts, comparing sent and received data,
#           the kernel console on the serial port, groups and permissions (dialout)

import random
import re
import sys
import time
from pathlib import Path

import serial                                           # pyserial

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/serial0"
BAUD = int(sys.argv[2]) if len(sys.argv) > 2 else 115200
MESSAGES = 10
TIMEOUT_S = 1                                           # how long to wait for an answer


def console_on_serial():
    """True when the kernel console (a login) is attached to a serial port: it would answer our data."""
    try:
        cmdline = Path("/proc/cmdline").read_text()
    except OSError:                                     # not Linux
        return False
    return re.search(r"console=(serial0|ttyS0|ttyAMA0)", cmdline) is not None


def what_to_check():
    print()
    print("What to check:")
    print("  1. Is there a wire between TXD (GPIO14) and RXD (GPIO15)? With no wire nothing can come back.")
    print("  2. Is the serial hardware switched on?  sudo raspi-config -> Interface Options -> Serial Port")
    print("  3. Is the login shell on the serial port switched off? (same menu: login shell: No, hardware: Yes)")
    print("  4. Does the port belong to your user?  groups   must show dialout")
    print("  5. Try a lower baud rate:  python3 Example_Hardware_11_Serial_Loopback.py /dev/serial0 9600")
    print("  Details: Example_Hardware_11_Instructions.txt")


if console_on_serial():
    print("WARNING: the kernel console (a login) is attached to the serial port. It will react to the data of")
    print("this test and can spoil it. Switch it off with raspi-config (see Example_Hardware_11_Instructions.txt).")
    print()

try:
    ser = serial.serial_for_url(PORT, baudrate=BAUD, bytesize=serial.EIGHTBITS, parity=serial.PARITY_NONE,
                                stopbits=serial.STOPBITS_ONE, timeout=TIMEOUT_S)
except serial.SerialException as e:
    print(f"Cannot open {PORT}: {e}")
    text = str(e)
    if "Permission denied" in text:
        print("Your user is not allowed to use the port: sudo usermod -aG dialout $USER, then log out and in again.")
    elif "No such file" in text or "FileNotFoundError" in text:
        print(f"{PORT} does not exist: the serial hardware is probably not switched on (raspi-config).")
    sys.exit(1)

print(f"Serial port {PORT} at {BAUD} baud, 8N1")
if "ttyACM" in PORT or "ttyUSB" in PORT:                 # an Arduino restarts when the port is opened: let it start
    time.sleep(2)
ser.reset_input_buffer()                                # forget whatever was waiting in the port

good = 0
with ser:
    for number in range(1, MESSAGES + 1):
        sent = f"loopback {number} {random.randint(1000, 9999)}\n".encode()
        start = time.perf_counter()
        ser.write(sent)
        received = ser.read_until(b"\n")                # reads until the end of the line, or until the timeout
        milliseconds = (time.perf_counter() - start) * 1000
        if received == sent:
            good += 1
            print(f"{number:3d}  OK        {milliseconds:6.1f} ms  {received!r}")
        elif not received:
            print(f"{number:3d}  NO ANSWER (nothing came back in {TIMEOUT_S} s)")
        else:
            print(f"{number:3d}  DIFFERENT  sent {sent!r}  received {received!r}")

print()
print(f"Result: {good} of {MESSAGES} messages came back correctly.")
if good != MESSAGES:
    what_to_check()
sys.exit(0 if good == MESSAGES else 1)

# Things to try:
#  - Run it with "loop://" and then on /dev/serial0 with and without the wire. What is different?
#  - Raise the baud rate (230400, 460800, 921600): where do the first differences appear? Why can the serial
#    port of a Raspberry Pi 3 be less reliable at high speeds when the Bluetooth is on? (see the instructions)
#  - How long is the round trip at 9600 baud, how long at 115200? How many bits go through the wire for one message?
