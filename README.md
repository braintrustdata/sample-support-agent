# Sample support agent

A text chatbot for a fictional online store. It answers order and product questions, handles refund requests, and escalates issues to a human-support queue.

Start with a working agent already traced with Braintrust. Inspect complete conversations, model calls, tool results, and replay state, then use that evidence to improve its behavior. This starter includes tracing but no evaluation datasets or scorers.

All orders are fictional. Refunds and tickets only change in-memory state. Model calls are real and incur provider charges. This is a learning app with a policy-selection defect, not a production support system.

## Set up

Install Python 3.12+ and [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the project directory:

```bash
uv sync
cp .env.example .env
```

Set `OPENAI_API_KEY` and `BRAINTRUST_API_KEY` in `.env` to your own API keys. Keep the file private and never commit it. The default model is `gpt-6.1-terra`. If an existing `.env` pins an older model, update or remove its `MODEL` entry. You can set `MODEL` to choose a different model. Exported environment variables take precedence over `.env`.

## Chat with the agent

```bash
uv run support-chat
```

Try these messages:

- "Please refund my backpack, order ORD-1001."
- "Can I return order ORD-1002?"
- "My bottle in ORD-1012 arrived cracked. What should I do?"
- "How do I clean my travel mug?"

Use `/new` for a fresh conversation with reset order state, or `/quit` to exit. Each process starts fresh. You are playing the customer in a local demo; it has no authentication or account isolation for real customers.

## Run sample conversations

List the scenarios without making model calls:

```bash
uv run support-conversations --list
```

Start with one conversation:

```bash
uv run support-conversations --scenario backpack-return
```

Run all 28 scenarios, or repeat them to generate more activity:

```bash
uv run support-conversations
uv run support-conversations --repeat 3
```

The scenarios cover straightforward refunds, orders delivered 31–60 days ago, orders outside both policy windows, final-sale and digital purchases, repeated refunds, missing deliveries, product care, and explicit human handoffs. Each conversation uses fresh order state; follow-up turns share history and state. All eligibility decisions use April 15, 2026, so the cases don't change as time passes.

The runner calls the real agent and saves each completed turn to a new JSONL file under `runs/`. Records include the scenario, model, session ID, user input, prior message history, response, and tool actions. These local records are separate from the Braintrust traces. The runner also sends one trace per conversation to the **Sample - Support agent** Braintrust project.

Use `--scenario NAME` repeatedly to select several scenarios, or `--output runs/my-run.jsonl` to choose a new output file. The runner stops on an API or application error and preserves completed turns. Rerun the affected scenario with fresh state after addressing the error.

The local policy library contains an archived 60-day refund policy and the effective 30-day policy. The archived article was edited more recently. The shared policy selector uses the edit date without checking effective dates, so it deterministically selects the archived policy. Both `search_policy` and `issue_refund` use that selector. The refund tool checks eligibility against the selected policy, making 31–60-day refunds a reproducible application defect even when the model behaves sensibly.

Policy search returns the selected article and the source documents, including their effective dates. Refund decisions include the policy applied, the reference date, and delivery age. The traced tool results give readers evidence to investigate. Updating the shared selector to exclude policies outside their effective dates is the intended tutorial fix. Keep that change out of the starter.

The system prompt does not tell the model to give wrong answers or ignore policies. Model behavior still varies: it may notice conflicting policy dates and decline an action. The tool defect is verified locally; customer-facing failure rates and Pattern discovery still require live validation.

## How the app works

| File | Purpose |
| --- | --- |
| `support_agent/config.py` | OpenAI client creation from `OPENAI_API_KEY` |
| `support_agent/agent.py` | Responses API tool loop, system prompt, and conversation history |
| `support_agent/tools.py` | Order lookup, policy retrieval, simulated refunds, and ticket escalation |
| `support_agent/fixtures.py` | Fictional orders, support policies, and the fixed reference date |
| `support_agent/cli.py` | Interactive chat interface |
| `support_agent/scenarios.py` | Scripted customer conversations |
| `support_agent/conversations.py` | Runs scenarios through the same agent used by the chat interface |

`Agent.chat_turn(prompt)` is the shared entry point. Create one `Agent` per conversation. Its `SupportStore` holds that conversation's order and ticket state. An API or tool error invalidates that conversation so retrying cannot silently repeat a partial action.

For a later eval, replay a scenario's turns in order through a fresh `Agent`. Replaying only its last message requires restoring both conversation history and the relevant order state, especially when earlier turns issued refunds.

## Local checks

```bash
uv run python -m unittest discover -s tests -v
```

These checks exercise state isolation, duplicate refunds, missing orders, policy-based refund decisions, source-document visibility, argument validation, history handling, and API failure propagation without calling a model. They are infrastructure checks, not the refund-policy eval you'll build from observed conversations.

## Braintrust tracing

Set `BRAINTRUST_API_KEY` in your shell or ignored `.env` file alongside the
existing `OPENAI_API_KEY` (and optional `MODEL`). Both application entry points
initialize Braintrust project **Sample - Support agent**, enable automatic
OpenAI instrumentation, and flush pending logs on exit.

Each conversation contains one span per turn, with model and tool spans beneath
it. Turn inputs include prior history and snapshots of orders, tickets, policy
documents, and the reference date; outputs include the response and actions.
All spans share session metadata. Scenario roots also include the scenario,
run ID, repeat index, and total repeat count.

Interactive conversations start with the first message and end on `/new` or
exit (including errors). Scenario conversations end after their final turn.
When embedding the agent, use `with Agent(...) as agent:` or call
`agent.close()` when the conversation ends. Imports and offline unit tests do
not initialize logging; tracing is a no-op without an initialized logger.
