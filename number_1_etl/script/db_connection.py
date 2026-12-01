import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_source_connection():
    return psycopg2.connect(
        host=os.getenv("SOURCE_DB_HOST"),
        port=os.getenv("SOURCE_DB_PORT"),
        database=os.getenv("SOURCE_DB_NAME"),
        user=os.getenv("SOURCE_DB_USER"),
        password=os.getenv("SOURCE_DB_PASSWORD")
    )


def get_dwh_connection():
    return psycopg2.connect(
        host=os.getenv("DWH_DB_HOST"),
        port=os.getenv("DWH_DB_PORT"),
        database=os.getenv("DWH_DB_NAME"),
        user=os.getenv("DWH_DB_USER"),
        password=os.getenv("DWH_DB_PASSWORD")
    )
