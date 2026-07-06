class RightsRemediesAgent:
    def __init__(self):
        # Database of rights and remedies based on document types
        self.knowledge_base = {
            "First Information Report (FIR)": {
                "rights": [
                    "Right to receive a free copy of the registered FIR immediately (Section 154 CrPC).",
                    "Right to legal representation and to consult a lawyer of choice.",
                    "Right to apply for anticipatory bail if apprehension of arrest exists (Section 438 CrPC).",
                    "Right to know the grounds of arrest if detained (Article 22(1) Constitution)."
                ],
                "remedies": [
                    "File for quashing of FIR in the High Court if falsely implicated (Section 482 CrPC).",
                    "Move an application for regular or anticipatory bail before the Sessions Court or High Court.",
                    "Submit a representation to the Superintendent of Police (SP) for fair investigation."
                ],
                "appeal_options": [
                    "Appeal against rejection of bail to the High Court.",
                    "File a writ petition in the High Court or Supreme Court for infringement of rights."
                ],
                "authorities": [
                    "Superintendent of Police (SP) / Commissioner of Police",
                    "Judicial Magistrate of First Class (JMFC)",
                    "High Court of the respective state"
                ]
            },
            "Court Notice": {
                "rights": [
                    "Right to be heard before any adverse or ex-parte order is passed (Audi Alteram Partem).",
                    "Right to receive copies of the petition/suit filed against you.",
                    "Right to file a written statement or reply within the statutory timeline (usually 30 days)."
                ],
                "remedies": [
                    "File a formal Written Statement responding to all allegations point-by-point.",
                    "Apply for condonation of delay if you failed to appear within the timeline due to valid reasons.",
                    "File an application under Order 7 Rule 11 CPC for rejection of the plaint if it lacks a cause of action."
                ],
                "appeal_options": [
                    "Appeal against interim injunction orders under Order 43 Rule 1 CPC.",
                    "File a Revision Petition or Review Petition before the same court if errors are apparent."
                ],
                "authorities": [
                    "The Presiding Judge of the respective Civil/Criminal Court",
                    "District and Sessions Judge",
                    "High Court"
                ]
            },
            "Legal Notice": {
                "rights": [
                    "Right to reply and dispute the claims made in the notice.",
                    "Right to propose an out-of-court settlement or mediation.",
                    "Right to demand backing evidence for the claims asserted."
                ],
                "remedies": [
                    "Draft and send a comprehensive legal reply through a registered advocate.",
                    "Initiate mediation or negotiations to settle the dispute amicably.",
                    "Prepare documents to defend yourself in case the sending party initiates a lawsuit."
                ],
                "appeal_options": [
                    "No direct appeal options exist as a Legal Notice is a pre-litigation step. You can reply or file a counter-notice."
                ],
                "authorities": [
                    "Legal Services Authority (for free legal aid or pre-litigation mediation)",
                    "Mediation Centers"
                ]
            },
            "Consumer Complaint": {
                "rights": [
                    "Right to safety against hazardous goods and services.",
                    "Right to be informed about the quality, quantity, potency, and price of goods.",
                    "Right to choose from a variety of goods and services.",
                    "Right to seek redressal against unfair trade practices or exploitation."
                ],
                "remedies": [
                    "Claim refund of the price paid for defective goods/deficient services.",
                    "Claim replacement of defective items.",
                    "Demand compensation for financial loss, mental agony, and litigation costs."
                ],
                "appeal_options": [
                    "Appeal to the State Consumer Disputes Redressal Commission if dissatisfied with the District Commission's order (within 45 days).",
                    "Appeal to the National Commission (NCDRC) against State Commission orders."
                ],
                "authorities": [
                    "District Consumer Disputes Redressal Commission",
                    "National Consumer Helpline (NCH)",
                    "State Consumer Disputes Redressal Commission"
                ]
            },
            "RTI Application": {
                "rights": [
                    "Right to seek information held by any public authority (RTI Act 2005).",
                    "Right to receive information within 30 days (or 48 hours if it concerns life and liberty).",
                    "Right to inspect works, documents, and records of public offices."
                ],
                "remedies": [
                    "Submit First Appeal if information is denied, incomplete, or delayed.",
                    "Submit Second Appeal if First Appeal is rejected or unsatisfied.",
                    "Seek penalties and disciplinary action against the Public Information Officer (PIO) for willful default."
                ],
                "appeal_options": [
                    "First Appeal to the First Appellate Authority (FAA) within 30 days of receiving the PIO's reply or expiry of timeline.",
                    "Second Appeal to the Central Information Commission (CIC) or State Information Commission (SIC) within 90 days."
                ],
                "authorities": [
                    "Public Information Officer (PIO) / Assistant PIO",
                    "First Appellate Authority (FAA)",
                    "Central or State Information Commission (CIC/SIC)"
                ]
            },
            "Agreement or Contract": {
                "rights": [
                    "Right to performance of contract covenants by the other party.",
                    "Right to terminate the contract in case of material breach.",
                    "Right to confidentiality and intellectual property protections as covenanted."
                ],
                "remedies": [
                    "Sue for damages or compensation for breach of contract.",
                    "Seek Specific Performance to compel the defaulting party to perform their obligations.",
                    "Seek injunction to prevent breach of non-compete or confidentiality terms."
                ],
                "appeal_options": [
                    "Initiate Dispute Resolution / Arbitration as per the dispute clause.",
                    "File a civil appeal against court orders in civil courts."
                ],
                "authorities": [
                    "Arbitrator / Arbitral Tribunal",
                    "Civil Courts / Commercial Courts",
                    "Mediation Centers"
                ]
            }
        }

    def determine_rights_remedies(self, document_type: str, text: str) -> dict:
        """
        Extracts rights, remedies, appeals, and competent authorities.
        """
        # Find matching doc type or use standard/agreement default
        kb_key = "Agreement or Contract"
        for key in self.knowledge_base.keys():
            if key.lower() in document_type.lower() or document_type.lower() in key.lower():
                kb_key = key
                break
                
        details = self.knowledge_base[kb_key]
        
        return {
            "rights": details["rights"],
            "remedies": details["remedies"],
            "appeal_options": details["appeal_options"],
            "authorities": details["authorities"]
        }
