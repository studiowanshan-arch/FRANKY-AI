import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from pathlib import Path
from tokenizer.tokenizer import FrankyTokenizer

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

print("=== FRANKY AI TRAINING ===")

texts = []

for file in DATA.glob("*.txt"):
    text = file.read_text(encoding="utf-8").strip()
    if text:
        texts.append(text)
        print("Loaded:", file.name)

if not texts:
    print("ERROR: No training data found!")
    sys.exit(1)

tokenizer = FrankyTokenizer()
tokenizer.train(texts)
tokenizer.save()

total_words = sum(len(tokenizer.tokenize(t)) for t in texts)

print("\nFRANKY AI DATA READY")
print("Training files:", len(texts))
print("Vocabulary:", len(tokenizer.vocab))
print("Total tokens:", total_words)
print("Vocabulary saved: tokenizer/vocab.json")
