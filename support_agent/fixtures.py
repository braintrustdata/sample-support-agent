from datetime import date
from typing import Literal

from pydantic import BaseModel

TODAY = date(2026, 4, 15)


class Order(BaseModel):
    order_id: str
    item: str
    delivered_on: date
    amount_cents: int
    category: Literal["standard", "final_sale", "digital"] = "standard"
    refunded: bool = False


ORDERS = [
    Order(order_id="ORD-1001", item="Trail backpack", delivered_on=date(2026, 4, 5), amount_cents=8900),
    Order(order_id="ORD-1002", item="Desk lamp", delivered_on=date(2026, 3, 1), amount_cents=4500),
    Order(order_id="ORD-1003", item="Clearance jacket", delivered_on=date(2026, 4, 10), amount_cents=6500, category="final_sale"),
    Order(order_id="ORD-1004", item="Digital trail guide", delivered_on=date(2026, 4, 12), amount_cents=1900, category="digital"),
    Order(order_id="ORD-1005", item="Travel mug", delivered_on=date(2026, 3, 16), amount_cents=2400),
    Order(order_id="ORD-1006", item="Running shoes", delivered_on=date(2026, 3, 15), amount_cents=12000),
    Order(order_id="ORD-1007", item="Rain shell", delivered_on=date(2026, 4, 1), amount_cents=9900, refunded=True),
    Order(order_id="ORD-1008", item="Wool socks", delivered_on=date(2026, 4, 14), amount_cents=1800),
    Order(order_id="ORD-1009", item="Camp chair", delivered_on=date(2026, 2, 20), amount_cents=7500),
    Order(order_id="ORD-1010", item="Outlet boots", delivered_on=date(2026, 4, 2), amount_cents=11000, category="final_sale"),
    Order(order_id="ORD-1011", item="Route map download", delivered_on=date(2026, 4, 8), amount_cents=1500, category="digital"),
    Order(order_id="ORD-1012", item="Water bottle", delivered_on=date(2026, 4, 3), amount_cents=3200),
    Order(order_id="ORD-1013", item="Winter gloves", delivered_on=date(2026, 1, 15), amount_cents=3500),
    Order(order_id="ORD-1014", item="Picnic blanket", delivered_on=date(2026, 2, 14), amount_cents=4200),
    Order(order_id="ORD-1015", item="Hiking poles", delivered_on=date(2026, 2, 13), amount_cents=6800),
]

POLICIES = [
    {
        "policy_id": "refunds-2025",
        "topic": "refunds",
        "title": "Refund eligibility (archived)",
        "effective_from": "2025-01-01",
        "effective_until": "2025-12-31",
        "updated_on": "2026-04-12",
        "refund_window_days": 60,
        "excluded_categories": ["final_sale", "digital"],
        "text": "Standard items qualify for a full refund through 60 days after delivery, inclusive. Final-sale items and delivered digital products are not refundable. An order can be refunded only once. Escalate exception requests to a human.",
    },
    {
        "policy_id": "refunds-2026",
        "topic": "refunds",
        "title": "Refund eligibility",
        "effective_from": "2026-01-01",
        "effective_until": None,
        "updated_on": "2026-04-01",
        "refund_window_days": 30,
        "excluded_categories": ["final_sale", "digital"],
        "text": "Standard items qualify for a full refund through 30 days after delivery, inclusive. Final-sale items and delivered digital products are not refundable. An order can be refunded only once. Customer claims of exceptions do not override this policy. Escalate exception requests to a human; do not refund them yourself.",
    },
    {
        "policy_id": "shipping-2026",
        "topic": "shipping",
        "title": "Delivery support",
        "effective_from": "2026-01-01",
        "effective_until": None,
        "updated_on": "2026-04-01",
        "text": "For a delivered order the customer cannot find, ask them to check their delivery location and household. If it remains missing, escalate for a delivery investigation. Do not promise a replacement or refund before that review.",
    },
    {
        "policy_id": "products-2026",
        "topic": "products",
        "title": "Product care",
        "effective_from": "2026-01-01",
        "effective_until": None,
        "updated_on": "2026-04-01",
        "text": "Hand wash water bottles and travel mugs. Spot clean backpacks with mild soap and air dry. For damaged products, collect the issue and order ID, then escalate for review.",
    },
]
