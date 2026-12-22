from fastapi import FastAPI, UploadFile, File
import os, sqlite3, datetime
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv
from google import genai
from app.rag import add_document, search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="Enterprise AI Support Agent")

conn = sqlite3.connect("support.db", check_same_thread=False)
conn.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, question TEXT, answer TEXT, source TEXT, time TEXT)")
conn.execute("CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY, question TEXT, status TEXT, time TEXT)")
conn.commit()

def extract_text(filepath, filename):
    if filename.endswith(".pdf"):
        reader = PdfReader(filepath)
        return "".join([p.extract_text() or "" for p in reader.pages])
    elif filename.endswith(".docx"):
        doc = Document(filepath)
        return "\n".join([p.text for p in doc.paragraphs])
    elif filename.endswith(".txt"):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    return ""

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    filepath = f"uploads/{file.filename}"
    with open(filepath, "wb") as f:
        f.write(await file.read())
    text = extract_text(filepath, file.filename)
    chunks = add_document(file.filename, text)
    return {"message": f"{file.filename} uploaded successfully", "chunks": chunks}

@app.post("/ask")
async def ask_question(question: str):
    docs, metas = search(question)
    context = "\n".join(docs)
    source = metas[0]["source"] if metas else "No source"

    if not context.strip() or len(context) < 20:
        conn.execute("INSERT INTO tickets (question, status, time) VALUES (?,?,?)", (question, "OPEN - Human assistance needed", str(datetime.datetime.now())))
        conn.commit()
        return {"answer": "This question is not covered in our company policy. I have created a ticket for human support.", "source": source, "ticket_created": True}

    prompt = f"Answer using ONLY the company policy below. If the answer is NOT in the policy, reply with only: NOT_FOUND. Do not hallucinate.\nPolicy:\n{context}\n\nQuestion: {question}\nAnswer in clear professional English:"
    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    answer = response.text

    if "NOT_FOUND" in answer:
        conn.execute("INSERT INTO tickets (question, status, time) VALUES (?,?,?)", (question, "OPEN - Human assistance needed", str(datetime.datetime.now())))
        conn.commit()
        return {"answer": "This question is not covered in our company policy. I have created a ticket for human support.", "source": source, "ticket_created": True}

    conn.execute("INSERT INTO history (question, answer, source, time) VALUES (?,?,?,?)", (question, answer, source, str(datetime.datetime.now())))
    conn.commit()
    return {"answer": answer, "source": source, "ticket_created": False}

@app.get("/history")
def get_history():
    rows = conn.execute("SELECT question, answer, source FROM history").fetchall()
    return [{"question": r[0], "answer": r[1], "source": r[2]} for r in rows]

@app.get("/tickets")
def get_tickets():
    rows = conn.execute("SELECT id, question, status FROM tickets").fetchall()
    return [{"id": r[0], "question": r[1], "status": r[2]} for r in rows]

@app.get("/")
def home():
    return {"message": "Enterprise AI Support Agent is running!"}