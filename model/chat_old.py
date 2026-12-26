import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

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
    words_a = set(normalize(a).split())
    words_b = set(normalize(b).split())

    if not words_a or not words_b:
        return 0

    return len(words_a & words_b) / len(words_a | words_b)

print("\n=== FRANKY AI ===")
print("Q&A knowledge:", len(knowledge))
print("Type exit ban mih.\n")

while True:
    question = input("Phi: ").strip()

    if question.lower() in ["exit", "quit"]:
        print("FRANKY AI: Khublei!")
        break

    if not question:
        continue

    best_question = ""
    best_answer = ""
    best_score = 0

    for q, a in knowledge:
        score = similarity(question, q)

        if score > best_score:
            best_score = score
            best_question = q
            best_answer = a

    if best_score >= 0.25:
        print("FRANKY AI:", best_answer)
    else:
        print("FRANKY AI: Nga dang hap ban nang shuh shuh na ki jingtip. Sngewbha hikai ïa nga da ka Q&A thymmai.")
