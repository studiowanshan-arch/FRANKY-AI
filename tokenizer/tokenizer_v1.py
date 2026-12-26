import re
import json
from pathlib import Path
from collections import Counter

DATA_DIR = Path("data")
OUTPUT = Path("tokenizer/vocab.json")

def tokenize(text):
    return re.findall(r"\w+|[^\w\s]", text.lower(), re.UNICODE)

def build_vocab():
    counter = Counter()

    for file in DATA_DIR.glob("*.txt"):
        text = file.read_text(encoding="utf-8")
        counter.update(tokenize(text))

    vocab = {
        "<PAD>": 0,
        "<UNK>": 1,
        "<BOS>": 2,
        "<EOS>": 3
    }

    for word, count in counter.most_common():
        if word not in vocab:
            vocab[word] = len(vocab)

    return vocab, counter

if __name__ == "__main__":
    vocab, counter = build_vocab()
    OUTPUT.parent.mkdir(exist_ok=True)

    OUTPUT.write_text(
        json.dumps(vocab, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("FRANKY TOKENIZER READY")
    print("Total words:", sum(counter.values()))
    print("Vocabulary size:", len(vocab))
    print("Example:", tokenize("Nga kwah ban shna AI"))
