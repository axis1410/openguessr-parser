import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://openguesser:openguesser@localhost:5432/openguesser")
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173").split(",")
