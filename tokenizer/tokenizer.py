import re
import json
from pathlib import Path
from collections import Counter

class FrankyTokenizer:

    def __init__(self):
        self.vocab = {
            "<PAD>": 0,
            "<UNK>": 1,
            "<BOS>": 2,
            "<EOS>": 3
        }

        self.reverse_vocab = {}

    def tokenize(self, text):
        return re.findall(
            r"\w+|[^\w\s]",
            text.lower(),
            re.UNICODE
        )

    def train(self, texts):
        counter = Counter()

        for text in texts:
            counter.update(self.tokenize(text))

        for word, count in counter.most_common():
            if word not in self.vocab:
                self.vocab[word] = len(self.vocab)

        self.reverse_vocab = {
            v: k for k, v in self.vocab.items()
        }

    def encode(self, text):
        tokens = self.tokenize(text)

        return [
            self.vocab.get(token, self.vocab["<UNK>"])
            for token in tokens
        ]

    def decode(self, ids):
        tokens = [
            self.reverse_vocab.get(i, "<UNK>")
            for i in ids
        ]

        return " ".join(tokens)

    def save(self):
        Path("tokenizer").mkdir(exist_ok=True)

        with open(
            "tokenizer/vocab.json",
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                self.vocab,
                f,
                ensure_ascii=False,
                indent=2
            )

    def load(self):
        with open(
            "tokenizer/vocab.json",
            encoding="utf-8"
        ) as f:
            self.vocab = json.load(f)

        self.reverse_vocab = {
            v: k for k, v in self.vocab.items()
        }


if __name__ == "__main__":

    tokenizer = FrankyTokenizer()

    texts = []

    for file in Path("data").glob("*.txt"):
        texts.append(
            file.read_text(encoding="utf-8")
        )

    tokenizer.train(texts)
    tokenizer.save()

    sentence = "Nga kwah ban shna FRANKY AI"

    encoded = tokenizer.encode(sentence)
    decoded = tokenizer.decode(encoded)

    print("FRANKY AI TOKENIZER PRO")
    print("Vocabulary:", len(tokenizer.vocab))
    print("Original:", sentence)
    print("Encoded:", encoded)
    print("Decoded:", decoded)
