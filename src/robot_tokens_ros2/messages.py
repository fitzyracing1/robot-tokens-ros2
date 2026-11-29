"""Plain message and service types used by the ROS 2 adapter.

These are ordinary dataclasses so tests and planners can run without rclpy or
.message generation. A real ROS 2 workspace can wrap the same fields in
generated interfaces later.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from robot_tokens.amount import AmountLike


@dataclass(frozen=True)
class TokenBalance:
    name: str
    balance: str
    spent: str
    remaining_budget: str
    cap: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "balance": self.balance,
            "spent": self.spent,
            "remaining_budget": self.remaining_budget,
            "cap": self.cap,
        }


@dataclass(frozen=True)
class PriceRequest:
    good: str
    quantity: AmountLike = 1


@dataclass(frozen=True)
class PriceResponse:
    good: str
    quantity: str
    unit: str
    unit_price: str
    total: str
    affordable: bool
    error: str = ""

    def to_dict(self) -> dict:
        return {
            "good": self.good,
            "quantity": self.quantity,
            "unit": self.unit,
            "unit_price": self.unit_price,
            "total": self.total,
            "affordable": self.affordable,
            "error": self.error,
        }


@dataclass(frozen=True)
class SpendRequest:
    good: str
    quantity: AmountLike = 1
    reason: str = ""


@dataclass(frozen=True)
class SpendResponse:
    ok: bool
    good: str
    quantity: str
    cost: str
    balance: str
    remaining_budget: str
    error: str = ""
    code: str = ""

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "good": self.good,
            "quantity": self.quantity,
            "cost": self.cost,
            "balance": self.balance,
            "remaining_budget": self.remaining_budget,
            "error": self.error,
            "code": self.code,
        }

