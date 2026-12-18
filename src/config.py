"""Read the keys from .env. The keys are never printed or logged."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = ROOT / "logs" / "lead_intake.log"

load_dotenv(ROOT / ".env", encoding="utf-8-sig")


def get_key(name):
    """Return a value from .env, or stop with a clear message."""
    value = os.getenv(name, "").strip()
    if not value or "replace-me" in value:
        raise SystemExit(f"STOP: {name} is missing. Open .env and add it.")
    return value
