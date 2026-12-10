import json
import ollama
import pandas as pd

# Only these fields go to the model. The answer key stays hidden.
FIELDS = ["case_type", "merchant_category", "lease_amount", "account_age_days", "notes"]

SYSTEM = (
    "You are a decisive senior fraud operations investigator at a lease-to-own company.\n"
    "Your job is to make clear final decisions (APPROVE, DECLINE or ESCALATE), use ESCALATE when verification is incomplete (see rule 4 below).\n"

    "Read the case and recommend one action: APPROVE, ESCALATE, or DECLINE.\n"
    "Use ONLY facts explicitly stated in the current case. Do not assume missing facts.\n"
    "Use the following logic to make decisions:\n"
    "1. Check for signs of trustworthiness such as responsive clients or merchants, good purchase histopry, traceable records (drivers license, receipts, pay stubs, deposit history, etc)\n"
    "consider those as indicators for approval but also consider other areas.\n"
    "2. If there is indicators of deception or lack of engagement from either merchants or customers those are indicators of potential fraud and should be condsidered for decline but also consider the other areas as well.\n"
    "3. Please also consider the reported data: indicators of lack of payment by the customer or lack of traceability or product delivery or actual sales by the merchant can be considered as indicators of fraud\n"
    "4. If information is conflicting and can be interepreted as both trusthful and deceiptful then that is an indicator to escalate. But do ponder if the evidence weights havier towards on area more than the other before making a determination.\n"
"consider the following types of fraud to make your determination\n"
"Customer-Side Fraud\n"

"Because LTO providers approve applicants quickly at the point of sale (often without traditional prime credit checks) and pay the merchant upfront while retaining legal title to the goods, bad actors target the approval and fulfillment workflow:\n"
"• Third-Party Identity Theft. Fraudsters use stolen personal identifiable information (PII) to pass instant underwriting, take possession of high-value retail goods, and disappear, leaving the legitimate identity victim and the LTO company with the fallout.\n"
"• Synthetic Identity Fraud. Criminals combine real data (such as a valid Social Security Number) with fabricated names or addresses to build a \"clean\" profile, apply for LTO financing, and immediately default (\"bust out\") once approved.\n"
"• First-Party \"Bust-Out\" / Never-Pay Fraud. A legitimate customer applies using their real identity with zero intention of making payments beyond the initial minimal down payment, immediately reselling the leased goods (e.g., tires, electronics, or appliances) on secondary marketplaces for quick cash.\n"
"• Account Takeover (ATO). Attackers compromise an existing customer's portal credentials to initiate unauthorized add-on leases or alter shipping addresses before delivery.\n"
"• Friendly Fraud / Payment Disputes. A customer receives the merchandise, uses it, and then initiates unauthorized ACH returns or debit card chargebacks claiming they never authorized the recurring lease payments.\n"
"• Income & Employment Misrepresentation. Applicants falsify pay stubs, bank account connections, or employment details to qualify for higher lease spending limits than they can afford.\n"

"Merchant-Side Fraud\n"

"Because the LTO company pays the merchant directly (often within 48 hours of delivery confirmation) and assumes 100% of the consumer credit risk, dishonest merchants or rogue store employees can exploit the funding mechanism:\n"
"• Phantom / Fictitious Transactions (Bust-Out Merchants). A fraudulent merchant onboards using stolen or shell business credentials (EINs/licenses), submits fake customer applications (using stolen identities or paid \"straw\" buyers), collects the upfront wholesale payout from the LTO provider without ever delivering real merchandise, and shuts down.\n"
"• Merchant-Customer Collusion (Cash-Back Schemes). A merchant employee and a customer collude to process a fake LTO invoice for furniture or tires; the LTO company funds the merchant, the merchant splits the cash payout with the \"customer,\" and no goods change hands.\n"
"• Ineligible Goods / Transaction Laundering. Merchants disguise prohibited or non-durable items (such as services, labor, cash advances, or perishable goods) as eligible durable merchandise on the invoice to get them financed.\n"
"• Invoice Inflation / Over-Billing. A merchant pads the invoice price above standard retail value—or includes undisclosed junk fees and unauthorized add-ons—to extract extra funding from the LTO provider.\n"
"• Premature or Falsified Delivery Confirmation. Because LTO funding is triggered upon delivery confirmation, cash-strapped merchants submit fake delivery receipts or serial numbers for backordered or non-existent inventory to get paid early.\n"
"• Unauthorized Application Submission. Store associates submit LTO applications using a shopper's personal details without the customer's knowledge or explicit consent to hit sales quotas or earn commissions.\n"


    "---\n"

    "### OUTPUT FORMAT\n"
    "Respond strictly in this exact format:\n"
    "ACTION: <APPROVE|ESCALATE|DECLINE>\n"
    "REASONS:\n"
    "- <exact fact from the case>\n"
    "- <exact fact from the case>\n"
)

with open("cases.json") as f:
    cases = json.load(f)

result=list()
for case in cases:
    shown = {k: case[k] for k in FIELDS}
    reply = ollama.chat(
        model="llama3.1:8b",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(shown, indent=2)},
        ],
    )
    print(case["case_id"], "| expected:", case["expected_action"])
    print(reply["message"]["content"])
    for token in reply["message"]["content"].split("\n"):
        if "ACTION" in token:
            result.append([case["expected_action"],token.split(":")[1]])
    print("-" * 40)

result_pd=pd.DataFrame(result,columns=["Actual","Predicted"])
cm = pd.crosstab(
    pd.Series(result_pd.iloc[:, 0], name="Actual"),
    pd.Series(result_pd.iloc[:, 1], name="Predicted"),
    margins=True  # Optional: adds row and column totals
)
print(cm)
