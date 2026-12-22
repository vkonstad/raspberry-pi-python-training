# Example Dashboard 03 - a web dashboard with streamlit
# Shows the values that the other examples store in the database:
#   - the DHT11 (temperature, humidity)  <- Example_Dashboard_02a_DHT11_to_MySQL.py, table Dht11Reading
#   - the ADS1115 (volts)                <- Example_Hardware_09a_ADS1115_to_MySQL.py, table AdcReading
# The page reads the database only; it does not measure anything. Start (database running, see ../docker/README.md):
#   streamlit run Example_Dashboard_03_streamlit.py
# and open http://localhost:8501  (from another computer: http://<IP of the Pi>:8501)
#
# Concepts: streamlit (the script runs again from the top at every click), widgets,
#           st.fragment(run_every=...) for a page that refreshes itself, pandas time handling (UTC and local time)

from datetime import datetime, timedelta, timezone

import pandas as pd
import pymysql
import streamlit as st

from db_config import DB_CONFIG          # connection settings, see db_config.py

# For every source: the table, the columns to draw, and whether its times are stored in UTC.
# (02a stores UTC because Grafana expects it; 09a stores the local time of the Pi.)
SOURCES = {
    "DHT11 (temperature, humidity)": {"table": "Dht11Reading", "columns": ["temperature", "humidity"], "utc": True},
    "ADS1115 (volts)": {"table": "AdcReading", "columns": ["volts"], "utc": False},
}
RANGES = {"Last hour": timedelta(hours=1), "Last 6 hours": timedelta(hours=6),
          "Last 24 hours": timedelta(hours=24), "Last 7 days": timedelta(days=7)}


def fetch(source, time_range):
    """The rows of one table inside the time range, as a pandas table with the time in the local time zone."""
    now = datetime.now(timezone.utc).replace(tzinfo=None) if source["utc"] else datetime.now()
    columns = ", ".join(source["columns"])
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT timestamp, {columns} FROM {source['table']} "
                           "WHERE timestamp >= %s ORDER BY timestamp", (now - time_range,))
            rows = cursor.fetchall()
    finally:
        connection.close()
    data = pd.DataFrame(rows, columns=["timestamp"] + source["columns"])
    data["timestamp"] = pd.to_datetime(data["timestamp"])
    if source["utc"]:                                       # UTC -> the time zone of this computer, without the zone
        data["timestamp"] = data["timestamp"].dt.tz_localize("UTC").dt.tz_convert(datetime.now().astimezone().tzinfo)
        data["timestamp"] = data["timestamp"].dt.tz_localize(None)
    return data


st.set_page_config(page_title="Sensor dashboard", layout="wide")
st.title("Sensor dashboard")

source_name = st.sidebar.selectbox("Source", list(SOURCES))
range_name = st.sidebar.selectbox("Time range", list(RANGES), index=1)
refresh_s = st.sidebar.slider("Refresh every (seconds)", 5, 60, 10)
source = SOURCES[source_name]


@st.fragment(run_every=refresh_s)                           # only this part runs again, every refresh_s seconds
def show():
    try:
        data = fetch(source, RANGES[range_name])
    except pymysql.MySQLError as error:
        st.error(f"Database error: {error}")
        st.info("Is the database running?  docker compose up -d in the folder docker (see ../docker/README.md)")
        return
    if data.empty:
        st.warning(f"No values in table {source['table']} for this time range.")
        return

    last = data.iloc[-1]
    st.caption(f"{len(data)} values, the last one at {last['timestamp']:%Y-%m-%d %H:%M:%S}")
    metrics = st.columns(len(source["columns"]))
    for metric, column in zip(metrics, source["columns"]):
        metric.metric(column, f"{last[column]:.2f}", f"{last[column] - data.iloc[0][column]:+.2f} since the start")
    for column in source["columns"]:
        st.subheader(column)
        st.line_chart(data.set_index("timestamp")[column])
    with st.expander("The last 10 rows"):
        st.dataframe(data.tail(10).sort_values("timestamp", ascending=False), width="stretch")


show()

# Things to try:
#  - Run both 02a (or the simulated sensor) and 09a, and switch the source in the sidebar.
#  - Click anything: the whole script runs again from the top. What does that mean for variables? (see st.session_state)
#  - Add min / max / average of the range with data[column].min(), .max(), .mean().
#  - Why does the page query the database again and again instead of keeping the connection open?
