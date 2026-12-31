"""Check drafts against a human-written card, entirely offline."""
from .card import CardError, loads
from .engine import check

__version__ = "0.2.0"
__all__ = ["CardError", "check", "loads"]
