# Sample support agent

This repository contains the starter code for the [Fix a support agent with Braintrust](https://docs.braintrust.dev/support-agent-tutorial) tutorial. You’ll use it to find a bug in conversation traces, verify a fix with evals, and monitor new conversations for regressions.

The sample is a Python support agent for a fictional online store. It answers questions about orders and products, handles refund requests, and escalates issues to a human support queue. Braintrust tracing is already configured.

Orders, refunds, and tickets are simulated. Model calls are real and incur provider charges. The app includes an intentional defect for the tutorial and is not intended for production use.

## Set up

You'll need Python 3.12 or later, [uv](https://docs.astral.sh/uv/getting-started/installation/), an OpenAI API key, and a [Braintrust API key](https://www.braintrust.dev/app/~/configuration/api-keys). The tutorial also uses a GitHub account and a coding agent [connected to Braintrust](https://docs.braintrust.dev/tracing-quickstart#connect-to-braintrust).

[Fork this repository](https://github.com/braintrustdata/sample-support-agent/fork) so Loop can open a fix PR in your fork. Clone your fork, replacing `YOUR_USERNAME` with your GitHub username:

```bash
git clone https://github.com/YOUR_USERNAME/sample-support-agent.git
cd sample-support-agent
uv sync
cp .env.example .env
```

Set `OPENAI_API_KEY` and `BRAINTRUST_API_KEY` in `.env` to your own API keys. Keep this file private and out of version control. Set `MODEL` to choose a model; its default is shown in `.env.example`. Exported environment variables take precedence over `.env`.

## Run sample conversations

```bash
uv run support-conversations
```

This runs 28 conversations with 54 customer turns and sends traces to the **Sample - Support agent** project in Braintrust. Each trace contains a conversation's turns, model calls, and tool results. Completed turns are also saved to a new JSONL file under `runs/`.

Each conversation starts with fresh order state. Follow-up turns share its history and state. The sample uses April 15, 2026 as its reference date so eligibility decisions don't change as time passes.

Open the project in Braintrust, then follow the tutorial to [connect your fork and enable Patterns](https://docs.braintrust.dev/support-agent-tutorial#set-up-the-agent).

To list scenarios without making model calls or run a single conversation:

```bash
uv run support-conversations --list
uv run support-conversations --scenario backpack-return
```

Repeat `--scenario NAME` to select several scenarios. Use `--repeat 3` to repeat them with fresh state, or `--output runs/my-run.jsonl` to choose a new output file. Existing output files aren't overwritten. If a run fails, completed turns remain in the output file. Address the error, then rerun the affected scenario.

## Chat with the agent

For an interactive conversation, run:

```bash
uv run support-chat
```

Try “Please refund my backpack, order ORD-1001” or “How do I clean my travel mug?” Use `/new` to start a fresh conversation with reset order state, or `/quit` to exit. Interactive conversations are also traced to Braintrust.

## Build and run an eval

The starter doesn't include an eval dataset or scorer. In the tutorial, you [create them with Loop](https://docs.braintrust.dev/support-agent-tutorial#fix-and-eval), then have your coding agent write and run an eval locally against the original code and the fix. The eval uses the saved dataset and scorer in Braintrust.

To replay a complete conversation, create a fresh `Agent` and call `Agent.chat_turn(prompt)` for each turn in order. To replay an individual later turn, restore both its prior message history and application state. The traced turn inputs contain snapshots of the history, orders, tickets, policies, and reference date needed to inspect that state. Score the new tool results rather than the saved response.

Use `with Agent(...) as agent:` or call `agent.close()` when the conversation ends. After an API or tool error, start a new conversation rather than retrying a partially completed action.

## Run offline tests

```bash
uv run python -m unittest discover -s tests -v
```

These tests check state isolation, tool behavior, history handling, and error propagation without making model calls or sending Braintrust traces. They complement the live eval you build during the tutorial.

## License

[Apache License 2.0](LICENSE).
