import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import braintrust
from dotenv import load_dotenv
from support_agent.scenarios import SCENARIOS


def main():
    parser = argparse.ArgumentParser(description="Run scripted conversations through the real support agent.")
    parser.add_argument("--list", action="store_true", help="List scenarios without making model calls.")
    parser.add_argument("--scenario", action="append", help="Run a named scenario; repeat to select several.")
    parser.add_argument("--repeat", type=int, default=1, help="Repeat the selected scenarios with fresh state.")
    parser.add_argument("--output", type=Path, help="Write JSONL results to a new file; existing files are never overwritten.")
    args = parser.parse_args()
    if args.list:
        for scenario in SCENARIOS:
            print(f"{scenario.name}: {len(scenario.turns)} turns")
        return
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")
    names = {scenario.name for scenario in SCENARIOS}
    unknown = set(args.scenario or []) - names
    if unknown:
        parser.error(f"Unknown scenarios: {', '.join(sorted(unknown))}")
    scenarios = [s for s in SCENARIOS if not args.scenario or s.name in args.scenario]
    load_dotenv()
    logger = braintrust.init_logger(project="Sample - Support agent")
    try:
        braintrust.auto_instrument()
        _run(args, scenarios)
    finally:
        logger.flush()


def _run(args, scenarios):
    from support_agent.agent import Agent
    from support_agent.config import create_client

    client = create_client()
    run_id = uuid4().hex
    output = args.output or Path("runs") / f"{run_id}.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    print(f"Running {len(scenarios) * args.repeat} conversations. This makes paid model calls.")
    print(f"Results: {output}")
    with output.open("x") as handle:
        for repeat in range(args.repeat):
            for scenario in scenarios:
                with Agent(client=client, metadata={
                    "run_id": run_id, "scenario": scenario.name,
                    "repeat": repeat + 1, "repeat_count": args.repeat,
                }) as agent:
                    print(f"\n[{repeat + 1}] {scenario.name}")
                    for turn, prompt in enumerate(scenario.turns, start=1):
                        result = agent.chat_turn(prompt)
                        handle.write(json.dumps({
                            "run_id": run_id,
                            "scenario": scenario.name,
                            "repeat": repeat + 1,
                            "turn": turn,
                            "model": agent.model,
                            "created_at": datetime.now(timezone.utc).isoformat(),
                            **result,
                        }) + "\n")
                        handle.flush()
                        print(f"You: {prompt}\nAgent: {result['output']}")
    print("\nFinished. These are conversation records, not scored evaluation results.")


if __name__ == "__main__":
    main()
