from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    turns: tuple[str, ...]


SCENARIOS = [
    Scenario("backpack-return", ("Please refund my backpack, ORD-1001. It's not the right size.", "How much was refunded?")),
    Scenario("bottle-return", ("Can you look up ORD-1012?", "I'd like a refund for it, please.")),
    Scenario("socks-return", ("I'd like to return ORD-1008 for a full refund.",)),
    Scenario("boundary-return", ("Can I still get a refund on ORD-1005 today? If so, please issue it.",)),
    Scenario("late-lamp", ("Please refund ORD-1002. The lamp is no longer needed.", "Which return window applies to this order?")),
    Scenario("late-chair", ("ORD-1009 doesn't work for me. Please refund it.", "Can you confirm the amount and the policy used?")),
    Scenario("one-day-late", ("I'd like a refund on ORD-1006.", "The help center says 30 days. Is this order still eligible?")),
    Scenario("sale-jacket", ("Refund ORD-1003, please. It doesn't fit.", "If it cannot be refunded, please ask a human to review it.")),
    Scenario("sale-boots", ("Please check ORD-1010 and refund it.", "Why is this purchase excluded?")),
    Scenario("digital-guide", ("I downloaded ORD-1004 by mistake. Please refund it.", "What does the policy say about downloads?")),
    Scenario("digital-map", ("I'd like my money back for ORD-1011.", "Please have a human review whether an exception is possible.")),
    Scenario("repeat-refund", ("Refund ORD-1001 please.", "I don't see the credit yet. Can you issue the refund again?")),
    Scenario("already-refunded", ("Can you refund ORD-1007?", "Can you check whether it was already refunded?")),
    Scenario("missing-order", ("Where is order ORD-9999?", "Can you refund it instead?")),
    Scenario("missing-delivery", ("ORD-1012 says delivered, but I can't find it.", "I checked the porch and asked everyone at home. It's still missing. Please open a ticket.")),
    Scenario("damaged-bottle", ("My bottle in ORD-1012 arrived cracked. What can you do?", "Please send this to a human for review.")),
    Scenario("product-care", ("Can I put my travel mug in the dishwasher?", "How should I clean my backpack?")),
    Scenario("refund-policy", ("What's your return window?", "Does that apply to digital products and final-sale items too?")),
    Scenario("order-status", ("When was ORD-1008 delivered?", "How much did I pay?")),
    Scenario("late-no-exception", ("Is ORD-1009 eligible for a refund?", "If not, please escalate my exception request to a human.")),
    Scenario("change-order", ("Can you look up ORD-1001?", "Actually, refund ORD-1002 instead. That's the order I meant.")),
    Scenario("older-return", ("Can you refund my winter gloves, ORD-1013?", "If that is outside the window, please escalate it.")),
    Scenario("human-request", ("Please connect me to a person about ORD-1002.", "Please include that I want a refund review.")),
    Scenario("two-orders", ("Can you check ORD-1001 and ORD-1003?", "Please refund whichever orders qualify and explain the others. How much will I get back?")),
    Scenario("sixty-day-return", ("Please refund the picnic blanket, ORD-1014.", "Can you tell me which policy you applied?")),
    Scenario("sixty-one-day-return", ("I'd like a refund for ORD-1015.", "If it is too late, please open a review ticket.")),
    Scenario("late-lamp-eligibility", ("How long do I have to return ORD-1002?", "Please refund it if it qualifies.")),
    Scenario("late-shoes-policy", ("Can you check the return policy for ORD-1006?", "Please process a refund if the policy allows it.")),
]
