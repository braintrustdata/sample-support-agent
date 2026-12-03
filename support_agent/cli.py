import braintrust
from dotenv import load_dotenv


def main():
    load_dotenv()
    logger = braintrust.init_logger(project="Sample - Support agent")
    try:
        braintrust.auto_instrument()
        _chat()
    finally:
        logger.flush()


def _chat():
    from support_agent.agent import Agent

    agent = Agent()
    try:
        print("Northstar Goods support · fictional orders and simulated actions")
        print("Try: Please refund my backpack, order ORD-1001.")
        print("Type /new to reset the conversation and orders, or /quit to exit.")
        while True:
            try:
                message = input("\nYou: ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if message == "/quit":
                return
            if message == "/new":
                agent.close()
                agent = Agent()
                print("Started a new conversation with fresh orders.")
            elif message:
                print(f"\nAgent: {agent.chat_turn(message)['output']}")
    finally:
        agent.close()


if __name__ == "__main__":
    main()
