import re

RULES = {  # checked from top to bottom; add your own keywords here
    "Salary": "salary|payroll", "Rent": "rent", "Tax": "tax|gst|tds",
    "ATM Withdrawal": "atm|cash withdrawal",
    "Food": "restaurant|cafe|food|bakery|pizza|grocery",
    "Transportation": "cab|taxi|metro|fuel|petrol|bus|train",
    "Utilities": "electricity|water|internet|broadband|mobile|gas",
    "Shopping": "store|mart|shopping|fashion|electronics|books",
    "Transfer": "transfer|neft|imps|upi",
}

def categorize(description):
    for category, words in RULES.items():
        if re.search(rf"\b({words})\b", str(description).lower()):
            return category
    return "Other"

CATEGORIES = list(RULES) + ["Other"]
