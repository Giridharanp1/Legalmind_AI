import sys
import os

# Add parent directory to path to import backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.agents.doc_intelligence import DocumentIntelligenceAgent

def test_summary():
    agent = DocumentIntelligenceAgent()
    uploads_dir = "backend/data/uploads"
    files = os.listdir(uploads_dir)
    if not files:
        print("No files found in uploads directory.")
        return
    
    # Try the first PDF file
    pdf_files = [f for f in files if f.lower().endswith('.pdf')]
    if not pdf_files:
        print("No PDF files found.")
        return
        
    target_file = os.path.join(uploads_dir, pdf_files[0])
    print(f"Testing document: {target_file}")
    
    results = agent.analyze_document(target_file)
    print("\n--- DETECTED DOCUMENT TYPE ---")
    print(results["document_type"])
    
    print("\n--- METADATA ---")
    print("Parties:", results["parties"])
    print("Dates:", results["dates"])
    print("Deadlines:", results["deadlines"])
    
    print("\n--- GENERATED SUMMARY ---")
    print(results["summary"])

if __name__ == "__main__":
    test_summary()
