"""Multi-party escrow state machine with milestones and disputes."""

from __future__ import annotations


class EscrowError(ValueError):
    pass


class Escrow:
    def __init__(self, escrow_id, buyer, seller, arbiter, amount_minor):
        if int(amount_minor) <= 0:
            raise ValueError("amount must be positive")
        self.id = str(escrow_id)
        self.buyer = str(buyer)
        self.seller = str(seller)
        self.arbiter = str(arbiter)
        self.amount = int(amount_minor)
        self.state = "created"
        self.held = 0
        self.released = 0
        self.refunded = 0
        self.history = [{"event": "created", "state": "created"}]

    def _require(self, actor, allowed, action):
        if str(actor) not in allowed:
            raise EscrowError(f"{action} not permitted for {actor} in state {self.state}")

    def fund(self, actor, amount_minor=None):
        self._require(actor, {self.buyer}, "fund")
        if self.state != "created":
            raise EscrowError(f"cannot fund from state {self.state}")
        amount = self.amount if amount_minor is None else int(amount_minor)
        if amount <= 0 or amount > self.amount:
            raise EscrowError("funding amount out of range")
        self.held = amount
        self.state = "funded"
        self.history.append(
            {"event": "funded", "actor": str(actor), "amount": amount, "state": self.state}
        )
        return self.state

    def mark_delivered(self, actor):
        self._require(actor, {self.buyer, self.seller}, "mark_delivered")
        if self.state != "funded":
            raise EscrowError(f"cannot deliver from state {self.state}")
        self.state = "delivered"
        self.history.append({"event": "delivered", "actor": str(actor), "state": self.state})
        return self.state

    def release(self, actor, amount_minor=None):
        self._require(actor, {self.buyer, self.arbiter}, "release")
        if self.state not in {"funded", "delivered"}:
            raise EscrowError(f"cannot release from state {self.state}")
        amount = self.held if amount_minor is None else int(amount_minor)
        if amount <= 0 or amount > self.held:
            raise EscrowError("release amount out of range")
        self.held -= amount
        self.released += amount
        self.state = "released" if self.held == 0 else "partially_released"
        self.history.append(
            {"event": "released", "actor": str(actor), "amount": amount, "state": self.state}
        )
        return self.state

    def dispute(self, actor):
        self._require(actor, {self.buyer, self.seller}, "dispute")
        if self.state not in {"funded", "delivered", "partially_released"}:
            raise EscrowError(f"cannot dispute from state {self.state}")
        self.state = "disputed"
        self.history.append({"event": "disputed", "actor": str(actor), "state": self.state})
        return self.state

    def resolve(self, actor, outcome):
        self._require(actor, {self.arbiter}, "resolve")
        if self.state != "disputed":
            raise EscrowError(f"cannot resolve from state {self.state}")
        if outcome not in {"release", "refund", "split"}:
            raise ValueError(f"unknown resolution: {outcome}")
        if outcome == "release":
            self.released += self.held
            self.held = 0
            self.state = "released"
        elif outcome == "refund":
            self.refunded += self.held
            self.held = 0
            self.state = "refunded"
        else:
            half = self.held // 2
            self.released += half
            self.refunded += self.held - half
            self.held = 0
            self.state = "split"
        self.history.append(
            {"event": "resolved", "actor": str(actor), "outcome": outcome, "state": self.state}
        )
        return self.state

    def snapshot(self):
        return {
            "id": self.id,
            "buyer": self.buyer,
            "seller": self.seller,
            "arbiter": self.arbiter,
            "amount": self.amount,
            "state": self.state,
            "held": self.held,
            "released": self.released,
            "refunded": self.refunded,
            "history": list(self.history),
        }
