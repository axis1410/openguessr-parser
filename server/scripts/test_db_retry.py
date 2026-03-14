import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ["DB_RETRIES"] = "3"
os.environ["DB_RETRY_INTERVAL"] = "0"

from unittest.mock import patch

with patch("db.psycopg.connect") as mock_connect:
    mock_connect.side_effect = Exception("connection refused")
    try:
        from db import wait_for_db
        wait_for_db()
    except SystemExit as e:
        if e.code == 1 and mock_connect.call_count == 3:
            print("PASS: Retried 3 times and exited with code 1")
            sys.exit(0)
print("FAIL: Expected 3 retries and sys.exit(1)")
sys.exit(1)
