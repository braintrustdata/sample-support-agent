from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from support_agent.fixtures import ORDERS, POLICIES, TODAY


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LookupOrder(ToolInput):
    order_id: str = Field(description="The customer's order ID, for example ORD-1001.")


class SearchPolicy(ToolInput):
    topic: Literal["refunds", "shipping", "products"]


class IssueRefund(ToolInput):
    order_id: str
    reason: str = Field(min_length=1, description="Why the customer requested the refund.")


class EscalateTicket(ToolInput):
    order_id: str
    reason: str = Field(min_length=1, description="The issue a human needs to investigate.")


TOOL_INPUTS = {
    "lookup_order": (LookupOrder, "Look up a fictional order, its delivery date, category, and refund status."),
    "search_policy": (SearchPolicy, "Retrieve the store's policy for refunds, shipping, or product care."),
    "issue_refund": (IssueRefund, "Issue a simulated full refund for an order. Check eligibility before using this tool."),
    "escalate_ticket": (EscalateTicket, "Create a simulated human-support ticket. This does not approve an exception."),
}

TOOLS = [
    {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": schema.model_json_schema(),
        "strict": True,
    }
    for name, (schema, description) in TOOL_INPUTS.items()
]


def select_policy(topic: str) -> dict:
    candidates = [policy for policy in POLICIES if policy["topic"] == topic]
    if not candidates:
        raise ValueError(f"No policy found for topic: {topic}")
    return max(candidates, key=lambda policy: policy["updated_on"])


class SupportStore:
    def __init__(self):
        self.orders = {order.order_id: order.model_copy() for order in ORDERS}
        self.tickets: list[dict[str, str]] = []

    def lookup_order(self, order_id: str) -> dict:
        order = self.orders.get(order_id.strip().upper())
        if order is None:
            return {"status": "not_found", "order_id": order_id}
        return {
            "status": "found",
            "reference_date": TODAY.isoformat(),
            "days_since_delivery": (TODAY - order.delivered_on).days,
            **order.model_dump(mode="json"),
        }

    def search_policy(self, topic: str) -> dict:
        return {
            "reference_date": TODAY.isoformat(),
            "selected_policy": select_policy(topic),
            "documents": [policy for policy in POLICIES if policy["topic"] == topic],
        }

    def issue_refund(self, order_id: str, reason: str) -> dict:
        order = self.orders.get(order_id.strip().upper())
        if order is None:
            return {"status": "not_found", "order_id": order_id}
        if order.refunded:
            return {"status": "already_refunded", "order_id": order.order_id}
        policy = select_policy("refunds")
        days_since_delivery = (TODAY - order.delivered_on).days
        decision = {
            "policy": policy,
            "reference_date": TODAY.isoformat(),
            "days_since_delivery": days_since_delivery,
            "category": order.category,
        }
        if order.category in policy["excluded_categories"]:
            return {"status": "ineligible", "order_id": order.order_id, "reason": "excluded_category", **decision}
        if not 0 <= days_since_delivery <= policy["refund_window_days"]:
            return {"status": "ineligible", "order_id": order.order_id, "reason": "outside_refund_window", **decision}
        order.refunded = True
        return {
            **decision,
            "status": "refunded",
            "simulated": True,
            "order_id": order.order_id,
            "amount_cents": order.amount_cents,
            "reason": reason,
        }

    def escalate_ticket(self, order_id: str, reason: str) -> dict:
        order_id = order_id.strip().upper()
        if order_id not in self.orders:
            return {"status": "not_found", "order_id": order_id}
        ticket = {"ticket_id": f"TICKET-{len(self.tickets) + 1:04d}", "order_id": order_id, "reason": reason}
        self.tickets.append(ticket)
        return {"status": "escalated", "simulated": True, **ticket}

    def execute(self, name: str, arguments: str) -> dict:
        if name not in TOOL_INPUTS:
            raise ValueError(f"Unknown tool: {name}")
        schema, _ = TOOL_INPUTS[name]
        values = schema.model_validate_json(arguments)
        handlers = {
            "lookup_order": self.lookup_order,
            "search_policy": self.search_policy,
            "issue_refund": self.issue_refund,
            "escalate_ticket": self.escalate_ticket,
        }
        return handlers[name](**values.model_dump())
