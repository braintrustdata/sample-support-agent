import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage
from pydantic import ValidationError

from support_agent.fixtures import POLICIES
from support_agent.agent import Agent
from support_agent.tools import SupportStore


def text_response(text):
    message = ResponseOutputMessage(
        id="msg_test", type="message", role="assistant", status="completed",
        content=[{"type": "output_text", "text": text, "annotations": []}],
    )
    return SimpleNamespace(status="completed", output=[message], output_text=text)


class SupportTests(unittest.TestCase):
    def test_refunds_are_isolated_and_cannot_repeat(self):
        store = SupportStore()
        self.assertEqual(store.issue_refund("ORD-1001", "Wrong size")["amount_cents"], 8900)
        self.assertEqual(store.issue_refund("ORD-1001", "Again")["status"], "already_refunded")
        self.assertFalse(SupportStore().lookup_order("ORD-1001")["refunded"])

    def test_unknown_order_does_not_create_refund_or_ticket(self):
        store = SupportStore()
        self.assertEqual(store.issue_refund("ORD-9999", "Return")["status"], "not_found")
        self.assertEqual(store.escalate_ticket("ORD-9999", "Help")["status"], "not_found")
        self.assertEqual(store.tickets, [])

    def test_reference_date_is_stable_at_return_boundary(self):
        store = SupportStore()
        self.assertEqual(store.lookup_order("ORD-1005")["days_since_delivery"], 30)
        self.assertEqual(store.lookup_order("ORD-1006")["days_since_delivery"], 31)

    def test_refund_decisions_follow_the_selected_policy(self):
        current_policy = next(p for p in POLICIES if p["policy_id"] == "refunds-2026")
        with patch("support_agent.tools.select_policy", return_value=current_policy):
            store = SupportStore()
            self.assertEqual(store.issue_refund("ORD-1005", "Return")["status"], "refunded")
            late = store.issue_refund("ORD-1006", "Return")
            self.assertEqual(late["status"], "ineligible")
            self.assertEqual(late["reason"], "outside_refund_window")
            self.assertFalse(store.lookup_order("ORD-1006")["refunded"])
            for order_id in ("ORD-1003", "ORD-1004"):
                self.assertEqual(store.issue_refund(order_id, "Return")["reason"], "excluded_category")

    def test_policy_search_exposes_sources_and_dates(self):
        result = SupportStore().search_policy("refunds")
        self.assertIn(result["selected_policy"], result["documents"])
        self.assertEqual({doc["policy_id"] for doc in result["documents"]}, {"refunds-2025", "refunds-2026"})
        self.assertTrue(all("effective_from" in doc and "effective_until" in doc for doc in result["documents"]))
        self.assertEqual(result["reference_date"], "2026-04-15")

    def test_denials_preserve_order_state(self):
        store = SupportStore()
        for order_id in ("ORD-1003", "ORD-1004", "ORD-1013", "ORD-1015"):
            self.assertEqual(store.issue_refund(order_id, "Return")["status"], "ineligible")
            self.assertFalse(store.lookup_order(order_id)["refunded"])

    def test_invalid_tool_arguments_fail(self):
        with self.assertRaises(ValidationError):
            SupportStore().execute("issue_refund", '{"order_id":"ORD-1001","reason":"Return","amount":1}')
        with self.assertRaises(ValueError):
            SupportStore().execute("unknown", "{}")

    def test_tool_result_and_history_reach_model(self):
        call = ResponseFunctionToolCall(
            type="function_call", name="lookup_order", arguments='{"order_id":"ORD-1001"}',
            call_id="call_test", id="fc_test",
        )
        client = Mock()
        client.responses.create.side_effect = [
            SimpleNamespace(status="completed", output=[call], output_text=""),
            text_response("Your backpack cost $89."),
            text_response("It arrived on April 5."),
        ]
        agent = Agent(client=client)
        first = agent.chat_turn("Check my order ORD-1001.")
        second = agent.chat_turn("When did it arrive?")
        self.assertEqual(first["actions"][0]["output"]["amount_cents"], 8900)
        self.assertEqual(first["session_id"], second["session_id"])
        self.assertTrue(any(item.get("call_id") == "call_test" and item["type"] == "function_call_output" for item in second["input"]["history"]))
        self.assertEqual(first["input"]["history"], [])
        self.assertEqual(client.responses.create.call_count, 3)

    def test_api_failure_propagates_and_prevents_partial_retry(self):
        client = Mock()
        client.responses.create.side_effect = ConnectionError("Provider unavailable")
        agent = Agent(client=client)
        with self.assertRaisesRegex(ConnectionError, "Provider unavailable"):
            agent.chat_turn("Hello")
        with self.assertRaisesRegex(RuntimeError, "Start a new Agent"):
            agent.chat_turn("Retry")

    def test_tool_loop_is_bounded(self):
        client = Mock()
        call = ResponseFunctionToolCall(type="function_call", name="search_policy", arguments='{"topic":"refunds"}', call_id="call_test")
        client.responses.create.return_value = SimpleNamespace(status="completed", output=[call], output_text="")
        agent = Agent(client=client)
        with self.assertRaisesRegex(RuntimeError, "exceeded 12"):
            agent.chat_turn("Help")
        self.assertEqual(client.responses.create.call_count, 12)


if __name__ == "__main__":
    unittest.main()
