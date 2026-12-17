import os
import psycopg2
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


def connection():
    url = _database_url()
    if url:
        con = psycopg2.connect(url)
    else:
        con = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            port=os.getenv("DB_PORT"),
        )
    print("Connection established")
    return con


conn = connection()