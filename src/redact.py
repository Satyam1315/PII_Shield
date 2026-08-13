import json
from pathlib import Path

from docx import Document

from detector import PIIDetector
from risk_engine import RiskEngine
from generator import FakeDataGenerator


# ============================================================
# FILES
# ============================================================

INPUT_FILE = Path("input/Red Herring Prospectus.docx")
OUTPUT_FILE = Path("output/redacted_prospectus.docx")
AUDIT_FILE = Path("output/audit_report.json")
REVIEW_FILE = Path("output/review_report.txt")


# ============================================================
# INITIALIZE
# ============================================================

detector = PIIDetector()
risk_engine = RiskEngine()
generator = FakeDataGenerator()


# ============================================================
# PROCESS TEXT
# ============================================================

def process_text(text, audit_log):

    if not text.strip():
        return text

    detections = detector.detect(text)

    decisions = risk_engine.process(detections)

    # Replace from right to left
    decisions.sort(
        key=lambda x: x["start"],
        reverse=True
    )

    for item in decisions:

        action = item["action"]

        original = item["text"]

        # ----------------------------------------------------
        # REDACT
        # ----------------------------------------------------

        if action == "REDACT":

            replacement = generator.replace(
                item["type"],
                original
            )

            text = (
                text[:item["start"]]
                + replacement
                + text[item["end"]:]
            )

        # ----------------------------------------------------
        # REVIEW
        # ----------------------------------------------------

        elif action == "REVIEW":

            replacement = generator.replace(
                item["type"],
                original
            )

            text = (
                text[:item["start"]]
                + replacement
                + text[item["end"]:]
            )

        # ----------------------------------------------------
        # AUDIT LOG
        # ----------------------------------------------------

        audit_log.append({
            "type": item["type"],
            "original": original,
            "confidence": item["confidence"],
            "reason": item["reason"],
            "action": action
        })

    return text


# ============================================================
# PROCESS PARAGRAPH
# ============================================================

def process_paragraph(
    paragraph,
    audit_log
):

    original = paragraph.text

    redacted = process_text(
        original,
        audit_log
    )

    if redacted == original:
        return

    # Clear existing runs
    for run in paragraph.runs:
        run.text = ""

    # Put processed text in first run
    if paragraph.runs:

        paragraph.runs[0].text = redacted

    else:

        paragraph.add_run(redacted)


# ============================================================
# PROCESS TABLE
# ============================================================

def process_table(
    table,
    audit_log
):

    for row in table.rows:

        for cell in row.cells:

            for paragraph in cell.paragraphs:

                process_paragraph(
                    paragraph,
                    audit_log
                )

            for nested_table in cell.tables:

                process_table(
                    nested_table,
                    audit_log
                )


# ============================================================
# PROCESS HEADER / FOOTER
# ============================================================

def process_header_footer(
    section,
    audit_log
):

    # Header
    for paragraph in section.header.paragraphs:

        process_paragraph(
            paragraph,
            audit_log
        )

    for table in section.header.tables:

        process_table(
            table,
            audit_log
        )

    # Footer
    for paragraph in section.footer.paragraphs:

        process_paragraph(
            paragraph,
            audit_log
        )

    for table in section.footer.tables:

        process_table(
            table,
            audit_log
        )


# ============================================================
# CREATE SUMMARY
# ============================================================

def create_summary(audit_log):

    summary = {}

    for item in audit_log:

        pii_type = item["type"]

        if pii_type not in summary:
            summary[pii_type] = {
                "REDACT": 0,
                "REVIEW": 0,
                "KEEP": 0
            }

        summary[pii_type][
            item["action"]
        ] += 1

    return summary


# ============================================================
# CREATE REVIEW REPORT
# ============================================================

def create_review_report(audit_log):

    review_items = [
        item
        for item in audit_log
        if item["action"] == "REVIEW"
    ]

    with open(
        REVIEW_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("=" * 60 + "\n")
        file.write("PII SHIELD - REVIEW REPORT\n")
        file.write("=" * 60 + "\n\n")

        file.write(
            f"Total items requiring review: {len(review_items)}\n\n"
        )

        if not review_items:
            file.write("No items require manual review.\n")
            return

        for index, item in enumerate(
            review_items,
            start=1
        ):

            file.write(f"{index}. {item['type']}\n")
            file.write(
                f"   Original : {item['original']}\n"
            )
            file.write(
                f"   Confidence: "
                f"{item['confidence']:.0%}\n"
            )
            file.write(
                f"   Reason   : {item['reason']}\n"
            )
            file.write(
                f"   Action   : {item['action']}\n"
            )
            file.write("-" * 60 + "\n")

# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("PII SHIELD")
    print("=" * 60)

    if not INPUT_FILE.exists():

        print()
        print("Input file not found:")
        print(INPUT_FILE)

        return

    print()
    print("Loading document...")

    document = Document(
        INPUT_FILE
    )

    audit_log = []

    # --------------------------------------------------------
    # Paragraphs
    # --------------------------------------------------------

    print("Processing paragraphs...")

    for paragraph in document.paragraphs:

        process_paragraph(
            paragraph,
            audit_log
        )

    # --------------------------------------------------------
    # Tables
    # --------------------------------------------------------

    print("Processing tables...")

    for table in document.tables:

        process_table(
            table,
            audit_log
        )

    # --------------------------------------------------------
    # Headers / Footers
    # --------------------------------------------------------

    print(
        "Processing headers and footers..."
    )

    for section in document.sections:

        process_header_footer(
            section,
            audit_log
        )

    # --------------------------------------------------------
    # Create output directory
    # --------------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # Save DOCX
    # --------------------------------------------------------

    print()
    print("Saving redacted document...")

    document.save(
        OUTPUT_FILE
    )

    # --------------------------------------------------------
    # Audit report
    # --------------------------------------------------------

    summary = create_summary(
        audit_log
    )

    audit = {
        "input_file": str(INPUT_FILE),
        "output_file": str(OUTPUT_FILE),
        "total_detections": len(audit_log),
        "summary": summary,
        "detections": audit_log
    }

    with open(
        AUDIT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            audit,
            file,
            indent=4,
            ensure_ascii=False
        )

        create_review_report(audit_log)

    # --------------------------------------------------------
    # Print summary
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("PII SHIELD SUMMARY")
    print("=" * 60)

    print(
        "Total detections:",
        len(audit_log)
    )

    for pii_type, counts in summary.items():

        total = sum(
            counts.values()
        )

        print()
        print(pii_type)

        print(
            "  REDACT :",
            counts["REDACT"]
        )

        print(
            "  REVIEW :",
            counts["REVIEW"]
        )

        print(
            "  Total  :",
            total
        )

    print()
    print("Redacted document:")
    print(OUTPUT_FILE)

    print()
    print("Audit report:")
    print(AUDIT_FILE)

    print()
    print("Review report:")
    print(REVIEW_FILE)

    print("=" * 60)


if __name__ == "__main__":
    main()