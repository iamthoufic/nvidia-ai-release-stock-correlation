"""
Shared settings and paths for the after-ChatGPT scripts.

API keys are NEVER stored in code. They are read from environment variables
(or from a local `.env` file at the repository root, which is git-ignored).
See `.env.example` for the variable names.
"""

import os
import sys
from pathlib import Path

# Announcement labels contain characters such as "—"; make sure printing them
# works on Windows consoles that default to a legacy code page.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

# ── Paths ────────────────────────────────────────────────────────────────────
AFTER_DIR = Path(__file__).resolve().parent
REPO_ROOT = AFTER_DIR.parent
DATA_DIR = AFTER_DIR / "data"
FIGURES_DIR = AFTER_DIR / "figures"

DAILY_CSV = DATA_DIR / "NVDA_ChatGPT_to_May2026.csv"
MINUTE_DIR = DATA_DIR / "minute"
PARTS_DIR = MINUTE_DIR / "parts"                  # raw API batches (resume cache)
MINUTE_CSV = MINUTE_DIR / "NVDA_minute_data.csv"
MINUTE_XML = MINUTE_DIR / "NVDA_minute_data.xml"
ANNOUNCEMENTS_DIR = DATA_DIR / "announcements"

# ── Study window ─────────────────────────────────────────────────────────────
SYMBOL = "NVDA"
EXCHANGE = "NASDAQ"
TIMEZONE = "America/New_York"
CHATGPT_DATE = "2022-11-30"   # ChatGPT public release = start of the "after" period
END_DATE = "2026-05-30"       # last day of the minute-level study window


def _load_dotenv(path: Path = REPO_ROOT / ".env") -> None:
    """Tiny .env reader (KEY=VALUE lines) so python-dotenv is not required."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_api_key(env_var: str) -> str:
    """Return the API key stored in `env_var`, or exit with a helpful message."""
    _load_dotenv()
    key = os.environ.get(env_var, "").strip()
    if not key:
        raise SystemExit(
            f"Missing API key: set the {env_var} environment variable "
            f"or add it to a .env file in the repository root (see .env.example)."
        )
    return key
