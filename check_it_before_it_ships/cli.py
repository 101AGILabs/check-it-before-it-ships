"""Command line: check-it "text" [--kind send] [--rules rules.json] [--log log.jsonl]
Exit codes: 0 allow, 2 hold for human, 3 halt. verify-log checks the chain."""
from __future__ import annotations
import argparse, json, sys
from .core import Checker, load_rules, verify_log

def main(argv=None):
    p=argparse.ArgumentParser(prog="check-it",description="Check it before it ships.")
    sub=p.add_subparsers(dest="cmd")
    c=sub.add_parser("check"); c.add_argument("text"); c.add_argument("--kind",default="text")
    c.add_argument("--rules"); c.add_argument("--log")
    v=sub.add_parser("verify-log"); v.add_argument("path")
    a=p.parse_args(argv)
    if a.cmd=="verify-log":
        ok,count=verify_log(a.path); print(json.dumps({"ok":ok,"entries":count}))
        return 0 if ok else 1
    if a.cmd!="check": p.print_help(); return 64
    checker=Checker(rules=load_rules(a.rules) if a.rules else None, log_path=a.log)
    d=checker.check(a.text,kind=a.kind); print(json.dumps(d.to_dict(),indent=2))
    return {"allow":0,"hold":2,"halt":3}[d.decision]
if __name__=="__main__": sys.exit(main())
