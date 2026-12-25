# Check It Before It Ships

A small, clean verification kit. Before text or an action ships, check it
against plain rules you can read. Every check returns one of three decisions,
with the reason in plain words:

- **allow** — no rule matched. Clear to ship.
- **hold** — a human must say yes first.
- **halt** — stopped. Do not ship.

Every decision can be written to a hash-chained log, so the record of what
was checked, and why, cannot be quietly rewritten later. Each log entry
carries the hash of the entry before it. Change one line and the chain
breaks, and `verify-log` says so.

No network. No dependencies. Python 3.9 or newer. Rules are plain JSON.

## Quick start

```bash
python -m check_it_before_it_ships check "The meeting moved to Tuesday."
python -m check_it_before_it_ships check "Pay the supplier invoice." --kind pay
python -m check_it_before_it_ships check "password = do-not-ship" --log check-log.jsonl
python -m check_it_before_it_ships verify-log check-log.jsonl
```

Exit codes: `0` allow, `2` hold for a human, `3` halt. A script can stop
itself on the code alone.

## In your own code

```python
from check_it_before_it_ships import Checker

checker = Checker(log_path="check-log.jsonl")
decision = checker.check("Send the refund today.", kind="pay")
print(decision.decision)  # hold
print(decision.reason)    # Money moves only with a human yes.
```

## Your own rules

Rules are a JSON list. Each rule names what it catches and what happens:

```json
[
  {"name": "no-discount-without-yes", "action": "hold",
   "reason": "Discounts need a human yes first.",
   "contains": ["discount", "coupon"]},
  {"name": "no-home-address", "action": "halt",
   "reason": "A home address does not ship.",
   "regex": "\\b\\d{3,5} [A-Z][a-z]+ (St|Street|Ave|Avenue|Rd|Road)\\b"}
]
```

```bash
python -m check_it_before_it_ships check "send the coupon" --rules examples/rules.json
```

A rule can match on `contains` (plain words), on `regex`, and can limit
itself to action `kinds` such as `send`, `pay`, `delete`, or `run`.
When several rules match, halt beats hold, and hold beats allow.

The built-in starter rules halt on secrets in text and destructive actions,
and hold money moves and sends for a human yes. Replace them with your own
file whenever you like. The rules are yours to read and change.

## Honest limits

This kit checks what its rules name. A pass means no rule matched, not that
the text is proven safe. Write rules for the harms you care about, test
them, and keep a human on the hold decisions. That is the design: plain
rules, clear reasons, a record that holds.

## Tests

```bash
python -m pytest tests/ -q
```

## License

MIT. Use it, change it, ship it. Keep the copyright line.

Built by Anthony DeCicio, 101 AGI Labs. AUTONOMOUS. AI CONTAINED.
Safe to work with.
