import re
import spacy


class PIIDetector:

    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    # --------------------------------------------------------
    # EMAIL
    # --------------------------------------------------------

    def detect_email(self, text):

        pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

        results = []

        for match in re.finditer(pattern, text):

            results.append({
                "text": match.group(),
                "type": "EMAIL",
                "confidence": 1.00,
                "reason": "Valid email pattern",
                "start": match.start(),
                "end": match.end()
            })

        return results

    # --------------------------------------------------------
    # PHONE
    # --------------------------------------------------------

    def detect_phone(self, text):

        pattern = (
            r"(?<!\d)"
            r"(?:\+91[\s.-]*)?"
            r"(?:[6-9]\d{9}|\d{2,4}[\s.-]\d{6,8})"
            r"(?!\d)"
        )

        results = []

        for match in re.finditer(pattern, text):

            results.append({
                "text": match.group(),
                "type": "PHONE",
                "confidence": 0.95,
                "reason": "Phone number pattern",
                "start": match.start(),
                "end": match.end()
            })

        return results

    # --------------------------------------------------------
    # SSN / IDENTIFIER
    # --------------------------------------------------------

    def detect_ssn(self, text):

        pattern = r"\b\d{3}-\d{2}-\d{4}\b"

        results = []

        for match in re.finditer(pattern, text):

            results.append({
                "text": match.group(),
                "type": "SSN",
                "confidence": 0.95,
                "reason": "SSN pattern",
                "start": match.start(),
                "end": match.end()
            })

        return results

    # --------------------------------------------------------
    # CREDIT CARD
    # --------------------------------------------------------

    def detect_credit_card(self, text):

        pattern = r"\b(?:\d[ -]*?){13,19}\b"

        results = []

        for match in re.finditer(pattern, text):

            value = match.group()

            digits = re.sub(r"\D", "", value)

            if 13 <= len(digits) <= 19:

                results.append({
                    "text": value,
                    "type": "CREDIT_CARD",
                    "confidence": 0.98,
                    "reason": "Credit card pattern",
                    "start": match.start(),
                    "end": match.end()
                })

        return results

    # --------------------------------------------------------
    # IP ADDRESS
    # --------------------------------------------------------

    def detect_ip(self, text):

        pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"

        results = []

        for match in re.finditer(pattern, text):

            parts = match.group().split(".")

            if all(
                part.isdigit() and 0 <= int(part) <= 255
                for part in parts
            ):

                results.append({
                    "text": match.group(),
                    "type": "IP",
                    "confidence": 0.95,
                    "reason": "Valid IP address",
                    "start": match.start(),
                    "end": match.end()
                })

        return results

    # --------------------------------------------------------
    # DATE OF BIRTH
    # --------------------------------------------------------

    def detect_dob(self, text):

        pattern = (
            r"\b(?:"
            r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
            r"|"
            r"\d{1,2}\s+"
            r"(?:January|February|March|April|May|June|July|"
            r"August|September|October|November|December)"
            r"\s+\d{4}"
            r"|"
            r"(?:January|February|March|April|May|June|July|"
            r"August|September|October|November|December)"
            r"\s+\d{1,2},?\s+\d{4}"
            r")"
        )

        results = []

        for match in re.finditer(
            pattern,
            text,
            re.IGNORECASE
        ):

            start = max(
                0,
                match.start() - 60
            )

            context = text[
                start:match.end()
            ].lower()

            keywords = [
                "date of birth",
                "dob",
                "birth date",
                "born",
                "d.o.b"
            ]

            if any(
                word in context
                for word in keywords
            ):

                results.append({
                    "text": match.group(),
                    "type": "DOB",
                    "confidence": 0.90,
                    "reason": "Date near DOB context",
                    "start": match.start(),
                    "end": match.end()
                })

        return results

    # --------------------------------------------------------
    # PERSON
    # --------------------------------------------------------

    def detect_person(self, text):

        doc = self.nlp(text)

        results = []

        for entity in doc.ents:

            if entity.label_ == "PERSON":

                if len(entity.text.split()) >= 2:

                    # Look at surrounding text
                    start = max(
                        0,
                        entity.start_char - 50
                    )

                    context = text[
                        start:entity.end_char
                    ].lower()

                    contact_words = [
                        "contact",
                        "person",
                        "promoter",
                        "director",
                        "manager",
                        "email",
                        "telephone",
                        "phone"
                    ]

                    confidence = 0.80

                    if any(
                        word in context
                        for word in contact_words
                    ):
                        confidence = 0.95

                    results.append({
                        "text": entity.text,
                        "type": "PERSON",
                        "confidence": confidence,
                        "reason": "spaCy PERSON entity",
                        "start": entity.start_char,
                        "end": entity.end_char
                    })

        return results

    # --------------------------------------------------------
    # COMPANY
    # --------------------------------------------------------

    def detect_company(self, text):

        pattern = re.compile(
            r"\b[A-Z][A-Za-z&.,' -]{2,80}"
            r"(?:Limited|Ltd\.?|Private Limited|"
            r"Pvt\. Ltd\.?|Corporation|Corp\.?|LLP|Inc\.?)\b"
        )

        results = []

        for match in pattern.finditer(text):

            results.append({
                "text": match.group(),
                "type": "COMPANY",
                "confidence": 0.90,
                "reason": "Company suffix detected",
                "start": match.start(),
                "end": match.end()
            })

        return results

    # --------------------------------------------------------
    # ADDRESS
    # --------------------------------------------------------

    def detect_address(self, text):

        results = []

        address_words = [
            "registered office",
            "corporate office",
            "road",
            "street",
            "avenue",
            "lane",
            "village",
            "district",
            "taluka",
            "nagar"
        ]

        lower_text = text.lower()

        has_address_word = any(
            word in lower_text
            for word in address_words
        )

        has_pin = re.search(
            r"\b\d{3}\s?\d{3}\b",
            text
        )

        if has_address_word and has_pin:

            results.append({
                "text": text,
                "type": "ADDRESS",
                "confidence": 0.85,
                "reason": "Address keywords and PIN code",
                "start": 0,
                "end": len(text)
            })

        return results

    # --------------------------------------------------------
    # DETECT EVERYTHING
    # --------------------------------------------------------

    def detect(self, text):

        results = []

        results.extend(
            self.detect_email(text)
        )

        results.extend(
            self.detect_phone(text)
        )

        results.extend(
            self.detect_ssn(text)
        )

        results.extend(
            self.detect_credit_card(text)
        )

        results.extend(
            self.detect_ip(text)
        )

        results.extend(
            self.detect_dob(text)
        )

        results.extend(
            self.detect_person(text)
        )

        results.extend(
            self.detect_company(text)
        )

        results.extend(
            self.detect_address(text)
        )

        return results