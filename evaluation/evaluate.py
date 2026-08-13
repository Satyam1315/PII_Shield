import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).parent.parent / "src")
)

from redact import detect_pii


tests = [

    (
        "Contact Person: Sarthak Malvadkar; Telephone: + 91 20 4505 3237; E-mail: cs.connect@kshinternational.com",

        [
            ("Sarthak Malvadkar", "PERSON"),
            ("+ 91 20 4505 3237", "PHONE"),
            ("cs.connect@kshinternational.com", "EMAIL")
        ]
    ),

    (
        "Registered Office: 11/3, Village Birdewadi, Chakan, Pune – 410 501, Maharashtra, India; CIN: U28129PN1979PLC141032",

        [
            ("11/3, Village Birdewadi, Chakan, Pune – 410 501, Maharashtra, India", "ADDRESS"),
            ("U28129PN1979PLC141032", "SSN")
        ]
    ),

    (
        "In consultation with BRLMs Nuvama Wealth Management Limited and HDFC Bank Limited, SEBI approved DRHP on February 21, 2025.",

        [
            ("Nuvama Wealth Management Limited", "COMPANY"),
            ("HDFC Bank Limited", "COMPANY"),
            ("February 21, 2025", "DOB")
        ]
    ),

    (
        "Ticket #98421: Rashi Patil (rashhi.patil@gmail.com) from +91 9876543210 card 4532-1122-3344-5566 SSN 123-45-6789 IP 192.168.1.45",

        [
            ("Rashi Patil", "PERSON"),
            ("rashhi.patil@gmail.com", "EMAIL"),
            ("+91 9876543210", "PHONE"),
            ("4532-1122-3344-5566", "CREDIT_CARD"),
            ("123-45-6789", "SSN"),
            ("192.168.1.45", "IP")
        ]
    ),

    (
        "Rohan Dey (rohan.dey@gmail.com) at Nidec Industrial Automation India Private Limited, born August 16, 2011, PAN ABCDE1234F",

        [
            ("Rohan Dey", "PERSON"),
            ("rohan.dey@gmail.com", "EMAIL"),
            ("Nidec Industrial Automation India Private Limited", "COMPANY"),
            ("August 16, 2011", "DOB"),
            ("ABCDE1234F", "SSN")
        ]
    )
]


def normalize(text):
    return (
        text.lower()
        .replace(" ", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
    )


tp = 0
fp = 0
fn = 0

for text, expected in tests:

    detected = detect_pii(text)

    predictions = {
        (normalize(value), pii_type)
        for _, _, pii_type, value in detected
    }

    expected_set = {
        (normalize(value), pii_type)
        for value, pii_type in expected
    }

    tp += len(predictions & expected_set)
    fp += len(predictions - expected_set)
    fn += len(expected_set - predictions)


precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
accuracy = tp / (tp + fp + fn) if tp + fp + fn else 0


print("=" * 50)
print("PII EVALUATION")
print("=" * 50)

print("Expected PII :", tp + fn)
print("Detected PII :", tp + fp)

print()
print("True Positives :", tp)
print("False Positives:", fp)
print("False Negatives:", fn)

print()
print(f"Precision : {precision:.2%}")
print(f"Recall    : {recall:.2%}")
print(f"Accuracy  : {accuracy:.2%}")

print("=" * 50)