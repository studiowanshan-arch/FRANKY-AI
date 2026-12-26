import sys
import json
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

from tokenizer.tokenizer import FrankyTokenizer
from model.brain import FrankyBrain

DATA = BASE / "data"
MODEL_DIR = BASE / "model"
MODEL_DIR.mkdir(exist_ok=True)

texts = [
    f.read_text(encoding="utf-8")
    for f in DATA.glob("*.txt")
    if f.read_text(encoding="utf-8").strip()
]

tokenizer = FrankyTokenizer()
tokenizer.train(texts)
tokenizer.save()

ids = tokenizer.encode("\n".join(texts))

if len(ids) < 2:
    raise SystemExit("Not enough training data")

brain = FrankyBrain(len(tokenizer.vocab))

print("=== FRANKY AI LEARNING ===")
print("Tokens:", len(ids))
print("Vocabulary:", len(tokenizer.vocab))

epochs = 30
for epoch in range(epochs):
    losses = []
    for i in range(len(ids) - 1):
        loss = brain.train_step(
            np.array([ids[i]]),
            ids[i + 1],
            lr=0.01
        )
        losses.append(loss)

    print(f"Epoch {epoch + 1}/{epochs} - Loss: {np.mean(losses):.4f}")

np.savez(
    MODEL_DIR / "franky_weights.npz",
    embedding=brain.embedding,
    W1=brain.W1,
    W2=brain.W2,
    b1=brain.b1,
    b2=brain.b2
)

print("FRANKY AI TRAINING COMPLETE")
print("Model saved: model/franky_weights.npz")
