import re
import json
import sys
import urllib.request
import urllib.parse
from pathlib import Path

import torch

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
DICTIONARY = BASE / "language" / "khasi_english.json"

MODEL_PATH = BASE / "model" / "FRANKY_AI_TORCHSCRIPT.pt"
VOCAB_PATH = BASE / "model" / "FRANKY_AI_VOCAB.json"

# ---------------------------------
# LOAD TORCHSCRIPT MODEL
# ---------------------------------

device = torch.device("cpu")
model = None
vocab = {}
id_to_token = {}
model_ready = False
model_error = None

try:
    with open(VOCAB_PATH, "r", encoding="utf-8") as f:
        vocab = json.load(f)

    id_to_token = {
        int(token_id): token
        for token, token_id in vocab.items()
    }

    model = torch.jit.load(
        str(MODEL_PATH),
        map_location=device
    )

    model.eval()
    model_ready = True

    print("FRANKY AI TORCHSCRIPT LOADED!")
    print("Vocabulary size:", len(vocab))

except Exception as error:
    model_error = str(error)
    print("FRANKY AI MODEL LOAD ERROR:", model_error)


# ---------------------------------
# TOKENIZER
# ---------------------------------

def encode_text(text):
    tokens = text.lower().split()

    return [
        vocab.get(token, vocab.get("<UNK>", 1))
        for token in tokens
    ]


def decode_tokens(token_ids):
    return " ".join(
        id_to_token.get(int(token_id), "<UNK>")
        for token_id in token_ids
    )


# ---------------------------------
# MODEL TEST FUNCTION
# ---------------------------------

def test_model(text):
    if not model_ready:
        return {
            "status": "error",
            "message": model_error or "Model not loaded"
        }

    token_ids = encode_text(text)

    if not token_ids:
        return {
            "status": "error",
            "message": "Input is empty"
        }

    token_ids = token_ids[:512]

    input_tensor = torch.tensor(
        [token_ids],
        dtype=torch.long,
        device=device
    )

    with torch.inference_mode():
        output = model(input_tensor)

    predicted_ids = output.argmax(dim=-1)[0].tolist()

    return {
        "status": "success",
        "input_tokens": token_ids,
        "predicted_tokens": predicted_ids,
        "prediction": decode_tokens(predicted_ids)
    }


# ---------------------------------
# LOAD LOCAL Q&A DATABASE
# ---------------------------------

knowledge = []

for file in DATA.glob("*.txt"):
    content = file.read_text(encoding="utf-8")

    pairs = re.findall(
        r"Q:\s*(.*?)\s*\nA:\s*(.*?)(?=\nQ:|\Z)",
        content,
        re.S | re.I
    )

    for question, answer in pairs:
        knowledge.append(
            (question.strip(), answer.strip())
        )


# ---------------------------------
# LOAD KHASI-ENGLISH DICTIONARY
# ---------------------------------

khasi_dictionary = json.loads(
    DICTIONARY.read_text(encoding="utf-8")
)


# ---------------------------------
# INTERNET SEARCH
# ---------------------------------

sys.path.insert(0, str(BASE / "internet"))
from search import search_web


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
    url = (
        "https://translate.googleapis.com/translate_a/single?"
        + urllib.parse.urlencode({
            "client": "gtx",
            "sl": "en",
            "tl": "kha",
            "dt": "t",
            "q": text
        })
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "FRANKY-AI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    return "".join(
        part[0] for part in result[0] if part[0]
    )


# ---------------------------------
# MAIN FRANKY AI ANSWER ENGINE
# ---------------------------------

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

    # 2. Search internet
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
