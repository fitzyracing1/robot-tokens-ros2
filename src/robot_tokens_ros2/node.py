"""A wallet node that can attach to rclpy, or run headless in tests."""

from __future__ import annotations

from typing import Any, Callable, Optional

from robot_tokens import SpendDenied, UnknownGood, Wallet, format_amount
from robot_tokens.amount import to_non_negative
from robot_tokens.errors import InvalidAmount

from .messages import (
    PriceRequest,
    PriceResponse,
    SpendRequest,
    SpendResponse,
    TokenBalance,
)

DEFAULT_BALANCE_TOPIC = "robot_tokens/balance"
DEFAULT_PRICE_SERVICE = "robot_tokens/price"
DEFAULT_SPEND_SERVICE = "robot_tokens/spend"


class TokenWalletNode:
    """Publish wallet balance and serve price / spend requests.

    ``attach(rclpy_node, create_publisher, ...)`` is optional. The request
    handlers and ``balance_message`` work without any ROS 2 runtime, which is
    how this package is tested in CI.
    """

    def __init__(
        self,
        wallet: Wallet,
        *,
        balance_topic: str = DEFAULT_BALANCE_TOPIC,
        price_service: str = DEFAULT_PRICE_SERVICE,
        spend_service: str = DEFAULT_SPEND_SERVICE,
    ) -> None:
        self.wallet = wallet
        self.balance_topic = balance_topic
        self.price_service = price_service
        self.spend_service = spend_service
        self.published: list[TokenBalance] = []
        self._publisher: Optional[Any] = None

    def balance_message(self) -> TokenBalance:
        cap = self.wallet.cap
        return TokenBalance(
            name=self.wallet.name,
            balance=format_amount(self.wallet.balance),
            spent=format_amount(self.wallet.spent),
            remaining_budget=format_amount(self.wallet.remaining_budget()),
            cap=None if cap is None else format_amount(cap),
        )

    def publish_balance(self) -> TokenBalance:
        message = self.balance_message()
        self.published.append(message)
        if self._publisher is not None:
            self._publisher.publish(message)
        return message

    def handle_price(self, request: PriceRequest) -> PriceResponse:
        try:
            quantity = to_non_negative(request.quantity, what="quantity")
            item = self.wallet.prices.get(request.good)
            total = item.quote(quantity)
        except (UnknownGood, InvalidAmount) as exc:
            return PriceResponse(
                good=request.good,
                quantity=str(request.quantity),
                unit="",
                unit_price="",
                total="0",
                affordable=False,
                error=str(exc),
            )
        return PriceResponse(
            good=request.good,
            quantity=format_amount(quantity),
            unit=item.unit,
            unit_price=format_amount(item.tokens_per_unit),
            total=format_amount(total),
            affordable=self.wallet.can_afford(request.good, quantity),
        )

    def handle_spend(self, request: SpendRequest) -> SpendResponse:
        try:
            cost = self.wallet.spend(request.good, request.quantity, reason=request.reason)
        except (UnknownGood, InvalidAmount, SpendDenied) as exc:
            code = getattr(exc, "code", exc.__class__.__name__)
            return SpendResponse(
                ok=False,
                good=request.good,
                quantity=str(request.quantity),
                cost="0",
                balance=format_amount(self.wallet.balance),
                remaining_budget=format_amount(self.wallet.remaining_budget()),
                error=str(exc),
                code=str(code),
            )
        self.publish_balance()
        return SpendResponse(
            ok=True,
            good=request.good,
            quantity=str(request.quantity),
            cost=format_amount(cost),
            balance=format_amount(self.wallet.balance),
            remaining_budget=format_amount(self.wallet.remaining_budget()),
        )

    def attach_publisher(self, publisher: Any) -> None:
        """Attach any object with ``publish(message)``, including an rclpy publisher."""
        self._publisher = publisher

    def attach_timer(
        self,
        create_timer: Callable[[float, Callable[[], None]], Any],
        period_s: float = 1.0,
    ) -> Any:
        return create_timer(period_s, self.publish_balance)
