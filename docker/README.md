# docker

Everything about the containers of the course is here, in one place: the database (MariaDB) for the examples that store
values, and Grafana for the dashboards. Nothing is installed on your machine except Docker (Docker Desktop on
Windows/macOS, or `docker.io` / Docker Engine on Linux). On a Raspberry Pi, `Example_10_Mariadb_Test_Setup.txt` shows how
to install Docker and, as an alternative, how to start only the database with `docker run`.

| File | What it is |
|------|------------|
| `docker-compose.yml` | the MariaDB container (database `EmbeddedLab`, user `labuser`) and, only on request, Grafana |
| `Example_10_Mariadb_Test_Setup.txt` | installing Docker on a Raspberry Pi, and starting MariaDB with `docker run` |

## What to start for which example

Open a terminal **in this folder** and run the command, then go back to the folder of the example.

| Example | Start | Notes |
|---------|-------|-------|
| `database/` Example 10 | `docker compose up -d` | the database |
| `hardware/` Hardware 09a, 09b | `docker compose up -d` | the database |
| `dashboards/` 02a, and the streamlit page 03 | `docker compose up -d` | the database |
| `dashboards/` 02b (Grafana) | `docker compose --profile grafana up -d` | the database and Grafana, `http://localhost:3000` |

It is one database for all the examples: you start it once, and the tables of the examples live side by side in it.

## Commands

```
docker compose up -d                                               # start the database
docker compose ps                                                  # is it running and "healthy"? (about a minute on a Raspberry Pi 3)
docker compose logs mariadb                                        # what the database says
docker exec -it embedded-lab-db mariadb -ulabuser -plabpass EmbeddedLab   # SQL console, try: SHOW TABLES; SELECT * FROM Sensor;
docker compose down                                                # stop it (your data is kept)
docker compose down -v                                             # stop it and delete the data
```

The first start downloads the image and creates the database. If it was interrupted and you get "Access denied" or
"Host is not allowed" for `labuser`, the database was left half created: `docker compose down -v` and then
`docker compose up -d` again, and wait until `docker compose ps` says `healthy` before doing anything else heavy on the Pi.

## Connection settings

The Python examples find the database through `db_config.py` (each of the folders `database/`, `hardware/` and
`dashboards/` has a copy). The defaults match the container: `localhost`, port `3306`, `labuser`, `labpass`, `EmbeddedLab`.
Override them with the environment variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, e.g. to connect to
a database on another machine. The passwords in `docker-compose.yml` are for this lab only. Do not commit real passwords
to the repository.
