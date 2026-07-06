import os
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from backend.config.settings import DRAFTS_DIR

class DraftGeneratorAgent:
    def __init__(self):
        pass

    def get_template(self, draft_type: str, data: dict) -> str:
        """
        Generates draft text based on type and input variables.
        """
        user_name = data.get("user_name", "[Your Name]")
        user_address = data.get("user_address", "[Your Address]")
        recipient_name = data.get("recipient_name", "[Recipient Name/Office]")
        recipient_address = data.get("recipient_address", "[Recipient Address]")
        subject = data.get("subject", "[Subject of Legal Action]")
        details = data.get("details", "[Details / Facts of the matter]")
        date_str = data.get("date", "[Current Date]")

        if "rti" in draft_type.lower():
            return f"""Date: {date_str}

To,
The Public Information Officer (PIO)
{recipient_name}
{recipient_address}

Subject: Request for Information under Right to Information Act, 2005

1. Full Name of the Applicant: {user_name}
2. Address for Correspondence: {user_address}
3. Particulars of Information Sought:
   {details}
4. I state that the information sought does not fall within the restrictions contained in Section 8 of the RTI Act, 2005 and to the best of my knowledge it pertains to your office.
5. A fee of Rs. 10/- has been enclosed via Postal Order / Payment Slip.

Yours faithfully,


({user_name})
Applicant"""

        elif "consumer" in draft_type.lower():
            return f"""BEFORE THE DISTRICT CONSUMER DISPUTES REDRESSAL COMMISSION
Date: {date_str}

In the matter of:
{user_name}, residing at: {user_address}   ... COMPLAINANT

VERSUS

{recipient_name}, located at: {recipient_address}   ... RESPONDENT

SUBJECT: Complaint under Section 35 of the Consumer Protection Act, 2019 for Deficiency of Service

Most Respectfully Showeth:
1. That the Complainant purchased goods/services from the Respondent on {date_str}.
2. That the Respondent failed to provide merchantable quality / proper services. Details are as follows:
   {details}
3. That a pre-litigation notice was served to the Respondent but they failed to redress the grievance.
4. Hence, the Complainant prays for:
   a) Full refund of the purchase amount.
   b) Compensation of Rs. 25,000/- for mental harassment and litigation costs.
   c) Any other relief this Commission deems fit.

COMPLAINANT


({user_name})"""

        elif "notice reply" in draft_type.lower() or "reply" in draft_type.lower():
            return f"""Date: {date_str}

To,
{recipient_name}
{recipient_address}

RE: Reply to Legal Notice dated {date_str} sent on behalf of your client

Sir/Madam,
Under instructions from my client, {user_name}, residing at {user_address}, I hereby reply to your legal notice as under:
1. That the allegations, statements, and demands set forth in your notice are false, frivolous, and categorically denied.
2. The true facts of the matter are as follows:
   {details}
3. My client is under no obligation to pay the demanded sums or perform any acts requested. If your client initiates legal action, my client will contest it at your client's sole risk and cost.

Sincerely,


Advocate on behalf of {user_name}"""

        elif "grievance" in draft_type.lower():
            return f"""Date: {date_str}

To,
The Grievance Officer,
{recipient_name}
{recipient_address}

Subject: Grievance Redressal Request Regarding {subject}

Respected Sir/Madam,
I, {user_name}, residing at {user_address}, am writing to draw your attention to a grievance that has been pending resolution:
{details}

I request you to kindly investigate this matter and provide a resolution at the earliest.

Thanking you,


({user_name})"""

        else:  # Affidavit default
            return f"""BEFORE THE COMPETENT AUTHORITY / NOTARY PUBLIC
Date: {date_str}

AFFIDAVIT

I, {user_name}, residing at {user_address}, do hereby solemnly affirm and declare on oath as under:
1. That I am the deponent in this matter and fully conversant with the facts.
2. That the statements made herein below are true to my personal knowledge:
   {details}
3. That no part of this affidavit is false and nothing material has been concealed therefrom.

DEPONENT


Verification:
Verified at {user_address} on this {date_str} that the contents of the above affidavit are true and correct.

DEPONENT"""

    def generate_docx(self, draft_type: str, data: dict, filename: str) -> str:
        doc = Document()
        title = draft_type.upper().replace("_", " ")
        doc.add_heading(title, level=1)
        
        content = self.get_template(draft_type, data)
        for line in content.split("\n"):
            doc.add_paragraph(line)
            
        file_path = os.path.join(DRAFTS_DIR, f"{filename}.docx")
        doc.save(file_path)
        return file_path

    def generate_pdf(self, draft_type: str, data: dict, filename: str) -> str:
        file_path = os.path.join(DRAFTS_DIR, f"{filename}.pdf")
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        
        styles = getSampleStyleSheet()
        normal_style = styles["Normal"]
        
        # Adjusting line spacing and styling for legal look
        custom_style = ParagraphStyle(
            name="LegalStyle",
            parent=normal_style,
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor="black"
        )
        
        story = []
        
        title_style = ParagraphStyle(
            name="TitleStyle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            alignment=1,  # Center alignment
            spaceAfter=15
        )
        
        story.append(Paragraph(draft_type.upper().replace("_", " "), title_style))
        story.append(Spacer(1, 10))
        
        content = self.get_template(draft_type, data)
        for line in content.split("\n"):
            # Preserve spacing in PDF
            clean_line = line.replace(" ", "&nbsp;").replace("\t", "&nbsp;&nbsp;&nbsp;&nbsp;")
            if not clean_line.strip():
                story.append(Spacer(1, 8))
            else:
                story.append(Paragraph(clean_line, custom_style))
                
        doc.build(story)
        return file_path

    def generate_drafts(self, draft_type: str, data: dict, base_filename: str) -> dict[str, str]:
        """
        Generates both docx and pdf files.
        """
        docx_path = self.generate_docx(draft_type, data, base_filename)
        pdf_path = self.generate_pdf(draft_type, data, base_filename)
        
        return {
            "docx": docx_path,
            "pdf": pdf_path
        }
