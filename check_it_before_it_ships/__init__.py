"""Check It Before It Ships: plain rules, clear decisions, chained log."""
from .core import Checker, Decision, Rule, load_rules, verify_log
__all__=["Checker","Decision","Rule","load_rules","verify_log"]
__version__="0.1.0"
