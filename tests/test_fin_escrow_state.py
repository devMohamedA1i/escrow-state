import json

import pytest

from fin_escrow_state import Escrow, EscrowError
from fin_escrow_state.cli import main


def test_happy_path_release():
    escrow = Escrow("e1", "buyer", "seller", "arbiter", 100000)
    escrow.fund("buyer")
    escrow.mark_delivered("seller")
    escrow.release("buyer")
    snap = escrow.snapshot()
    assert snap["state"] == "released"
    assert snap["released"] == 100000 and snap["held"] == 0


def test_partial_and_dispute_resolution():
    escrow = Escrow("e2", "buyer", "seller", "arbiter", 900)
    escrow.fund("buyer")
    escrow.release("buyer", amount_minor=300)
    assert escrow.state == "partially_released"
    escrow.dispute("seller")
    with pytest.raises(EscrowError):
        escrow.resolve("buyer", "refund")
    escrow.resolve("arbiter", "split")
    snap = escrow.snapshot()
    assert snap["released"] == 600 and snap["refunded"] == 300
    assert snap["state"] == "split"


def test_illegal_transitions():
    escrow = Escrow("e3", "buyer", "seller", "arbiter", 100)
    with pytest.raises(EscrowError):
        escrow.release("buyer")
    with pytest.raises(EscrowError):
        escrow.fund("seller")
    escrow.fund("buyer")
    escrow.release("arbiter")
    assert escrow.state == "released"


def test_cli(capsys):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["state"] == "split"
    assert payload["released"] + payload["refunded"] == 100000
