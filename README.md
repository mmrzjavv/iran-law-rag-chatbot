# Iran Law RAG Chatbot

A Persian legal chatbot for Iranian laws. It reads the attached law PDFs, stores them in SQLite, and answers questions with explanation, citation, and a short interpretation.

![App sample](assets/app-sample.png)

## What it does

- Loads six Iranian law PDFs
- Splits the text and saves it in `rag.sqlite`
- Searches related pages with a Persian embedding model
- Answers legal questions in Farsi with a free OpenRouter model
- Replies to greetings and small talk without searching the laws

The chatbot is built to explain the law, cite the related articles, interpret them, and give a short closing opinion. Greetings and ordinary chat are answered without searching the PDFs. It is not official legal advice.

## Laws in this project

- قانون مالیات های مستقیم
- قانون اساسی جمهوری اسلامی ایران
- قانون بهبود مستمر محیط کسب و کار
- قانون تامین اجتماعی
- قانون مدنی
- قانون تجارت

## Project files

```
data/pdfs/          law PDF files
rag/documents.py    PDF reading, SQLite, and search
rag/chatbot.py      free OpenRouter models and answers
ui/app.py           Streamlit page
assets/app-sample.png
requirements.txt
.env.example
```

## Setup

Use Python 3.12 and a virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put your OpenRouter API key in `.env`:

```
OPENROUTER_API_KEY=your_openrouter_api_key
```

## Run

```bash
source .venv/bin/activate
streamlit run ui/app.py
```

Open `http://localhost:8501`.

On the first run the app builds `rag.sqlite` from the PDFs. Later runs reuse that database.

## Sample question

```
تاجر کیست؟
```

The screenshot above shows this question and the chatbot answer from قانون تجارت.

## Models

- Embedding: `PartAI/Tooka-SBERT-V2-Small`
- Chat: free OpenRouter models, default `nvidia/nemotron-3-ultra-550b-a55b:free`

You can change the free chat model from the sidebar.
