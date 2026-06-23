"""
conftest.py
───────────
Pytest root configuration.
Adds the project root to sys.path so `from src.xxx import ...` resolves
correctly regardless of how pytest is invoked.
"""

import sys
from pathlib import Path

# Ensure the project root is on the path
sys.path.insert(0, str(Path(__file__).resolve().parent))
