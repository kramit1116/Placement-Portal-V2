"""Vercel runs this file for everything under /api. The app itself lives in backend/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'backend'))

from app import app  # noqa: E402,F401
