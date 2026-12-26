import re
import json
import sys
import urllib.request
import urllib.parse
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DICTIONARY = BASE / "language" / "khasi_english.json"

sys.path.insert(0, str(BASE / "internet"))
from search import search_web

# Load local Q&A database
knowledge = []

for file in DATA.glob("*.txt"):
    content = file.read_text(encoding="utf-8")
    pairs = re.findall(
        r"Q:\s*(.*?)\s*\nA:\s*(.*?)(?=\nQ:|\Z)",
        content,
        re.S | re.I
    )
    for question, answer in pairs:
        knowledge.append((question.strip(), answer.strip()))

# Load Khasi-English dictionary
khasi_dictionary = json.loads(
    DICTIONARY.read_text(encoding="utf-8")
)

STOP_WORDS = {
    "what", "is", "a", "an", "the", "who", "how", "why",
    "when", "where", "which", "of", "to", "for", "and",
    "in", "on", "do", "does", "can", "you", "your",
    "ka", "ki", "u", "i", "ha", "bad", "ban", "dei",
    "kumno", "kaei", "mano", "phi", "nga", "pat", "ei",
    "kya", "hai", "kaise", "aur", "mein", "kaun"
}

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return " ".join(text.split())

def similarity(a, b):
    words_a = set(normalize(a).split()) - STOP_WORDS
    words_b = set(normalize(b).split()) - STOP_WORDS

    if not words_a or not words_b:
        return 0

    return len(words_a & words_b) / len(words_a)

def translate_question(question):
    key = normalize(question)
    return khasi_dictionary.get(key, question)

def translate_to_khasi(text):
    url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode({
        "client": "gtx",
        "sl": "en",
        "tl": "kha",
        "dt": "t",
        "q": text
    })

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "FRANKY-AI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    return "".join(part[0] for part in result[0] if part[0])

def answer_question(question):
    # 1. Search local knowledge
    best_answer = ""
    best_score = 0

    for q, a in knowledge:
        score = similarity(question, q)

        if score > best_score:
            best_score = score
            best_answer = a

    if best_score >= 0.65:
        return {
            "model": "franky-ai",
            "reply": best_answer,
            "source": "local_knowledge",
            "results": []
        }

    # 2. Search internet if local answer is unavailable
    try:
        english_query = translate_question(question)
        results = search_web(english_query)

        if not results:
            return {
                "model": "franky-ai",
                "reply": "Ym shym la shem jingtip.",
                "source": "internet_search",
                "results": []
            }

        output = []

        for item in results[:5]:
            snippet = item["snippet"]

            try:
                snippet = translate_to_khasi(snippet)
            except Exception:
                pass

            output.append({
                "title": item["title"],
                "snippet": snippet,
                "url": item["url"]
            })

        return {
            "model": "franky-ai",
            "reply": output[0]["snippet"],
            "source": "internet_search",
            "results": output
        }

    except Exception as error:
        return {
            "model": "franky-ai",
            "reply": "Ym lah ban wad ha internet mynta.",
            "source": "search_error",
            "error": str(error),
            "results": []
        }
