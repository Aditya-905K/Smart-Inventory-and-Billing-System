import os
import time
import psycopg2
from psycopg2 import extensions
from dotenv import load_dotenv

load_dotenv()


def _database_url():
    """Neon connection string: Streamlit Secrets first, then .env / environment."""
    try:
        import streamlit as st
        url = st.secrets.get("DATABASE_URL")
        if url:
            return url
    except Exception:
        pass
    return os.getenv("DATABASE_URL")


def _new_connection():
    url = _database_url()
    if url:
        # Neon: keepalives + timeout so a waking database doesn't hang the app
        return psycopg2.connect(
            url,
            connect_timeout=10,
            keepalives=1,
            keepalives_idle=30,
            keepalives_interval=10,
            keepalives_count=5,
        )
    # Old local setup (DB_HOST, DB_NAME, ...) still works
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT"),
    )


class ResilientConnection:
    """Drop-in replacement for a psycopg2 connection that reconnects
    automatically when Neon has suspended and dropped the connection."""

    def __init__(self):
        self._con = None
        self._reconnect()

    def _reconnect(self, attempts=4):
        last_error = None
        for i in range(attempts):
            try:
                if self._con is not None:
                    try:
                        self._con.close()
                    except Exception:
                        pass
                self._con = _new_connection()
                print("Connection established")
                return
            except psycopg2.OperationalError as err:
                last_error = err
                time.sleep(2 * (i + 1))  # give Neon time to wake up
        raise last_error

    def _ensure(self):
        try:
            if self._con.closed:
                raise psycopg2.InterfaceError("connection closed")
            was_idle = (
                self._con.info.transaction_status == extensions.TRANSACTION_STATUS_IDLE
            )
            cur = self._con.cursor()
            cur.execute("SELECT 1")
            cur.close()
            if was_idle:
                self._con.rollback()
        except (psycopg2.InterfaceError, psycopg2.OperationalError):
            self._reconnect()
        except psycopg2.Error:
            self._con.rollback()

    def cursor(self, *args, **kwargs):
        self._ensure()
        return self._con.cursor(*args, **kwargs)

    def commit(self):
        return self._con.commit()

    def rollback(self):
        try:
            return self._con.rollback()
        except (psycopg2.InterfaceError, psycopg2.OperationalError):
            self._reconnect()

    def close(self):
        return self._con.close()

    def __getattr__(self, name):
        return getattr(self._con, name)


def connection():
    return ResilientConnection()


conn = connection()