class LegalActionRoadmapAgent:
    def __init__(self):
        # Database of action roadmaps
        self.roadmaps = {
            "First Information Report (FIR)": [
                {
                    "stepNumber": 1,
                    "title": "Obtain FIR Copy",
                    "description": "Obtain a free copy of the FIR from the police station immediately under Section 154 CrPC, or download it from the state police portal.",
                    "timeline": "Immediate (within 24 hours)",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Identity proof of the complainant/accused"]
                },
                {
                    "stepNumber": 2,
                    "title": "Consult Legal Counsel",
                    "description": "Consult a criminal defense lawyer to review the sections applied (e.g. cognizable vs. non-cognizable) and assess risk of arrest.",
                    "timeline": "Within 1-3 days",
                    "estimatedCost": "₹3,000 - ₹10,000 (Consultation)",
                    "requiredDocuments": ["FIR Copy", "Any supporting evidence (chats, photos, documents)"]
                },
                {
                    "stepNumber": 3,
                    "title": "Apply for Bail (If needed)",
                    "description": "If the FIR lists non-bailable offences and you apprehend arrest, apply for Anticipatory Bail under Section 438 CrPC before the Sessions Court or High Court.",
                    "timeline": "Within 3-7 days",
                    "estimatedCost": "₹15,000 - ₹50,000 (Legal and Court fees)",
                    "requiredDocuments": ["FIR Copy", "Bail Application petition", "Affidavit of applicant"]
                },
                {
                    "stepNumber": 4,
                    "title": "File for Quashing (If malicious)",
                    "description": "If the FIR is prima facie false or politically motivated, file a petition under Section 482 CrPC in the High Court to quash the FIR.",
                    "timeline": "Within 15-30 days",
                    "estimatedCost": "₹30,000 - ₹1,00,000 (High Court advocate fees)",
                    "requiredDocuments": ["FIR Copy", "Quashing Petition", "Proof of false claims or alibi"]
                }
            ],
            "Court Notice": [
                {
                    "stepNumber": 1,
                    "title": "Confirm Summons & Hearing Date",
                    "description": "Verify the name of the court, the suit number, and the scheduled date of appearance specified on the summons.",
                    "timeline": "Immediate (within 48 hours)",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Court Notice copy"]
                },
                {
                    "stepNumber": 2,
                    "title": "Collect Relevant Records",
                    "description": "Gather all invoices, contracts, bank statements, and written communications (emails, WhatsApp threads) related to the dispute.",
                    "timeline": "Within 3-5 days",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["All transaction documents and communications"]
                },
                {
                    "stepNumber": 3,
                    "title": "Draft Written Statement (WS)",
                    "description": "Hire an advocate to prepare a formal Written Statement. You must answer each paragraph of the plaint/complaint specifically. General denials are not accepted.",
                    "timeline": "Within 10-25 days (Max 30 days statutory limit, extendable to 90 days)",
                    "estimatedCost": "₹10,000 - ₹25,000",
                    "requiredDocuments": ["Summons Copy", "Plaint Copy", "Written Statement draft"]
                },
                {
                    "stepNumber": 4,
                    "title": "File and Attend Hearing",
                    "description": "File the WS in the court registry and present your case at the hearing, either physically or through your legal representative, to avoid ex-parte decrees.",
                    "timeline": "On the hearing date specified",
                    "estimatedCost": "Nominal registry charges (₹500 - ₹2,000)",
                    "requiredDocuments": ["Filed Written Statement", "Vakalatnama (Lawyer authorization)", "Evidence affidavits"]
                }
            ],
            "Legal Notice": [
                {
                    "stepNumber": 1,
                    "title": "Assess Demands & Timeline",
                    "description": "Identify who sent the notice, the grounds of their claim, and the deadline for reply (usually 15 or 30 days).",
                    "timeline": "Immediate",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Legal Notice Copy"]
                },
                {
                    "stepNumber": 2,
                    "title": "Consult a Lawyer & Draft Reply",
                    "description": "Engage a lawyer to draft a formal legal reply disputing claims, offering counter-claims, or initiating settlement discussion.",
                    "timeline": "Within 7-15 days",
                    "estimatedCost": "₹2,000 - ₹7,000",
                    "requiredDocuments": ["Legal Notice", "Supporting documents contradicting claims"]
                },
                {
                    "stepNumber": 3,
                    "title": "Send Reply via Registered Post",
                    "description": "Send the signed legal reply to the sender's advocate via Registered Post AD or Speed Post, and retain the tracking slip.",
                    "timeline": "Before notice deadline",
                    "estimatedCost": "₹100 (Postage)",
                    "requiredDocuments": ["Signed Reply Notice", "Registered Post receipt"]
                }
            ],
            "Consumer Complaint": [
                {
                    "stepNumber": 1,
                    "title": "Send Pre-Litigation Notice",
                    "description": "Send a formal notice to the service provider/seller demanding refund, repair, or compensation. Give them 15 days to resolve.",
                    "timeline": "1-3 days",
                    "estimatedCost": "₹1,500 - ₹3,000",
                    "requiredDocuments": ["Tax invoice", "Warranty card", "Notice copy"]
                },
                {
                    "stepNumber": 2,
                    "title": "Compile Complaint Set",
                    "description": "If notice goes unanswered, write down a detailed chronological list of events, outlining the 'deficiency in service' or 'unfair trade practice'.",
                    "timeline": "Within 15 days after notice delivery",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Purchase receipts", "Photos of defect", "Notice delivery proof"]
                },
                {
                    "stepNumber": 3,
                    "title": "File Online via e-Daakhil",
                    "description": "Register on the e-Daakhil portal (edaakhil.nic.in) and upload your consumer complaint along with the statutory court fee.",
                    "timeline": "Within 2-5 days",
                    "estimatedCost": "₹100 - ₹2,000 (Depending on claim value; free for claims up to ₹5 Lakh)",
                    "requiredDocuments": ["Consumer Complaint Petition", "Affidavit", "Index of Documents"]
                }
            ],
            "RTI Application": [
                {
                    "stepNumber": 1,
                    "title": "Identify Public Authority",
                    "description": "Locate the public department holding the data and find the Public Information Officer (PIO) address.",
                    "timeline": "1 day",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["None"]
                },
                {
                    "stepNumber": 2,
                    "title": "Draft Precise Questions",
                    "description": "Write clear, specific questions seeking records, files, circulars, or logbooks. Avoid asking hypothetical questions or opinions.",
                    "timeline": "1-2 days",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["RTI Application template"]
                },
                {
                    "stepNumber": 3,
                    "title": "Submit RTI with Fee",
                    "description": "Submit the application to the PIO along with the standard fee of ₹10 (paid via Indian Postal Order, demand draft, or online payment).",
                    "timeline": "Immediate",
                    "estimatedCost": "₹10 (Fee) + ₹40 (Speed Post)",
                    "requiredDocuments": ["Signed RTI Application", "Postal Order / Receipt"]
                },
                {
                    "stepNumber": 4,
                    "title": "File First Appeal (If unanswered)",
                    "description": "If you don't receive a reply within 30 days, or are unsatisfied with the information, file a First Appeal to the First Appellate Authority (FAA).",
                    "timeline": "Within 30 days after the 30-day PIO deadline",
                    "estimatedCost": "Free (in most states)",
                    "requiredDocuments": ["First Appeal form", "Original RTI copy", "Speed Post receipt copy"]
                }
            ],
            "Agreement or Contract": [
                {
                    "stepNumber": 1,
                    "title": "Examine Dispute Clause",
                    "description": "Locate clauses relating to Default, Termination, Arbitration, and Governing Law to understand dispute procedures.",
                    "timeline": "1-2 days",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Signed contract"]
                },
                {
                    "stepNumber": 2,
                    "title": "Issue Dispute Notification",
                    "description": "Write a formal email or registered letter to the other party notifying them of the specific breach and requesting rectification within cure period (usually 15-30 days).",
                    "timeline": "Within 3 days of breach identification",
                    "estimatedCost": "Free",
                    "requiredDocuments": ["Dispute Notification letter", "Evidence of breach"]
                },
                {
                    "stepNumber": 3,
                    "title": "Initiate Mediation/Arbitration",
                    "description": "If the breach is not cured, invoke the arbitration clause by sending a Notice of Arbitration proposing the appointment of an arbitrator.",
                    "timeline": "Post cure-period expiry",
                    "estimatedCost": "₹20,000 - ₹50,000 (Initial filing/deposits)",
                    "requiredDocuments": ["Contract", "Breach notices", "Notice of Arbitration"]
                }
            ]
        }

    def generate_roadmap(self, document_type: str) -> list:
        # Find matching roadmap or use contract defaults
        kb_key = "Agreement or Contract"
        for key in self.roadmaps.keys():
            if key.lower() in document_type.lower() or document_type.lower() in key.lower():
                kb_key = key
                break
        return self.roadmaps[kb_key]
