import json
import ollama

# Only these fields go to the model. The answer key stays hidden.
FIELDS = ["case_type", "merchant_category", "lease_amount", "account_age_days", "notes"]

SYSTEM = (
    "You are a fraud operations assistant at a lease-to-own company. "
    "Read the case and recommend exactly one action: approve, escalate, or decline. "
    "Use only facts stated in the case. If key information is missing, choose escalate. "
    "Answer in this format:\n"
    "ACTION: <approve|escalate|decline>\n"
    "REASONS:\n- <fact from the case>\n- <fact from the case>"
)

with open("cases.json") as f:
    cases = json.load(f)

for case in cases[:3]:
    shown = {k: case[k] for k in FIELDS}
    reply = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(shown, indent=2)},
        ],
    )
    print(case["case_id"], "| expected:", case["expected_action"])
    print(reply["message"]["content"])
    print("-" * 40)
