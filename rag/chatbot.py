import os

import requests
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from rag.documents import search

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

LEGAL_WORDS = [
    "قانون",
    "ماده",
    "مدنی",
    "تجارت",
    "تاجر",
    "مالیات",
    "اساسی",
    "تامین",
    "بیمه",
    "ارث",
    "میراث",
    "ترکه",
    "ورثه",
    "فوت",
    "مرگ",
    "متوفی",
    "اموال",
    "طلاق",
    "ازدواج",
    "نکاح",
    "نفقه",
    "مهریه",
    "حضانت",
    "قرارداد",
    "شرکت",
    "کارگر",
    "کارفرما",
    "دادگاه",
    "مجازات",
    "ملک",
    "اجاره",
    "چک",
    "سفته",
    "برات",
    "معامله",
    "بیع",
    "رهن",
    "ورشکست",
    "حقوق",
    "بازنشست",
]


def get_free_models():
    response = requests.get("https://openrouter.ai/api/v1/models")
    models = []
    for item in response.json()["data"]:
        model_id = item["id"]
        if model_id.endswith(":free") or model_id == "openrouter/free":
            if model_id != "scaledown/toolcall:free":
                models.append(model_id)
    models.sort()
    first = "nvidia/nemotron-3-ultra-550b-a55b:free"
    if first in models:
        models.remove(first)
        models.insert(0, first)
    return models


def needs_search(question):
    text = question.strip()
    small_talk = [
        "سلام",
        "درود",
        "چطوری",
        "چطورید",
        "خوبی",
        "خوبین",
        "حالت چطوره",
        "حالتون چطوره",
        "ممنون",
        "مرسی",
        "خداحافظ",
        "بای",
        "صبح بخیر",
        "شب بخیر",
    ]
    for word in LEGAL_WORDS:
        if word in text:
            return True
    for phrase in small_talk:
        if phrase in text and len(text) <= 20:
            return False
    return False


def ask_question(question, model_name, free_models, history):
    history_text = ""
    for message in history[-4:]:
        history_text = history_text + message["role"] + ": " + message["content"] + "\n"

    sources = []
    if needs_search(question):
        docs = search(question)
        context = ""
        for doc in docs:
            context = context + "\n" + doc["title"] + " صفحه " + str(doc["page"]) + "\n" + doc["text"] + "\n"
            sources.append(doc["title"] + " صفحه " + str(doc["page"]))
        prompt = "تو یک دستیار حقوقی فارسی هستی و باید مثل چت بات جواب بدهی.\n"
        prompt = prompt + "اول موضوع را به زبان ساده توضیح بده.\n"
        prompt = prompt + "بعد به مواد مرتبط استناد کن و نام قانون را بگو.\n"
        prompt = prompt + "بعد تفسیر کن و در پایان نظر کوتاه بده.\n"
        prompt = prompt + "فقط از متن قوانین زیر استفاده کن.\n\n"
        prompt = prompt + "گفتگوی قبلی:\n" + history_text + "\n"
        prompt = prompt + "متن قوانین:\n" + context + "\n"
        prompt = prompt + "سوال: " + question
    else:
        prompt = "تو یک دستیار گفتگو هستی. کوتاه و خودمانی به فارسی جواب بده.\n"
        prompt = prompt + "این پیام سوال حقوقی نیست. ماده قانون نیاور و از قوانین حرف نزن.\n"
        prompt = prompt + "اگر کاربر احوالپرسی کرد، احوالپرسی کن و بگو اگر سوال حقوقی دارد بپرسد.\n\n"
        prompt = prompt + "گفتگوی قبلی:\n" + history_text + "\n"
        prompt = prompt + "پیام: " + question

    models = [model_name]
    for name in free_models:
        if name not in models:
            models.append(name)

    for name in models[:4]:
        try:
            llm = ChatOpenAI(
                model_name=name,
                openai_api_key=OPENROUTER_API_KEY,
                openai_api_base="https://openrouter.ai/api/v1",
                temperature=0.3,
                max_tokens=1200,
                request_timeout=50,
                max_retries=0,
            )
            answer = llm.invoke(prompt).content
            if answer:
                return answer, sources, name
        except:
            continue
    return "الان هیچ مدل رایگانی جواب نداد.", sources, model_name
