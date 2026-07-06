import re

class LegalRiskAssessmentAgent:
    def __init__(self):
        # Risk keywords and weights
        self.urgency_keywords = {
            r"\b(?:7|seven|3|three|5|five)\s+days\b": 95,
            r"\b(?:15|fifteen)\s+days\b": 80,
            r"\b(?:30|thirty)\b\s+days\b": 60,
            r"immediately|forthwith|without delay|urgent": 90,
            r"show cause|appear before|personal appearance": 85,
            r"notice period|reply within": 75
        }
        
        self.financial_keywords = {
            r"compensation|damages|claim|liable for|losses": "HIGH",
            r"rs\.?\s*\d+|rupees|\b(?:lakh|crore|thousand)\b": "HIGH",
            r"fine|penalty|interest|default in payment": "MEDIUM",
            r"fees|refund|invoice|invoice payment": "LOW"
        }

        self.compliance_keywords = {
            r"offence|ipc|penal code|criminal|accused|arrest|police station|fir": "HIGH",
            r"non-compliance|violation|breach|statutory|gdpr|tax|gst": "HIGH",
            r"licensing|permit|auditing|registration|record keeping": "MEDIUM",
            r"guidelines|advisory|compliance certificate": "LOW"
        }

        self.legal_keywords = {
            r"ex-parte|ex parte|decree|warrant|summons|court order|contempt": "HIGH",
            r"suit|injunction|forfeiture|arbitration|jurisdiction|dispute": "HIGH",
            r"liable|termination|intellectual property|breach of contract": "MEDIUM",
            r"notice|agreement|witness|affidavit": "LOW"
        }

    def assess_urgency(self, text: str) -> int:
        """
        Calculates urgency score (0-100) based on deadlines and urgency phrases.
        """
        urgency_score = 20  # Baseline
        for pattern, weight in self.urgency_keywords.items():
            if re.search(pattern, text, re.IGNORECASE):
                urgency_score = max(urgency_score, weight)
        return urgency_score

    def assess_risk_type(self, text: str, keyword_map: dict) -> tuple[str, list[str]]:
        """
        Scans text for specific risk categories and returns risk level and matched phrases.
        """
        matched_reasons = []
        highest_risk = "LOW"
        
        risk_hierarchy = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
        
        for pattern, risk_level in keyword_map.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                if risk_hierarchy[risk_level] > risk_hierarchy[highest_risk]:
                    highest_risk = risk_level
                matched_reasons.append(pattern.split("|")[0].replace(r"\b", "").strip())
                
        return highest_risk, list(set(matched_reasons))

    def analyze_risks(self, text: str, document_type: str) -> dict:
        urgency = self.assess_urgency(text)
        
        # Calculate individual risks
        financial, fin_matches = self.assess_risk_type(text, self.financial_keywords)
        compliance, comp_matches = self.assess_risk_type(text, self.compliance_keywords)
        legal, leg_matches = self.assess_risk_type(text, self.legal_keywords)
        
        # Formulate explanations
        reasons = []
        if urgency > 70:
            reasons.append("Critical deadlines detected in the text requiring immediate action or quick reply.")
        
        if financial == "HIGH":
            reasons.append(f"High financial risk detected due to liability, damages, or monetary claims ({', '.join(fin_matches[:2])}).")
        elif financial == "MEDIUM":
            reasons.append("Moderate financial exposure relating to penalties, default fees, or payment terms.")

        if compliance == "HIGH":
            reasons.append(f"Severe compliance or penal risks identified, involving potential legal violations or criminal matters ({', '.join(comp_matches[:2])}).")
        
        if legal == "HIGH":
            reasons.append(f"Significant legal liabilities present including active litigation risks like summonses, court orders, or ex-parte warnings ({', '.join(leg_matches[:2])}).")

        # Custom explanations based on document type
        if "FIR" in document_type:
            compliance = "HIGH"
            legal = "HIGH"
            urgency = max(urgency, 85)
            reasons.append("Police FIR detected. Active criminal investigation or complaint triggers immediate legal obligation.")
        elif "Notice" in document_type:
            urgency = max(urgency, 80)
            reasons.append("Formal Legal/Court Notice requires immediate attention to prevent ex-parte orders or defaults.")

        explanation = " ".join(reasons) if reasons else "The document contains standard legal commitments with no high-risk markers identified."

        return {
            "urgency_score": urgency,
            "financial_risk": financial,
            "compliance_risk": compliance,
            "legal_risk": legal,
            "explanation": explanation
        }
