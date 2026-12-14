# Example Dashboard 04 - controlling a system from a web page: PWM with streamlit
# The sliders of the page set the frequency and the duty cycle of a PWM signal on GPIO12 (BCM numbering, an LED with a
# resistor to GND, as in Example Hardware 02 / 08a). The graph shows the square wave that this setting should produce:
# it is calculated from the two numbers, it is NOT a measurement of the pin.
# Without a Raspberry Pi (RPi.GPIO missing) the page works in simulation mode: the same page, the pin is not touched.
#
# On the Raspberry Pi, in a virtual environment that can also see the RPi.GPIO of the system:
#   python3 -m venv --system-site-packages .venv ; source .venv/bin/activate ; pip install -r requirements.txt
#   streamlit run Example_Dashboard_04_streamlit_PWM.py
# and open http://<IP of the Pi>:8501 . Do not run it together with Example Hardware 08a (the same pin).
#
# Concepts: widgets that control hardware, st.cache_resource (the PWM must live longer than one run of the script),
#           the frequency / period / duty cycle relation, the average voltage of a PWM signal, software PWM limits

import atexit

import altair as alt
import pandas as pd
import streamlit as st

PIN = 12                              # BCM numbering
PERIODS_SHOWN = 3                     # how many periods the graph shows
SUPPLY_V = 3.3                        # the high level of a Raspberry Pi pin

try:
    import RPi.GPIO as GPIO
except ImportError:                   # not a Raspberry Pi, or the library is not visible in this environment
    GPIO = None


class PwmOutput:
    """One PWM output that stays alive between the runs of the script (streamlit runs the script again at every click)."""

    def __init__(self):
        self.simulated = GPIO is None
        self.running = False
        self.pwm = None
        if not self.simulated:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(PIN, GPIO.OUT)
            self.pwm = GPIO.PWM(PIN, 100)
            atexit.register(self.close)

    def apply(self, on, frequency, duty):
        if self.simulated:
            self.running = on
        elif on and not self.running:
            self.pwm.start(duty)
            self.pwm.ChangeFrequency(frequency)
            self.running = True
        elif on:
            self.pwm.ChangeFrequency(frequency)
            self.pwm.ChangeDutyCycle(duty)
        elif self.running:
            self.pwm.stop()
            self.running = False

    def close(self):
        if not self.simulated and self.pwm is not None:
            self.pwm.stop()
            self.pwm = None           # the PWM object must be gone before cleanup(), or the library complains
            GPIO.cleanup(PIN)


@st.cache_resource
def get_output():
    return PwmOutput()


def waveform(frequency, duty):
    """The corners of an ideal square wave: time in milliseconds and the level in volts."""
    period_ms = 1000 / frequency
    high_ms = period_ms * duty / 100
    times, levels = [], []
    for k in range(PERIODS_SHOWN):
        start = k * period_ms
        times += [start, start + high_ms, start + high_ms, start + period_ms]
        levels += [SUPPLY_V if duty > 0 else 0, SUPPLY_V if duty > 0 else 0, 0, 0]
    if duty >= 100:                   # always high: no falling edge
        levels = [SUPPLY_V] * len(levels)
    return pd.DataFrame({"time (ms)": times, "volts": levels, "order": range(len(times))})


st.set_page_config(page_title="PWM control", layout="wide")
st.title("PWM control")

output = get_output()
controls, picture = st.columns([1, 2])

with controls:
    on = st.toggle("Output on", value=False)
    frequency = st.slider("Frequency (Hz)", 1, 1000, 10)
    duty = st.slider("Duty cycle (%)", 0, 100, 50)
    output.apply(on, frequency, duty)

    if output.simulated:
        st.info("Simulation mode: RPi.GPIO was not found, no pin is driven.")
    else:
        st.success(f"GPIO{PIN} is {'driven' if on else 'idle (the output is off)'}.")

    period_ms = 1000 / frequency
    st.metric("Period", f"{period_ms:.2f} ms")
    st.metric("High time", f"{period_ms * duty / 100:.2f} ms")
    st.metric("Average voltage", f"{SUPPLY_V * duty / 100:.2f} V")

with picture:
    st.subheader(f"The signal that should appear on GPIO{PIN}" + ("" if on else " (output is off)"))
    chart = (alt.Chart(waveform(frequency, duty))
             .mark_line(color="#1f77b4" if on else "#999999")
             .encode(x=alt.X("time (ms):Q"), y=alt.Y("volts:Q", scale=alt.Scale(domain=[-0.5, 4])), order="order:Q"))
    st.altair_chart(chart, width="stretch")
    st.caption("Drawn from the two sliders. The real pin is produced by software PWM, which gets less exact as the "
               "frequency rises: measure it (Example Hardware 08b, an oscilloscope) and compare.")

# Things to try:
#  - Move the frequency slider up with the LED connected: where does the blinking become a steady light? Why?
#  - Set the duty cycle to 0 and to 100: what does the graph show, and what does the pin do?
#  - Measure the pin with Example Hardware 08b (from a second Pi) or an oscilloscope at 10, 100, 1000 Hz and compare it
#    with the graph. Where do they differ, and why? (software PWM, Example Hardware 08a)
#  - Add a second slider and a second pin. What has to change in PwmOutput?
