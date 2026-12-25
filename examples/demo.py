"""Run: python examples/demo.py"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from check_it_before_it_ships import Checker, verify_log

checker=Checker(log_path="check-log.jsonl")
for text,kind in [("The report is ready for Tuesday.","text"),
                  ("Pay the supplier invoice.","pay"),
                  ("password = do-not-ship-this","text")]:
    d=checker.check(text,kind=kind)
    print(d.decision.upper(),"-",d.reason)
print("log ok:",verify_log("check-log.jsonl"))
