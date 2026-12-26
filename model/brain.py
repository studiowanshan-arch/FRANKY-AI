import numpy as np

class FrankyBrain:

    def __init__(self, vocab_size, hidden=64):
        self.vocab_size = vocab_size
        self.hidden = hidden

        rng = np.random.default_rng(42)

        self.embedding = rng.normal(
            0, 0.02, (vocab_size, hidden)
        )

        self.W1 = rng.normal(
            0, 0.02, (hidden, hidden)
        )

        self.W2 = rng.normal(
            0, 0.02, (hidden, vocab_size)
        )

        self.b1 = np.zeros(hidden)
        self.b2 = np.zeros(vocab_size)

    def forward(self, token_ids):
        x = self.embedding[token_ids]

        h = np.tanh(x @ self.W1 + self.b1)
        logits = h @ self.W2 + self.b2

        return logits.mean(axis=0)

    def predict(self, token_ids):
        logits = self.forward(token_ids)
        logits -= logits.max()

        probs = np.exp(logits)
        return probs / probs.sum()

    def train_step(self, inputs, targets, lr=0.01):
        x = self.embedding[inputs]
        h = np.tanh(x @ self.W1 + self.b1)

        logits = h @ self.W2 + self.b2
        logits = logits.mean(axis=0)

        logits -= logits.max()
        probs = np.exp(logits)
        probs /= probs.sum()

        loss = -np.log(probs[targets] + 1e-9)

        grad = probs.copy()
        grad[targets] -= 1

        grad_w2 = np.outer(h.mean(axis=0), grad)
        grad_b2 = grad

        grad_h = np.tile(
            (self.W2 @ grad) / len(inputs),
            (len(inputs), 1)
        )

        grad_z = grad_h * (1 - h ** 2)

        grad_w1 = x.T @ grad_z
        grad_b1 = grad_z.sum(axis=0)

        grad_embedding = grad_z @ self.W1.T

        self.W2 -= lr * grad_w2
        self.b2 -= lr * grad_b2
        self.W1 -= lr * grad_w1
        self.b1 -= lr * grad_b1

        for i, token_id in enumerate(inputs):
            self.embedding[token_id] -= lr * grad_embedding[i]

        return float(loss)


if __name__ == "__main__":
    brain = FrankyBrain(117)
    sample = np.array([18, 10, 34, 13])

    print("FRANKY AI BRAIN READY")
    print("Output:", brain.predict(sample).shape)
