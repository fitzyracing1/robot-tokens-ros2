# robot-tokens-ros2

A [robot-tokens](https://github.com/fitzyracing1/robot-tokens) adapter for ROS 2
(rclpy). It publishes a wallet **balance topic** and serves a **pricing**
(and optional spend) **service**.

This is an unofficial adapter. It is not part of ROS 2, and nothing here is
submitted to the ROS 2 project.

Tests and the message types run with ordinary Python dataclasses and do not
need a ROS 2 desktop install. The node can optionally attach to an rclpy
publisher and timer.

## Install

```bash
pip install git+https://github.com/fitzyracing1/robot-tokens-ros2.git@feat/initial
```

Until the implementation PR is merged, install from the `feat/initial` branch
as shown. The package depends on
[robot-tokens](https://github.com/fitzyracing1/robot-tokens) (also from
`feat/initial` until that PR is merged).

## Usage

```python
from robot_tokens import Wallet
from robot_tokens_ros2 import PriceRequest, TokenWalletNode

node = TokenWalletNode(Wallet(balance=100, cap=60, name="rover"))
print(node.balance_message())
print(node.handle_price(PriceRequest(good="motion", quantity=3)))

# In a real rclpy node:
# node.attach_publisher(ros_node.create_publisher(...))
# node.attach_timer(ros_node.create_timer, period_s=1.0)
```

Default names: topic `robot_tokens/balance`, services `robot_tokens/price`
and `robot_tokens/spend`. A `package.xml` is included for an ament_python
workspace; CI does not run a full ROS build.

## License

MIT. Copyright (c) 2026 Joshua Almeida
