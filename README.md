<p align="center"><img src="assets/logo.png" alt="Blood Market" width="280"></p>

# Blood Market

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Market speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads one page of offers on one book (book_offers) — an issued currency against XRP — from a public node and returns them in a normalized shape with provenance. The spell speaks exactly one method, `book_offers`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_market fixtures/policy-testnet.txt FOO rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU 3
MARKET owner=rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT sequence=794131 gets=1|FOO|rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU pays_drops=1000 pays_xrp=0.001000 quality=1000 owner_funds=4600
MARKET_TOTAL offers=3
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=795042 retrieved_unix=1798243621 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live page of the fixture book against a control fetched in the same run, row for row, at the default page size and across the whole 41-offer fixture book.

## Caller

`market.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 market.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_market`, 1,859,072 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (a real book_offers page of the fixture book, captured 2026-12-25) and the spell rendered it whole
- Live run: the spell read the fixture book from the live node and matched the control row for row, including the full 41-offer page; the witness ledger matched the control's ledger reference
- Cross-check: `market.py check` — **AGREE** on all 4 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
