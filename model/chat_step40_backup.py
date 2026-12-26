import re
import sys
from pathlib import Path
from difflib import SequenceMatcher

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

sys.path.insert(0, str(BASE / "internet"))
from search import search_web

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

def similarity(a, b):
    a = normalize(a)
    b = normalize(b)

    if not a or not b:
        return 0

    words_a = set(a.split())
    words_b = set(b.split())

    overlap = len(words_a & words_b) / len(words_a | words_b)
    sequence = SequenceMatcher(None, a, b).ratio()

    return (overlap * 0.7) + (sequence * 0.3)

print("\n=== FRANKY AI ===")
print("Q&A knowledge:", len(knowledge))
print("Type search: ban wad ha internet.")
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

        if not query:
            print("FRANKY AI: Thoh ïa ka jingkylli hadien search:.")
            continue

        print("\nFRANKY AI: Nga wad ha Wikipedia...\n")

        try:
            results = search_web(query)

            if not results:
                print("FRANKY AI: Ym shym la shem jingtip.")
            else:
                for i, item in enumerate(results, 1):
                    print(f"{i}. {item['title']}")
                    print(item["snippet"])
                    print("Source:", item["url"], "\n")

        except Exception as error:
            print("FRANKY AI: Search error:", error)

        continue

    best_answer = ""
    best_score = 0

    for q, a in knowledge:
        score = similarity(question, q)
        if score > best_score:
            best_score = score
            best_answer = a

    if best_score >= 0.25:
        print("FRANKY AI:", best_answer)
    else:
        print("FRANKY AI: Nga dang hap ban nang shuh shuh na ki jingtip.")
