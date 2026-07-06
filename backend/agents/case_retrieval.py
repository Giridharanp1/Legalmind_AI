import chromadb
from sentence_transformers import SentenceTransformer
from backend.config.settings import DB_PATH, EMBEDDING_MODEL_NAME

class SimilarCaseRetrievalAgent:
    def __init__(self):
        print("Initializing Similar Case Retrieval Agent...")
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        self.client = chromadb.PersistentClient(path=DB_PATH)
        self.collection = self.client.get_or_create_collection(name="precedents")
        
        # Populate pre-loaded database if empty
        if self.collection.count() == 0:
            self._seed_precedents()

    def _seed_precedents(self):
        print("Seeding precedents database with landmark judgments...")
        precedents = [
            {
                "id": "case_001",
                "text": "Consumer court penalizes e-commerce firm for delivering defective mobile phone. Services deficient under Consumer Protection Act.",
                "metadata": {
                    "case_name": "Karthik vs. Amazon Retail India",
                    "court_decision": "District Consumer Commission ordered full refund and litigation costs.",
                    "outcome": "Complaint allowed, refund directed.",
                    "compensation_amount": "₹15,000 refund + ₹5,000 compensation"
                }
            },
            {
                "id": "case_002",
                "text": "First Information Report (FIR) quashed by High Court under Section 482 of CrPC since dispute was purely civil in nature (commercial contract breach) and criminal elements were maliciously added.",
                "metadata": {
                    "case_name": "State of Haryana vs. Bhajan Lal",
                    "court_decision": "High Court quashed the FIR as it was malicious pre-litigation coercion.",
                    "outcome": "FIR quashed, petition allowed.",
                    "compensation_amount": "N/A"
                }
            },
            {
                "id": "case_003",
                "text": "Landlord-tenant dispute notice. Tenant fails to pay rent. Civil court rules in favor of landlord, directing immediate eviction and clearing of rental dues.",
                "metadata": {
                    "case_name": "Ramanujam vs. Gupta Realties",
                    "court_decision": "Possession decreed to landlord, arrears to be paid with 9% interest.",
                    "outcome": "Decreed in favor of plaintiff.",
                    "compensation_amount": "₹1,20,000 arrears"
                }
            },
            {
                "id": "case_004",
                "text": "RTI application seeking examination records. Public Information Officer (PIO) penalized under RTI Act 2005 for delay exceeding 30 days without reasonable explanation.",
                "metadata": {
                    "case_name": "State of UP vs. Board of Secondary Education",
                    "court_decision": "Central Information Commission imposed fine of ₹250 per day on PIO.",
                    "outcome": "Information ordered to be released, PIO penalized.",
                    "compensation_amount": "₹25,000 penalty on PIO"
                }
            },
            {
                "id": "case_005",
                "text": "Arbitration award disputes. Force Majeure clause invoked due to pandemic lockdowns. Court holds lock-downs qualify as act of God, suspending performance timelines.",
                "metadata": {
                    "case_name": "National Highways Authority vs. L&T Projects",
                    "court_decision": "Arbitration award upheld, extension of contract period approved.",
                    "outcome": "Force Majeure request approved.",
                    "compensation_amount": "N/A"
                }
            }
        ]

        ids = [p["id"] for p in precedents]
        documents = [p["text"] for p in precedents]
        metadatas = [p["metadata"] for p in precedents]
        embeddings = self.embedding_model.encode(documents, normalize_embeddings=True).tolist()

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )
        print(f"Successfully seeded {len(precedents)} landmark precedents.")

    def search_precedents(self, query_text: str, top_k: int = 2) -> list:
        """
        Retrieves matching precedents from ChromaDB and returns structured fields.
        """
        query_embedding = self.embedding_model.encode(query_text, normalize_embeddings=True).tolist()
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        output = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]

        for doc, meta in zip(docs, metas):
            if meta is None:
                meta = {}
            output.append({
                "case_name": meta.get("case_name", "Unknown Case"),
                "summary": doc,
                "court_decision": meta.get("court_decision", "Decision details pending"),
                "outcome": meta.get("outcome", "Pending Outcome"),
                "compensation_amount": meta.get("compensation_amount", "N/A")
            })
            
        return output
