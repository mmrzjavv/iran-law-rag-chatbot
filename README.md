# Iran Law RAG Chatbot

A **Persian legal AI chatbot** that answers questions about **Iranian laws** using **RAG (retrieval-augmented generation)**. It reads law PDFs, stores text chunks and embeddings in SQLite, retrieves the most relevant passages with a Persian embedding model, and asks an LLM through OpenRouter to answer in Farsi with citations. Built with Python and Streamlit.

![Chatbot answering a question about the commercial code](assets/app-sample.png)

## Screenshots

| Start page | Question with retrieved sources |
|------------|---------------------------------|
| ![Start page](docs/screenshots/01-home.png) | ![Question with retrieved sources](docs/screenshots/02-retrieval-without-api-key.png) |

The first screenshot is the app's start page. In the second, the question "تاجر کیست؟" (Who is a merchant?) was asked: retrieval found the related pages of the commercial code (قانون تجارت), but answer generation needs an `OPENROUTER_API_KEY`, which was not set in the environment used for the screenshot, so the app shows "no free model answered". The image at the top shows a complete answer from an earlier run with a key.

## What it does

- Loads six Iranian law PDFs.
- Splits the text into chunks and stores them with embeddings in `rag.sqlite`.
- Searches related passages with a Persian embedding model.
- Answers legal questions in Farsi with a free OpenRouter model, citing the law and page.
- Replies to greetings and small talk without searching the laws.

The chatbot explains the law, cites related articles and gives a short interpretation. It is not official legal advice.

## Laws included

- قانون مالیات های مستقیم (Direct Taxes Law)
- قانون اساسی جمهوری اسلامی ایران (Constitution)
- قانون بهبود مستمر محیط کسب و کار (Business Environment Improvement Law)
- قانون تامین اجتماعی (Social Security Law)
- قانون مدنی (Civil Code)
- قانون تجارت (Commercial Code)

## How it works

```mermaid
graph LR
    PDF[Law PDFs] --> Chunk[Split into chunks]
    Chunk --> Embed[Persian embeddings]
    Embed --> DB[(SQLite rag.sqlite)]
    Q[User question] --> Search[Semantic search]
    DB --> Search
    Search --> LLM[OpenRouter LLM]
    LLM --> A[Answer with citations]
```

## Project structure

```text
data/pdfs/          law PDF files
rag/documents.py    PDF reading, SQLite storage and search
rag/chatbot.py      OpenRouter models and answers
ui/app.py           Streamlit page
assets/             sample screenshot
docs/screenshots/   screenshots
requirements.txt
.env.example
```

## Setup

Use Python 3.12 and a virtual environment.

```bash
git clone https://github.com/mmrzjavv/iran-law-rag-chatbot.git
cd iran-law-rag-chatbot
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your OpenRouter API key in `.env`:

```text
OPENROUTER_API_KEY=your_openrouter_api_key
```

## Run

```bash
streamlit run ui/app.py
```

Open `http://localhost:8501`. On the first run the app builds `rag.sqlite` from the PDFs, which downloads the embedding model. Later runs reuse the database.

## Sample question

```text
تاجر کیست؟
```

## Models

- Embedding: `PartAI/Tooka-SBERT-V2-Small`
- Chat: free OpenRouter models, default `nvidia/nemotron-3-ultra-550b-a55b:free`. You can change the model from the sidebar.
