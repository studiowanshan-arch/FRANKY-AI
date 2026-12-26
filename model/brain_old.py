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

        hidden = np.tanh(
            x @ self.W1 + self.b1
        )

        logits = hidden @ self.W2 + self.b2

        logits = logits.mean(axis=0)

        logits -= logits.max()

        probabilities = np.exp(logits)

        probabilities /= probabilities.sum()

        return probabilities


if __name__ == "__main__":

    brain = FrankyBrain(vocab_size=117)

    sample = np.array([18, 10, 34, 13])

    output = brain.forward(sample)

    print("FRANKY AI BRAIN READY")
    print("Input tokens:", sample)
    print("Output shape:", output.shape)
    print("Prediction:", output.argmax())
