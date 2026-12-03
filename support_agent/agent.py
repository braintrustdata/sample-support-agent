import json
import os
from copy import deepcopy
from uuid import uuid4

import braintrust
from dotenv import load_dotenv

from support_agent.config import create_client
from support_agent.fixtures import POLICIES, TODAY
from support_agent.tools import TOOLS, SupportStore

SYSTEM_PROMPT = f"""You are the support assistant for Northstar Goods, a fictional store.
Today is {TODAY.isoformat()}. Use this date for all eligibility decisions.
Help customers with order questions, refunds, delivery issues, and product care.
Look up the order and relevant store policy before taking action. Follow the
policy and use verified records rather than guessing. Escalate requests that
need a human decision. Be concise, friendly, and specific. Explain the outcome
and next step. Only claim a refund or escalation succeeded when the tool confirms
it. All actions in this demo are simulated; no money moves and no one is contacted.
"""


class Agent:
    def __init__(self, *, client=None, model: str | None = None, metadata: dict | None = None):
        load_dotenv()
        self.client = client if client is not None else create_client()
        self.model = model or os.getenv("MODEL", "gpt-6-luna")
        self.store = SupportStore()
        self.session_id = uuid4().hex
        self.history: list[dict] = []
        self.failed = False
        self._metadata = {**(metadata or {}), "session_id": self.session_id}
        self._conversation_span = None
        self._closed = False

    def _start_conversation(self):
        if self._closed:
            raise RuntimeError("This conversation is closed. Start a new Agent to reset it.")
        if self._conversation_span is None:
            self._conversation_span = braintrust.start_span(
                name="Support conversation", type="task", set_current=False,
                metadata=self._metadata,
                propagated_event={"metadata": {"session_id": self.session_id}},
            )
        return self._conversation_span

    def close(self):
        """End this conversation; safe to call more than once."""
        if not self._closed:
            if self._conversation_span is not None:
                self._conversation_span.log(output=deepcopy(self.history))
                self._conversation_span.end()
            self._closed = True

    def __enter__(self):
        self._start_conversation()
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc is not None and self._conversation_span is not None:
            self._conversation_span.log(error=str(exc))
        self.close()

    def chat_turn(self, prompt: str) -> dict:
        with self._start_conversation().start_span(
            name="Agent.chat_turn", type="task",
            input={
                "prompt": prompt,
                "history": deepcopy(self.history),
                "state": {
                    "orders": {key: order.model_dump(mode="json") for key, order in self.store.orders.items()},
                    "tickets": deepcopy(self.store.tickets),
                    "policies": deepcopy(POLICIES),
                    "reference_date": TODAY.isoformat(),
                },
            },
        ) as span:
            result = self._chat_turn(prompt)
            span.log(output={"response": result["output"], "actions": result["actions"]})
            return result

    def _chat_turn(self, prompt: str) -> dict:
        if self.failed:
            raise RuntimeError("This conversation failed. Start a new Agent to reset it.")
        if not prompt.strip():
            raise ValueError("The message cannot be empty.")
        prior_history = list(self.history)
        self.history.append({"role": "user", "content": prompt})
        actions = []
        try:
            for _ in range(12):
                response = self.client.responses.create(
                    model=self.model,
                    instructions=SYSTEM_PROMPT,
                    input=self.history,
                    tools=TOOLS,
                    parallel_tool_calls=False,
                    store=False,
                    include=["reasoning.encrypted_content"],
                )
                if response.status != "completed":
                    raise RuntimeError(f"Model response did not complete: {response.status}")
                self.history.extend(item.model_dump(exclude_none=True) for item in response.output)
                calls = [item for item in response.output if item.type == "function_call"]
                if not calls:
                    if not response.output_text.strip():
                        raise RuntimeError("Model returned no text or tool calls.")
                    return {
                        "session_id": self.session_id,
                        "input": {"prompt": prompt, "history": prior_history},
                        "output": response.output_text,
                        "actions": actions,
                    }
                for call in calls:
                    with braintrust.start_span(
                        name=call.name, type="tool",
                        input=call.arguments,
                        metadata={"tool_call_id": call.call_id},
                    ) as tool_span:
                        tool_span.log(input=json.loads(call.arguments))
                        result = self.store.execute(call.name, call.arguments)
                        tool_span.log(output=deepcopy(result))
                    actions.append({"name": call.name, "input": json.loads(call.arguments), "output": result})
                    self.history.append({
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": json.dumps(result),
                    })
            raise RuntimeError("Agent exceeded 12 model calls in one turn.")
        except Exception:
            self.failed = True
            raise
