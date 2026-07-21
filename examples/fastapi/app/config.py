import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://fastapi:fastapi@127.0.0.1:3307/fastapi_demo",
)
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "mysql+pymysql://fastapi:fastapi@127.0.0.1:3307/fastapi_demo_test",
)
