import re

def clean_text(text):
    """
    Cleans text by collapsing multiple whitespace characters into single spaces.
    """
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def chunk_text(text, chunk_size=500, overlap=100):
    """
    Splits text into chunks of specified size with an overlap (character-based).
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks
