PII_TYPES = [
    "PERSON",
    "EMAIL",
    "PHONE",
    "COMPANY",
    "ADDRESS",
    "DOB",
    "SSN",
    "CREDIT_CARD",
    "IP"
]

CONFIDENCE = {
    "EMAIL": 1.00,
    "PHONE": 0.95,
    "CREDIT_CARD": 0.98,
    "SSN": 0.95,
    "IP": 0.95,
    "PERSON": 0.80,
    "COMPANY": 0.85,
    "ADDRESS": 0.85,
    "DOB": 0.90
}

DEFAULT_ACTION = "REPLACE"

OUTPUT_DIR = "output"