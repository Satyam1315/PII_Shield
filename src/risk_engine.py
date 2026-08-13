class RiskEngine:

    def __init__(self):
        self.rules = {
            "REDACT": 0.90,
            "REVIEW": 0.70
        }

    def decide(self, confidence):

        if confidence >= self.rules["REDACT"]:
            return "REDACT"

        if confidence >= self.rules["REVIEW"]:
            return "REVIEW"

        return "KEEP"

    def process(self, detections):

        results = []

        for detection in detections:

            confidence = detection["confidence"]

            action = self.decide(confidence)

            result = detection.copy()
            result["action"] = action

            results.append(result)

        return results