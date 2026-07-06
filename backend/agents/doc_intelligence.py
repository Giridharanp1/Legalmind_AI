import re
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
from backend.config.settings import CLASSIFIER_MODEL_NAME, GENERATIVE_MODEL_NAME, CLASSIFICATION_THRESHOLD
from backend.utils.ocr_utils import extract_text

class DocumentIntelligenceAgent:
    def __init__(self):
        print("Initializing Document Intelligence Agent...")
        # Initialize zero-shot classifier for document classification
        self.classifier = pipeline(
            "zero-shot-classification",
            model=CLASSIFIER_MODEL_NAME
        )
        # Initialize generative model for summarization and metadata extraction
        self.tokenizer = AutoTokenizer.from_pretrained(GENERATIVE_MODEL_NAME)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(GENERATIVE_MODEL_NAME)

        self.doc_types = [
            "First Information Report (FIR)",
            "Court Notice",
            "Legal Notice",
            "Consumer Complaint",
            "RTI Application",
            "Agreement or Contract"
        ]

        self.doc_keywords = {
            "First Information Report (FIR)": ["fir", "police station", "ipc", "criminal", "crpc", "accused", "complainant"],
            "Court Notice": ["summons", "court of", "judge", "suit number", "plaintiff", "defendant", "appearance date"],
            "Legal Notice": ["under instructions", "legal notice", "hereby call upon", "notice receiver", "remedy", "notice period"],
            "Consumer Complaint": ["consumer forum", "deficiency of service", "unfair trade", "compensation", "goods purchased", "refund"],
            "RTI Application": ["right to information", "rti act", "public information officer", "pio", "information sought", "application fee"],
            "Agreement or Contract": ["contract", "agreement", "lease", "covenants", "termination", "indemnification", "confidentiality"]
        }

    def detect_document_type(self, text: str) -> str:
        """
        Uses keyword rules first, then zero-shot classifier as fallback.
        """
        lower_text = text.lower()
        for doc_type, keywords in self.doc_keywords.items():
            if any(keyword in lower_text for keyword in keywords):
                return doc_type

        # Model Fallback
        snippet = text[:1500]  # Feed a snippet for speed and efficiency
        result = self.classifier(snippet, self.doc_types, multi_label=False)
        best_label = result["labels"][0]
        best_score = float(result["scores"][0])
        
        if best_score < CLASSIFICATION_THRESHOLD:
            return "Unknown Legal Document"
        return best_label

    def generate_summary(self, text: str, doc_type: str) -> str:
        """
        Generates a highly accurate, citizen-friendly summary of the legal text using a multi-chunk consolidation approach.
        """
        if not text or len(text.strip()) == 0:
            return "No text available to summarize."

        # Preprocess text to clean up unnecessary whitespaces
        cleaned_text = re.sub(r"\s+", " ", text).strip()

        # 1. Chunk the text into segments of ~1200 characters with 200 characters overlap
        # 1200 characters corresponds roughly to 250-300 tokens, fitting safely within context window
        chunk_size = 1200
        overlap = 200
        chunks = []
        start = 0
        while start < len(cleaned_text):
            end = start + chunk_size
            chunks.append(cleaned_text[start:end])
            start += chunk_size - overlap
            if start >= len(cleaned_text) - overlap:
                break

        if not chunks:
            chunks = [cleaned_text]

        # 2. Select chunks: first chunk, last chunk, and high-relevance middle chunks
        selected_chunks = []
        
        # Always select first chunk (usually contains names, court, title)
        selected_chunks.append(chunks[0])
        
        # Select important middle chunks based on legal keyword density
        if len(chunks) > 1:
            middle_chunks = chunks[1:-1]
            if middle_chunks:
                legal_keywords = [
                    "ipc", "section", "act", "claim", "compensation", "default", "breach", 
                    "violated", "direct", "hereby", "hearing", "appear", "payment", "rupees", 
                    "accused", "complainant", "defendant", "plaintiff", "summon", "fail"
                ]
                
                # Score all middle chunks
                scored_chunks = []
                for chunk in middle_chunks:
                    score = sum(chunk.lower().count(keyword) for keyword in legal_keywords)
                    scored_chunks.append((score, chunk))
                
                # Filter to only chunks with score >= 1 and sort by score descending
                relevant_chunks = [item for item in scored_chunks if item[0] >= 1]
                relevant_chunks.sort(key=lambda x: x[0], reverse=True)
                
                # Select top 4 most relevant middle chunks to avoid context bloat while preserving info
                top_middle = [item[1] for item in relevant_chunks[:4]]
                
                # To maintain linear flow, sort selected middle chunks by their original order in middle_chunks
                top_middle_ordered = [c for c in middle_chunks if c in top_middle]
                
                for c in top_middle_ordered:
                    if c not in selected_chunks:
                        selected_chunks.append(c)
            
            # Append last chunk (contains prayers, hearing dates, signatures)
            if chunks[-1] not in selected_chunks:
                selected_chunks.append(chunks[-1])

        # 3. Generate summaries for the selected chunks
        chunk_summaries = []
        for i, chunk in enumerate(selected_chunks):
            # Prompt format optimized for FLAN-T5 (instruction-first prefix)
            chunk_prompt = (
                f"Summarize this section of a legal document ({doc_type}) briefly, highlighting the key facts: "
                f"{chunk.strip()}"
            )
            # Tokenize and strictly truncate to 400 tokens to leave space for generation & instructions
            inputs = self.tokenizer(chunk_prompt, return_tensors="pt", truncation=True, max_length=400)
            
            # Use beam search, no_repeat_ngram_size, and early stopping for optimal coherence
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=80,
                num_beams=4,
                no_repeat_ngram_size=3,
                early_stopping=True
            )
            summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            if summary and len(summary.strip()) > 0:
                chunk_summaries.append(summary.strip())

        if not chunk_summaries:
            return "Unable to parse legal text sections for a summary."

        # 4. Consolidate summaries into final plain-language guidance
        combined_text = "\n- ".join(chunk_summaries)
        
        # Limit combined text to fit within consolidation context size
        consolidation_prompt = (
            f"Review these notes about a {doc_type} and draft a clear, plain-language summary for a citizen. "
            f"Explain exactly what the document is, who the parties are, the main dispute or terms, and what action is required from the reader:\n\n"
            f"- {combined_text}"
        )

        inputs = self.tokenizer(consolidation_prompt, return_tensors="pt", truncation=True, max_length=450)
        
        # Consolidate with high quality generation settings
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=180,
            num_beams=4,
            no_repeat_ngram_size=3,
            early_stopping=True
        )
        final_summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        return final_summary.strip()

    def extract_metadata(self, text: str):
        """
        Extracts key variables: parties, dates, deadlines, case numbers, authorities, sections.
        """
        lower_text = text.lower()
        
        # Simple rule-based regex extraction
        parties = []
        # Find potential names or party phrases
        parties_matches = re.findall(r"(?:between|contractor|employer|complainant|accused|plaintiff|defendant|petitioner|respondent)\s*:?\s*([A-Z][a-zA-Z\s]{3,30})", text)
        for match in parties_matches:
            match_clean = match.strip().split("\n")[0]
            if len(match_clean) > 2 and match_clean not in parties:
                parties.append(match_clean)
        
        # Case Numbers
        case_numbers = re.findall(r"(?:suit|case|petition|fir|complaint)\s*(?:no|number|num)\.?\s*:?\s*([a-zA-Z0-9\/\-\s]{3,20})", text, re.IGNORECASE)
        case_numbers = [c.strip() for c in case_numbers if c.strip()]
        
        # Authorities
        authorities = re.findall(r"(?:police station|court of|public information officer|before the|tribunal|forum)\s*:?\s*([A-Z][a-zA-Z\s]{3,40})", text, re.IGNORECASE)
        authorities = [a.strip() for a in authorities if a.strip()]

        # Legal Sections/Acts
        sections = re.findall(r"(?:section|sec\.)\s*(\d+[A-Za-z]?\s*(?:of\s*(?:the\s*)?[A-Z][A-Za-z\s]+(Code|Act)?)?)", text, re.IGNORECASE)
        sections_clean = [s[0].strip() for s in sections if len(s[0].strip()) > 1]
        
        # Dates (dd/mm/yyyy or Month dd, yyyy or yyyy-mm-dd)
        date_patterns = [
            r"\b\d{1,2}[-/\s]\d{1,2}[-/\s]\d{4}\b",
            r"\b\d{4}[-/\s]\d{1,2}[-/\s]\d{1,2}\b",
            r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b"
        ]
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                if m.strip() not in dates:
                    dates.append(m.strip())

        # Extract deadlines from typical legal duration notifications
        deadlines = []
        deadline_phrases = re.findall(r"(\d+\s*(?:days|weeks|months)\s*(?:from|within|of|notice period|reply|prior))", text, re.IGNORECASE)
        for ph in deadline_phrases:
            if ph.strip() not in deadlines:
                deadlines.append(ph.strip())

        return {
            "parties": list(set(parties))[:4],
            "case_numbers": list(set(case_numbers))[:3],
            "authorities": list(set(authorities))[:3],
            "sections": list(set(sections_clean))[:6],
            "dates": list(set(dates))[:6],
            "deadlines": list(set(deadlines))[:4]
        }

    def analyze_document(self, file_path: str):
        raw_text = extract_text(file_path)
        doc_type = self.detect_document_type(raw_text)
        summary = self.generate_summary(raw_text, doc_type)
        metadata = self.extract_metadata(raw_text)
        
        return {
            "document_type": doc_type,
            "summary": summary,
            "text": raw_text,
            "parties": metadata["parties"],
            "dates": metadata["dates"],
            "deadlines": metadata["deadlines"],
            "case_numbers": metadata["case_numbers"],
            "authorities": metadata["authorities"],
            "sections": metadata["sections"]
        }
