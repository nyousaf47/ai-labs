import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

# The local Postgres from docker-compose.yml. Set DATABASE_URL in .env to use
# another one.
load_dotenv()
LOCAL_URL = "postgresql://labs:labs@localhost:5433/labs"


# Open a connection, turn on both extensions, and teach psycopg the vector
# type. The extensions must exist before register_vector().
def connect() -> psycopg.Connection:
    conn = psycopg.connect(os.environ.get("DATABASE_URL", LOCAL_URL), autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.execute("CREATE EXTENSION IF NOT EXISTS pg_textsearch")
    register_vector(conn)
    return conn
