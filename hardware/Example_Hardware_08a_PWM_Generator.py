# Example Hardware 08a - PWM Generator
# Generates the SAME PWM signal (frequency and duty cycle) on two pins at the same time:
#   - SOFTWARE_GPIO: software PWM (RPi.GPIO, timed by the CPU)
#   - HARDWARE_GPIO: hardware PWM (the Linux kernel, timed by the chip)
# Measure them with Example Hardware 08b on the neighbour's Pi, one at a time: move the wire from
# one pin to the other and compare. Stop with Ctrl+C.
# The hardware PWM must be switched on first, see Example_Hardware_08_Instructions.txt
#
# The hardware PWM is controlled through files, no library is needed:
#   /sys/class/pwm/pwmchip0/export, pwm0/period, pwm0/duty_cycle, pwm0/enable   (times in nanoseconds)
#
# Concepts: software and hardware PWM, device tree overlay, controlling hardware through files (sysfs),
#           cleanup in finally

import sys
import time
from pathlib import Path
import RPi.GPIO as GPIO

SOFTWARE_GPIO = 12          # software PWM works on any pin
HARDWARE_GPIO = 18          # the pin of hardware PWM channel 0 (dtoverlay=pwm,pin=18,func=2)
FREQUENCY = 100             # Hz, the same on both pins
DUTY_CYCLE = 50             # % of the period the output is high

PWM_CHIP = Path("/sys/class/pwm/pwmchip0")
PWM_CHANNEL = PWM_CHIP / "pwm0"

if not PWM_CHIP.exists():
    sys.exit("The hardware PWM is not switched on: see Example_Hardware_08_Instructions.txt")


def write(path, value):
    """Writes a value into a file of /sys. Right after 'export' the new files need a moment to become writable."""
    for _ in range(20):
        try:
            Path(path).write_text(str(value))
            return
        except PermissionError:
            time.sleep(0.05)
    Path(path).write_text(str(value))       # last try: let the error show


software = None
exported = False

try:
    # hardware PWM: ask the kernel for the channel, then set the period and the high time, then switch on
    if not PWM_CHANNEL.exists():
        write(PWM_CHIP / "export", 0)
        exported = True
    period_ns = round(1_000_000_000 / FREQUENCY)
    write(PWM_CHANNEL / "period", period_ns)
    write(PWM_CHANNEL / "duty_cycle", period_ns * DUTY_CYCLE // 100)
    write(PWM_CHANNEL / "enable", 1)
    print(f"HARDWARE PWM: {FREQUENCY} Hz, duty {DUTY_CYCLE}% on GPIO{HARDWARE_GPIO}")

    # software PWM
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(SOFTWARE_GPIO, GPIO.OUT)
    software = GPIO.PWM(SOFTWARE_GPIO, FREQUENCY)
    software.start(DUTY_CYCLE)
    print(f"SOFTWARE PWM: {FREQUENCY} Hz, duty {DUTY_CYCLE}% on GPIO{SOFTWARE_GPIO}")

    print("Both run now (Ctrl+C to stop)")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print()
finally:
    if software is not None:
        software.stop()
        software = None                     # release the PWM object before the cleanup
    GPIO.cleanup()
    if PWM_CHANNEL.exists():
        write(PWM_CHANNEL / "enable", 0)
    if exported:
        write(PWM_CHIP / "unexport", 0)     # give the channel back

# Things to try:
#  - Measure both pins with Example Hardware 08b (move the wire). What differs between the two?
#  - Run "stress-ng --cpu 4 --timeout 60s" on this Pi while 08b measures each pin. Which signal suffers?
#  - Check the pins with "pinctrl get 12" and "pinctrl get 18". What does the function tell you?
#  - Try to use GPIO18 as a normal output while the overlay is active. What happens, and why?
#  - Compare the line dtoverlay=pwm,pin=18,func=2 with what raspi-config writes when you enable I2C.
