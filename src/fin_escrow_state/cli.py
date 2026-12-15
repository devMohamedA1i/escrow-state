"""CLI for fin-escrow-state."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import Escrow


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-escrow-state", description="Demo an escrow lifecycle (dispute + arbiter split)."
    )
    p.add_argument("--amount", type=int, default=100000)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    escrow = Escrow(
        "esc-1", buyer="buyer", seller="seller", arbiter="arbiter", amount_minor=args.amount
    )
    escrow.fund("buyer")
    escrow.mark_delivered("seller")
    escrow.dispute("buyer")
    escrow.resolve("arbiter", "split")
    result = escrow.snapshot()
    print(
        json.dumps(result, indent=2)
        if args.json
        else f"state={result['state']} released={result['released']} refunded={result['refunded']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
