from faker import Faker

fake = Faker("en_IN")


class FakeDataGenerator:

    def __init__(self):
        self.mapping = {}

    def generate(self, pii_type):

        if pii_type == "PERSON":
            return fake.name()

        if pii_type == "EMAIL":
            return fake.email()

        if pii_type == "PHONE":
            return fake.phone_number()

        if pii_type == "COMPANY":
            return fake.company()

        if pii_type == "ADDRESS":
            return fake.address().replace("\n", ", ")

        if pii_type == "DOB":
            return fake.date_of_birth(
                minimum_age=18,
                maximum_age=70
            ).strftime("%d %B %Y")

        if pii_type == "SSN":
            return fake.ssn()

        if pii_type == "CREDIT_CARD":
            return fake.credit_card_number()

        if pii_type == "IP":
            return fake.ipv4()

        return "[REDACTED]"

    def replace(self, pii_type, original):

        key = (pii_type, original)

        if key not in self.mapping:
            self.mapping[key] = self.generate(pii_type)

        return self.mapping[key]