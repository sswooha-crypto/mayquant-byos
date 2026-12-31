"""Exchange order filter normalizer using Decimal + ROUND_DOWN.

Prevents LOT_SIZE (-1013), PRICE_FILTER, MIN_NOTIONAL, and scientific notation
("1E-5") rejections on spot/futures REST APIs. Stdlib only.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN


class OrderFilterError(ValueError):
    """Raised when an order fails local pre-flight exchange filters."""


@dataclass(frozen=True)
class ExchangeFilterSpec:
    tick_size: str
    step_size: str
    min_qty: str
    min_notional: str


def floor_to_step(value: str | Decimal, step: str | Decimal) -> Decimal:
    """Floor value down to an exact multiple of step (supports non-powers of 10)."""
    v = value if isinstance(value, Decimal) else Decimal(str(value))
    s = step if isinstance(step, Decimal) else Decimal(str(step))
    if s <= 0:
        raise OrderFilterError(f"step must be positive: {s}")
    return (v // s) * s


def format_fixed(value: Decimal) -> str:
    """Format Decimal as fixed-point string without scientific notation."""
    return format(value, "f")


def normalize_limit_order(
    raw_price: str | Decimal,
    raw_qty: str | Decimal,
    spec: ExchangeFilterSpec,
) -> tuple[str, str]:
    """Normalize (price, qty) strings and validate min_qty and min_notional."""
    tick = Decimal(spec.tick_size)
    step = Decimal(spec.step_size)

    price = floor_to_step(raw_price, tick).quantize(tick, rounding=ROUND_DOWN)
    qty = floor_to_step(raw_qty, step).quantize(step, rounding=ROUND_DOWN)

    if price <= 0:
        raise OrderFilterError(f"price must be > 0 after tick rounding: {format_fixed(price)}")
    if qty < Decimal(spec.min_qty):
        raise OrderFilterError(f"qty below min_qty: {format_fixed(qty)} < {spec.min_qty}")
    notional = price * qty
    if notional < Decimal(spec.min_notional):
        raise OrderFilterError(
            f"notional below min_notional (dust): {format_fixed(notional)} < {spec.min_notional}"
        )
    return format_fixed(price), format_fixed(qty)
