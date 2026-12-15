# fin-escrow-state

Multi-party escrow state machine tracking funded, delivered, partially-released, disputed, and refunded flows with role-guarded transitions. Written in Python for fintech, ledgers, pricing, and risk mathematics, it runs locally and its test suite is fully testable offline.

## Problem

Escrow correctness is about who may do what, when. This machine guards every transition by actor role and state, supports milestone partial releases, and arbiter resolution.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the demo lifecycle:

```bash
fin-escrow-state --amount 100000 --json
```

3. Python API:

```bash
python3 -c "from fin_escrow_state import Escrow; e=Escrow('e1','b','s','a',100); e.fund('b'); print(e.snapshot()['state'])"
```

## Architecture

States: created → funded → delivered → released/partially_released, with funded/delivered/partial → disputed → arbiter resolve (release/refund/split). Held/released/refunded minor units always sum to the funded amount; history logs every transition.

## Usage

```python
from fin_escrow_state import Escrow

escrow = Escrow("e1", "buyer", "seller", "arbiter", 100000)
escrow.fund("buyer")
escrow.release("buyer", amount_minor=25000)
```

CLI flags: `--amount MINOR` and `--json` (demo lifecycle: fund → deliver → dispute → split).

## License

Apache-2.0. See [LICENSE](LICENSE).
