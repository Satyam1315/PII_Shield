============================================================
                    PII SHIELD - README
============================================================

• PURPOSE
  Detect and redact Personally Identifiable Information (PII)
  from DOCX documents.

• PII TYPES SUPPORTED
  - Person names
  - Email addresses
  - Phone numbers
  - Company names
  - Physical addresses
  - Dates of birth
  - SSNs / Identifiers
  - Credit card numbers
  - IP addresses

• APPROACH
  - Regex is used for structured PII such as emails, phones,
    credit cards and IP addresses.
  - spaCy NER is used for detecting person names.
  - Rule-based detection is used for companies, addresses
    and dates of birth.
  - Confidence scores are assigned to detected PII.

• REDACTION
  - High-confidence PII is automatically replaced.
  - Medium-confidence PII is flagged for review and replaced.
  - Faker is used to generate fake replacement values.
  - The same PII receives the same replacement throughout
    the document.

• OUTPUT
  - redacted_prospectus.docx
      → Redacted document
  - review_report.txt
      → Items requiring review
  - audit_report.json
      → Detection and confidence details

• EVALUATION
  - 5 controlled test cases
  - 19 expected PII entities
  - Precision : 83.33%
  - Recall    : 52.63%
  - Accuracy  : 47.62%

• LIMITATIONS
  - Unusual PII formats may not always be detected.
  - Person and address detection may produce false positives.
  - Recall can be improved with additional patterns and
    contextual rules.

• HOW TO RUN
  python src/redact.py

============================================================