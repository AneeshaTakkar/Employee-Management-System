import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY environment variable is required")

    SESSION_TYPE = "filesystem"
    MONGO_URI = os.environ.get("MONGO_URI")
    if not MONGO_URI:
        raise RuntimeError("MONGO_URI environment variable is required")
