from robot_tokens import Wallet

from robot_tokens_ros2 import (
    PriceRequest,
    SpendRequest,
    TokenWalletNode,
)


class FakePublisher:
    def __init__(self) -> None:
        self.messages = []

    def publish(self, message) -> None:
        self.messages.append(message)


def test_price_and_balance_without_rclpy():
    node = TokenWalletNode(Wallet(balance=100, cap=40, name="rover"))
    price = node.handle_price(PriceRequest(good="motion", quantity=3))
    assert price.affordable is True
    assert price.total == "6"
    assert price.unit == "m"
    message = node.publish_balance()
    assert message.name == "rover"
    assert message.balance == "100"
    assert message.cap == "40"
    assert message.remaining_budget == "40"


def test_spend_publishes_updated_balance():
    publisher = FakePublisher()
    node = TokenWalletNode(Wallet(balance=100, name="rover"))
    node.attach_publisher(publisher)
    result = node.handle_spend(SpendRequest(good="compute", quantity=1, reason="plan"))
    assert result.ok is True
    assert result.cost == "10"
    assert result.balance == "90"
    assert publisher.messages[-1].balance == "90"
    assert node.published[-1].balance == "90"


def test_unknown_good_and_denied_spend():
    node = TokenWalletNode(Wallet(balance=5, cap=100, name="rover"))
    price = node.handle_price(PriceRequest(good="warp", quantity=1))
    assert price.affordable is False
    assert "unknown good" in price.error
    denied = node.handle_spend(SpendRequest(good="delivery", quantity=1))
    assert denied.ok is False
    assert denied.code == "insufficient_balance"
    assert denied.balance == "5"


def test_timer_attachment_uses_publish_callback():
    node = TokenWalletNode(Wallet(balance=1, name="rover"))
    created = {}

    def create_timer(period, cb):
        created["period"] = period
        created["cb"] = cb
        return "timer"

    handle = node.attach_timer(create_timer, period_s=2.5)
    assert handle == "timer"
    assert created["period"] == 2.5
    created["cb"]()
    assert node.published[-1].balance == "1"
