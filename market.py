#!/usr/bin/env python3
"""Independent cross-check for Blood Market.

A second implementation in Python of the render. It runs the
Blood binary against the court's Blood Mock (the recorded
fixture), against a denying policy, and against the live XRPL
testnet node with a control this script fetches itself. The
fixture book changes only when this lane changes it, so the
live rows must match the control exactly.

Usage: python3 market.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_market")
PORT = 8918
NODE = "http://s.altnet.rippletest.net:51234/"
ISSUER = "rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU"


def render_xrp(drops: int) -> str:
    return f"{drops // 1_000_000}.{drops % 1_000_000:06d}"


def market_lines(result):
    out = []
    for o in result["offers"]:
        g = o["TakerGets"]
        out.append(
            f"MARKET owner={o['Account']} sequence={o['Sequence']} "
            f"gets={g['value']}|{g['currency']}|{g['issuer']} "
            f"pays_drops={o['TakerPays']} pays_xrp={render_xrp(int(o['TakerPays']))} "
            f"quality={o.get('quality', '-')} owner_funds={o.get('owner_funds', '-')}")
    out.append(f"MARKET_TOTAL offers={len(result['offers'])}")
    return out


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def book(limit=10):
    return rpc({"method": "book_offers", "params": [{
        "taker_gets": {"currency": "FOO", "issuer": ISSUER},
        "taker_pays": {"currency": "XRP"},
        "limit": limit, "ledger_index": "validated"}]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 market.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-book-offers.json")))
    want = market_lines(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-book-offers.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", "FOO", ISSUER, "10", lab_url])
        lines = proc.stdout.splitlines()
        rec_idx = recorded["result"].get("ledger_current_index") or recorded["result"].get("ledger_index")
        ok = (proc.returncode == 0 and lines[:-1] == want
              and kv(lines[-1]).get("ledger_index") == str(rec_idx))
        results.append(report("lab fixture market", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", "FOO", ISSUER, "10", lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    control = book()
    proc = run_spell(["fixtures/policy-testnet.txt", "FOO", ISSUER])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and lines[:-1] == market_lines(control)
    results.append(report("live testnet market", ok, f"stdout={proc.stdout!r}"))

    control = book(41)
    proc = run_spell(["fixtures/policy-testnet.txt", "FOO", ISSUER, "41"])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and lines[:-1] == market_lines(control) and len(control["offers"]) == 41
    results.append(report("live full fixture book", ok, f"stdout={proc.stdout!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
