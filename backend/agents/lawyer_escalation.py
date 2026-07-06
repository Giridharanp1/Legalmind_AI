class LawyerEscalationAgent:
    def __init__(self):
        pass

    def evaluate_escalation(self, document_type: str, risk_profile: dict) -> dict:
        """
        Determines the lawyer escalation status based on risk levels and document type.
        """
        doc_type_lower = document_type.lower()
        urgency = risk_profile.get("urgency_score", 20)
        legal_risk = risk_profile.get("legal_risk", "LOW")
        compliance_risk = risk_profile.get("compliance_risk", "LOW")
        financial_risk = risk_profile.get("financial_risk", "LOW")

        # Case 1: Urgent Criminal or Active Litigation Summon -> Urgently Required
        if "fir" in doc_type_lower or "court notice" in doc_type_lower or legal_risk == "HIGH" or compliance_risk == "HIGH":
            status = "Lawyer Urgently Required"
            confidence_score = 0.95
            
            if "fir" in doc_type_lower:
                reasoning = "An FIR has been registered. Because criminal allegations require immediate bail assessment, defense strategies, and understanding of police custody powers, active representation by a criminal advocate is urgently required."
            elif "court notice" in doc_type_lower:
                reasoning = "An active court summons has been issued. Failure to file a response or appear within the strict deadline can lead to an ex-parte decree against you. Professional advocacy is urgently required to submit a valid Written Statement."
            else:
                reasoning = "High legal and compliance risks detected. The document contains elements of active liability or potential statutory penal charges that require immediate judicial navigation."

        # Case 2: Pre-litigation Legal Notices or Contracts with Medium Risk -> Recommended
        elif "legal notice" in doc_type_lower or financial_risk == "HIGH" or legal_risk == "MEDIUM":
            status = "Lawyer Recommended"
            confidence_score = 0.85
            
            if "legal notice" in doc_type_lower:
                reasoning = "A pre-litigation Legal Notice has been received. While not yet in court, sending a formal response drafted by a lawyer sets your legal boundaries and often resolves the dispute prior to filing a lawsuit."
            else:
                reasoning = "High financial or moderate legal risks identified. A lawyer is recommended to draft custom clauses or review liability/compensation clauses to prevent future litigation."

        # Case 3: Consumer complaints -> Recommended (in person is optional)
        elif "consumer" in doc_type_lower:
            status = "Lawyer Recommended"
            confidence_score = 0.75
            reasoning = "Under the Consumer Protection Act, you can legally file and argue your case in person without a lawyer. However, if the service provider has a strong legal team, consulting a consumer lawyer is recommended to compile a solid complaint format."

        # Case 4: RTI applications -> Can handle independently
        elif "rti" in doc_type_lower:
            status = "Can Handle Independently"
            confidence_score = 0.98
            reasoning = "RTI applications are specifically designed for direct citizen usage. No advocate is required to file RTIs or First Appeals. You can follow the provided roadmap to draft and submit this on your own."

        # Case 5: Low-risk documents/Agreements -> Can handle independently
        else:
            status = "Can Handle Independently"
            confidence_score = 0.80
            reasoning = "The document is a standard agreement or low-risk contract. You can execute it independently by following standard clauses or applying the recommended template revisions."

        return {
            "status": status,
            "confidence_score": confidence_score,
            "reasoning": reasoning
        }
