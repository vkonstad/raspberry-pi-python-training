# Example Hardware 09b - Read from MySQL
# Prints the latest values that Example Hardware 09a stored in the database, to check that they arrive.
# It works on its own: if 09a has not run yet, the table is created (empty) and 0 values are reported.
# Connection settings: db_config.py

import pymysql

from db_config import DB_CONFIG

try:
    connection = pymysql.connect(**DB_CONFIG)
except pymysql.MySQLError as e:
    raise SystemExit(f"Cannot connect to the database: {e}")

with connection, connection.cursor() as cursor:
    # the same table as in Example Hardware 09a
    cursor.execute("CREATE TABLE IF NOT EXISTS AdcReading "
                   "(id INT AUTO_INCREMENT PRIMARY KEY, timestamp DATETIME, raw INT, volts FLOAT)")

    cursor.execute("SELECT COUNT(*) FROM AdcReading")
    print("Values stored:", cursor.fetchone()[0])

    cursor.execute("SELECT timestamp, raw, volts FROM AdcReading ORDER BY id DESC LIMIT 10")
    for timestamp, raw, volts in cursor.fetchall():
        print(f"{timestamp}  raw={raw:6d}  {volts:.4f} V")
