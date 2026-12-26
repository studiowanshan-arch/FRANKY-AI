import re
import sys
from pathlib import Path
from difflib import SequenceMatcher

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

sys.path.insert(0, str(BASE / "internet"))
from search import search_web

import json

DICTIONARY = BASE / "language" / "khasi_english.json"
khasi_dictionary = json.loads(
    DICTIONARY.read_text(encoding="utf-8")
)

def translate_question(question):
    key = " ".join(question.lower().strip().split())
    return khasi_dictionary.get(key, question)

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

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return " ".join(text.split())

STOP_WORDS = {
    "what", "is", "a", "an", "the", "who", "how", "why",
    "when", "where", "which", "of", "to", "for", "and",
    "in", "on", "do", "does", "can", "you", "your",
    "ka", "ki", "u", "i", "ha", "bad", "ban", "dei",
    "kumno", "kaei", "mano", "phi", "nga", "pat",
    "kya", "hai", "kaise", "aur", "mein", "kaun"
}

def similarity(a, b):
    words_a = set(normalize(a).split()) - STOP_WORDS
    words_b = set(normalize(b).split()) - STOP_WORDS

    if not words_a or not words_b:
        return 0

    overlap = len(words_a & words_b)

    if not overlap:
        return 0

    return overlap / len(words_a)

def translate_to_khasi(text):
    import urllib.request
    import urllib.parse
    import json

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
        data = json.loads(response.read().decode("utf-8"))

    return "".join(part[0] for part in data[0] if part[0])


def show_search_results(query):
    print("\\nFRANKY AI: Nga wad ha internet...\\n")

    try:
        english_query = translate_question(query)
        results = search_web(english_query)

        if not results:
            print("FRANKY AI: Ym shym la shem jingtip.")
            return

        for i, item in enumerate(results, 1):
            print(f"{i}. {item['title']}")
            try:
                khasi_answer = translate_to_khasi(item["snippet"])
                print(khasi_answer)
            except Exception:
                print("FRANKY AI: Ym lah ban pynkylla sha Khasi mynta.")
                print(item["snippet"])

            print("Source:", item["url"], "\\n")

    except Exception as error:
        print("FRANKY AI: Search error:", error)

print("\n=== FRANKY AI ===")
print("Q&A knowledge:", len(knowledge))
print("Internet search: ON")
print("Type exit ban mih.\n")

while True:
    question = input("Phi: ").strip()

    if question.lower() in ["exit", "quit"]:
        print("FRANKY AI: Khublei!")
        break

    if not question:
        continue

    if question.lower().startswith("search:"):
        query = question[7:].strip()
        if query:
            show_search_results(query)
        else:
            print("FRANKY AI: Thoh ïa ka jingkylli hadien search:.")
        continue

    best_answer = ""
    best_score = 0

    for q, a in knowledge:
        score = similarity(question, q)
        if score > best_score:
            best_score = score
            best_answer = a

    if best_score >= 0.65:
        print("FRANKY AI:", best_answer)
    else:
        show_search_results(question)
