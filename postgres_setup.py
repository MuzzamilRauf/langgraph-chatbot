# postgres_setup.py
import os
from dotenv import load_dotenv
import psycopg  # psycopg3
from langgraph.checkpoint.postgres import PostgresSaver

# Load environment variables
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("❌ DATABASE_URL not found in .env file")

# ✅ Connect with autocommit enabled
conn = psycopg.connect(DATABASE_URL, autocommit=True)

# ✅ Create PostgresSaver
checkpointer = PostgresSaver(conn)

# ✅ Setup checkpoints table (works now because of autocommit)
checkpointer.setup()

print("✅ PostgresSaver initialized and checkpoints table created")
