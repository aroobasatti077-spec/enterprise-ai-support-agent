import chromadb
from sentence_transformers import SentenceTransformer

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("support_docs")
model = SentenceTransformer('all-MiniLM-L6-v2')

def chunk_text(text, chunk_size=500):
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i+chunk_size])
    return chunks

def add_document(filename, text):
    chunks = chunk_text(text)
    embeddings = model.encode(chunks).tolist()
    ids = [f"{filename}_{i}" for i in range(len(chunks))]
    collection.add(ids=ids, documents=chunks, embeddings=embeddings, metadatas=[{"source": filename}]*len(chunks))
    return len(chunks)

def search(query, n=3):
    q_emb = model.encode([query]).tolist()
    results = collection.query(query_embeddings=q_emb, n_results=n)
    return results['documents'][0], results['metadatas'][0]