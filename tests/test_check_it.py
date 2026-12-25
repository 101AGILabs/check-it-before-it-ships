import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from check_it_before_it_ships import Checker, Rule, load_rules, verify_log
from check_it_before_it_ships.cli import main

def test_allow_plain():
    d=Checker().check("The meeting moved to Tuesday at noon.")
    assert d.decision=="allow" and d.rule==""
def test_halt_secret():
    d=Checker().check("here is the api_key = abc123secret")
    assert d.decision=="halt" and d.rule=="secret-in-text"
def test_halt_destructive():
    assert Checker().check("delete all records",kind="run").decision=="halt"
def test_hold_money():
    d=Checker().check("pay the invoice today",kind="pay")
    assert d.decision=="hold" and d.rule=="money-needs-human"
def test_halt_beats_hold():
    d=Checker().check("pay now, password = hunter2",kind="pay")
    assert d.decision=="halt"
def test_custom_rules(tmp_path):
    p=tmp_path/"rules.json"
    p.write_text(json.dumps([{"name":"no-coupon","action":"hold",
        "reason":"Coupons need a human yes.","contains":["coupon"]}]))
    d=Checker(rules=load_rules(p)).check("send the coupon")
    assert d.decision=="hold" and d.rule=="no-coupon"
def test_bad_rule_rejected():
    try:
        Checker(rules=[Rule("x","maybe","no")]); assert False
    except ValueError: pass
def test_hash_chain_log(tmp_path):
    log=tmp_path/"log.jsonl"; c=Checker(log_path=log)
    c.check("hello"); c.check("delete all",kind="run"); c.check("pay it",kind="pay")
    ok,count=verify_log(log); assert ok and count==3
    lines=log.read_text().splitlines()
    entry=json.loads(lines[1]); entry["reason"]="tampered"
    lines[1]=json.dumps(entry,sort_keys=True); log.write_text("\n".join(lines)+"\n")
    ok,_=verify_log(log); assert not ok
def test_cli_exit_codes(capsys):
    assert main(["check","a plain hello"])==0
    assert main(["check","pay the bill","--kind","pay"])==2
    assert main(["check","password = x12345"])==3
    capsys.readouterr()
