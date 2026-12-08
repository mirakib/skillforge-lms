import os
import time

import psycopg

for attempt in range(30):
    try:
        with psycopg.connect(
            host=os.environ["DB_HOST"],
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=3,
        ) as connection:
            connection.execute("SELECT 1")
        break
    except psycopg.OperationalError:
        if attempt == 29:
            raise SystemExit("The service database is unavailable.")
        time.sleep(2)
