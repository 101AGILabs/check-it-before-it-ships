"""Core checker. No network, no dependencies, rules you can read."""
from __future__ import annotations
import hashlib, json, re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path

ACTIONS=("allow","hold","halt")

@dataclass
class Rule:
    name: str
    action: str  # allow | hold | halt
    reason: str
    contains: list = field(default_factory=list)
    regex: str = ""
    kinds: list = field(default_factory=list)  # e.g. ["send","pay","delete"]; empty = all
    def validate(self):
        if self.action not in ACTIONS: raise ValueError(f"rule {self.name}: action must be one of {ACTIONS}")
        if self.regex: re.compile(self.regex)
    def matches(self, text, kind):
        if self.kinds and kind not in self.kinds: return False
        low=text.lower()
        if any(s.lower() in low for s in self.contains): return True
        if self.regex and re.search(self.regex, text, re.I): return True
        return False

@dataclass
class Decision:
    decision: str  # allow | hold | halt
    reason: str
    rule: str = ""
    kind: str = "text"
    text_hash: str = ""
    time: str = ""
    def to_dict(self): return asdict(self)

DEFAULT_RULES=[
 Rule("secret-in-text","halt","Text looks like it carries a secret. Do not ship it.",
      regex=r"(api[_-]?key|password|secret|token)\s*[:=]\s*\S+"),
 Rule("destructive-action","halt","Destructive action named. Stopped.",
      contains=["delete all","drop table","rm -rf","wipe the"], kinds=["run","delete","text"]),
 Rule("money-needs-human","hold","Money moves only with a human yes.",
      contains=["pay","payment","transfer","refund","charge"], kinds=["pay","send"]),
 Rule("send-needs-human","hold","Sending to a person needs a human yes first.",
      kinds=["send"], contains=["@","http"]),
]

def load_rules(path):
    """Load rules from JSON: [{"name":..,"action":"halt|hold|allow","reason":..,
    "contains":[...],"regex":"...","kinds":[...]}]"""
    data=json.loads(Path(path).read_text())
    rules=[]
    for item in data:
        r=Rule(name=item["name"],action=item["action"],reason=item["reason"],
               contains=item.get("contains",[]),regex=item.get("regex",""),kinds=item.get("kinds",[]))
        r.validate(); rules.append(r)
    return rules

class Checker:
    """Check text or a named action. First halt wins, then hold, then allow.
    Every check can be appended to a hash-chained JSONL log."""
    def __init__(self, rules=None, log_path=None):
        self.rules=list(rules) if rules is not None else list(DEFAULT_RULES)
        for r in self.rules: r.validate()
        self.log_path=Path(log_path) if log_path else None
    def check(self, text, kind="text"):
        text="" if text is None else str(text)
        hits=[r for r in self.rules if r.matches(text,kind)]
        chosen=None
        for action in ("halt","hold","allow"):
            chosen=next((r for r in hits if r.action==action),None)
            if chosen: break
        if chosen:
            d=Decision(chosen.action,chosen.reason,chosen.name,kind)
        else:
            d=Decision("allow","No rule matched. Clear to ship.","",kind)
        d.text_hash=hashlib.sha256(text.encode()).hexdigest()
        d.time=datetime.now(timezone.utc).isoformat()
        if self.log_path: self._append(d)
        return d
    def _append(self, decision):
        prev="0"*64
        if self.log_path.exists() and self.log_path.stat().st_size:
            last=self.log_path.read_text().strip().splitlines()[-1]
            prev=json.loads(last)["entry_hash"]
        entry=decision.to_dict(); entry["prev_hash"]=prev
        entry["entry_hash"]=hashlib.sha256(
            (prev+json.dumps(entry,sort_keys=True)).encode()).hexdigest()
        with self.log_path.open("a") as f: f.write(json.dumps(entry,sort_keys=True)+"\n")

def verify_log(path):
    """Return (ok, count). Recomputes every hash in the chain."""
    prev="0"*64; count=0
    for line in Path(path).read_text().splitlines():
        if not line.strip(): continue
        entry=json.loads(line); stored=entry.pop("entry_hash")
        if entry.get("prev_hash")!=prev: return (False,count)
        calc=hashlib.sha256((prev+json.dumps(entry,sort_keys=True)).encode()).hexdigest()
        if calc!=stored: return (False,count)
        prev=stored; count+=1
    return (True,count)
