from transformers import pipeline
from config.model_config import CLASSIFIER_MODEL_NAME, CLASSIFICATION_THRESHOLD

class ClauseClassificationAgent:
    def __init__(self):
        print("Loading Clause Classification Model...")
        self.classifier = pipeline(
            "zero-shot-classification",
            model=CLASSIFIER_MODEL_NAME
        )

        self.labels = [
            "Confidentiality Clause",
            "Payment Clause",
            "Termination Clause",
            "Liability Clause",
            "Arbitration Clause",
            "Governing Law Clause",
            "Intellectual Property Clause",
            "Non-Compete Clause",
            "Indemnification Clause",
            "Force Majeure Clause",
            "Data Protection Clause",
            "Warranty Clause",
            "Assignment Clause",
            "Severability Clause",
            "Amendment Clause",
            "Notice Clause"
        ]

        self.confidence_threshold = CLASSIFICATION_THRESHOLD

        self.keyword_rules = {
            "Confidentiality Clause": [
                "confidential", "confidentiality", "non-disclosure", "disclose"
            ],
            "Payment Clause": [
                "salary", "payment", "compensation", "invoice", "fees", "remuneration"
            ],
            "Termination Clause": [
                "terminate", "termination", "notice period", "end this agreement"
            ],
            "Liability Clause": [
                "liable", "liability", "damages", "losses", "responsible for"
            ],
            "Arbitration Clause": [
                "arbitration", "arbitrator", "dispute resolution"
            ],
            "Governing Law Clause": [
                "governed by", "laws of", "jurisdiction"
            ],
            "Intellectual Property Clause": [
                "intellectual property", "copyright", "patent", "trademark", "ownership of work"
            ],
            "Non-Compete Clause": [
                "non-compete", "competing business", "competitor"
            ],
            "Indemnification Clause": [
                "indemnify", "indemnification", "hold harmless"
            ],
            "Force Majeure Clause": [
                "force majeure", "natural disaster", "acts of god"
            ],
            "Data Protection Clause": [
                "personal data", "data protection", "privacy", "gdpr"
            ],
            "Warranty Clause": [
                "warranty", "warrants", "guarantee"
            ],
            "Assignment Clause": [
                "assign this agreement", "assignment"
            ],
            "Severability Clause": [
                "severability", "invalid provision"
            ],
            "Amendment Clause": [
                "amendment", "modified in writing", "change this agreement"
            ],
            "Notice Clause": [
                "written notice", "notice shall be", "notice period"
            ]
        }
        print("Clause Classification Agent Ready")

    def keyword_classification(self, clause_text):
        text = clause_text.lower()
        for clause_type, keywords in self.keyword_rules.items():
            for keyword in keywords:
                if keyword in text:
                    return {
                        "text": clause_text,
                        "type": clause_type,
                        "confidence": 0.99,
                        "method": "Rule-Based"
                    }
        return None

    def model_classification(self, clause_text):
        result = self.classifier(
            clause_text,
            self.labels,
            multi_label=False
        )

        best_label = result["labels"][0]
        best_score = float(result["scores"][0])

        if best_score < self.confidence_threshold:
            best_label = "Unknown Clause"

        return {
            "text": clause_text,
            "type": best_label,
            "confidence": round(best_score, 4),
            "method": "BART"
        }

    def classify_clause(self, clause_text):
        rule_result = self.keyword_classification(clause_text)
        if rule_result:
            return rule_result
        return self.model_classification(clause_text)

    def analyze_clauses(self, clauses):
        report = []
        for clause in clauses:
            prediction = self.classify_clause(clause)
            report.append(prediction)
        return report

if __name__ == "__main__":
    print("Testing ClauseClassificationAgent...")
    agent = ClauseClassificationAgent()
    print("Ready!")
