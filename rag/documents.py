import json
import sqlite3
from pathlib import Path

import pymupdf
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

BASE_DIR = Path(__file__).resolve().parents[1]
PDF_DIR = BASE_DIR / "data" / "pdfs"
DB_PATH = BASE_DIR / "rag.sqlite"

TITLES = {
    "tax-law.pdf": "قانون مالیات های مستقیم",
    "constitution.pdf": "قانون اساسی جمهوری اسلامی ایران",
    "business-environment.pdf": "قانون بهبود مستمر محیط کسب و کار",
    "social-security.pdf": "قانون تامین اجتماعی",
    "civil-law.pdf": "قانون مدنی",
    "commercial-law.pdf": "قانون تجارت",
}

model = HuggingFaceEmbeddings(model_name="PartAI/Tooka-SBERT-V2-Small")


def prepare_database():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, text TEXT, title TEXT, page INTEGER, embedding TEXT)"
    )
    count = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if count > 0:
        conn.close()
        return

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)

    for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
        pdf = pymupdf.open(pdf_path)
        title = TITLES.get(pdf_path.name, pdf_path.name)
        page_number = 1
        for page in pdf:
            text = page.get_text("text")
            lines = []
            for line in text.splitlines():
                if "qavanin.ir" in line:
                    continue
                if "نسخه چاپی" in line:
                    continue
                if "معاونت حقوقی" in line:
                    continue
                lines.append(line)
            text = "\n".join(lines).strip()
            if len(text) > 40:
                chunks = splitter.split_text(text)
                vectors = model.embed_documents(["متن: " + chunk for chunk in chunks])
                for chunk, vector in zip(chunks, vectors):
                    conn.execute(
                        "INSERT INTO chunks (text, title, page, embedding) VALUES (?, ?, ?, ?)",
                        (chunk, title, page_number, json.dumps(vector)),
                    )
            page_number = page_number + 1
        pdf.close()

    conn.commit()
    conn.close()


def search(question):
    question_vector = model.embed_query("سوال: " + question)
    words = question.replace("؟", " ").replace("?", " ").split()
    skip_words = ["قانون", "توضیح", "بده", "چیست", "چطور", "برای", "رو", "را"]

    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT text, title, page, embedding FROM chunks").fetchall()
    conn.close()

    results = []
    for text, title, page, embedding in rows:
        vector = json.loads(embedding)
        score = 0
        for i in range(len(question_vector)):
            score = score + question_vector[i] * vector[i]
        for word in words:
            if len(word) > 2 and word not in skip_words and word in text:
                score = score + 2
        if "مدنی" in question and "مدنی" in title:
            score = score + 8
        if "تجارت" in question and "تجارت" in title:
            score = score + 8
        if "اساسی" in question and "اساسی" in title:
            score = score + 8
        if "مالیات" in question and "مالیات" in title:
            score = score + 8
        if "تامین" in question and "تامین" in title:
            score = score + 8
        if "کسب" in question and "کسب" in title:
            score = score + 8
        if "ماده" in text:
            score = score + 3
        results.append([score, text, title, page])

    results.sort(reverse=True)

    top_results = []
    for item in results[:8]:
        top_results.append({"text": item[1], "title": item[2], "page": item[3]})
    return top_results
