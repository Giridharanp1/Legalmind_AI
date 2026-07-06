import os
import torch
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM

from backend.config.settings import RAG_MODEL_NAME, RAG_TEMPERATURE, RAG_MAX_NEW_TOKENS
from backend.utils.text_utils import chunk_text

class RAGAgent:
    def __init__(self, embedder_name="all-MiniLM-L6-v2"):
        print("Initializing RAG Agent...")
        self.embedder = SentenceTransformer(embedder_name)
        self.model_name = RAG_MODEL_NAME
        
        print(f"Loading LLM {self.model_name}...")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading RAG LLM on device: {self.device}")
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None
        )
        if self.device == "cpu":
            self.model = self.model.to(self.device)
            
        self.chunks = []
        self.index = None
        print("RAG Agent Ready")

    def build_index(self, document_text):
        """
        Chunks the document text, embeds it, and builds a FAISS index.
        """
        self.chunks = chunk_text(document_text, chunk_size=500, overlap=100)
        print(f"RAG: Split text into {len(self.chunks)} chunks.")
        
        embeddings = self.embedder.encode(
            self.chunks,
            convert_to_numpy=True,
            show_progress_bar=False
        )
        
        embeddings = embeddings.astype("float32")
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        print("RAG: FAISS Index updated.")

    def retrieve_context(self, question, top_k=3):
        if self.index is None or not self.chunks:
            return None
            
        query_embedding = self.embedder.encode(
            [question],
            convert_to_numpy=True
        ).astype("float32")
        
        distances, indices = self.index.search(query_embedding, top_k)
        best_distance = distances[0][0]
        
        # L2 Distance Threshold check
        if best_distance > 1.5:
            return None
            
        context = []
        for idx in indices[0]:
            if idx < len(self.chunks):
                context.append(self.chunks[idx])
                
        return "\n".join(context)

    def answer_question(self, question):
        context = self.retrieve_context(question)
        if context is None:
            return "The answer is not available in the uploaded document."
            
        prompt = f"""You are a document assistant.

Answer ONLY from the provided context.

If the answer is not present in the context say:
"The answer is not available in the uploaded document."

Context:
{context}

Question:
{question}

Answer:"""

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=RAG_MAX_NEW_TOKENS,
                temperature=RAG_TEMPERATURE,
                do_sample=True
            )
            
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        if "Answer:" in response:
            response = response.split("Answer:")[-1].strip()
            
        return response
