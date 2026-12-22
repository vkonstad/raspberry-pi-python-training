# database

Example 10 (`Example_10_MySQL.py`): Python talking to a MySQL / MariaDB database. Setup: `python -m venv .venv`, activate it,
`pip install -r requirements.txt` (pymysql). `db_config.py` (the connection settings) is in this folder.

Before you run it, start the database container, from the folder `docker` (see `../docker/README.md`):

```
cd ../docker
docker compose up -d
docker compose ps          # wait until it says "healthy"
cd ../database
python Example_10_MySQL.py
```

The same database is used by the examples of `../hardware` (09) and `../dashboards` (02, 03).
