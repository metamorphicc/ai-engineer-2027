# What does it mean to train a model?

The search formula in Desk is hand-written. Here you will learn weights from examples. Try predicting whether a passage supports an answer from two features: its search score and a separate check that the question and passage cover the same type of information.

These are made-up training rows for arithmetic practice. The second feature is supplied by a human. You would need a way to compute it at prediction time.

Save as `work/fit.py` and run `python work/fit.py`.

```python
from math import exp, log

# similarity, matching intent, supported
train = [(0.8, 1, 1), (0.5, 1, 1), (0.7, 0, 0), (0.1, 0, 0)]
test = [(0.9, 0, 0), (0.4, 1, 1)]
weights = [0.0, 0.0, 0.0]

def predict(x):
    z = sum(a * b for a, b in zip(weights, x))
    return 1 / (1 + exp(-z))

for epoch in range(101):
    gradient = [0.0] * 3
    loss = 0.0
    for similarity, intent, label in train:
        x = [1.0, similarity, intent]
        p = predict(x)
        loss -= label * log(p) + (1 - label) * log(1 - p)
        for j, value in enumerate(x):
            gradient[j] += (p - label) * value
    if epoch % 25 == 0:
        print(epoch, round(loss / len(train), 4))
    weights = [w - 0.5 * g / len(train) for w, g in zip(weights, gradient)]

for score, intent, truth in test:
    print("predicted", round(predict([1, score, intent]), 3), "label", truth)
```

## Understand the update

The first input is always 1. Its weight is the intercept. The other weights say how much the two features affect the score. The sigmoid maps the weighted sum to a number between 0 and 1. We minimize average binary cross-entropy, which penalizes confident mistakes heavily.

On the first pass, every prediction is 0.5. For the first row the intent contribution to the gradient is (0.5 − 1) × 1. Subtracting a negative number increases the weight. That is one piece of a gradient descent update.

## Break the shortcut

1. Set the intent feature to zero in training and testing. Retrain from zero. Which high-scoring negative did the model misread?
2. Restore the feature. Add a case where intent matches but the document is expired. What information is missing?
3. Try a new validation split before choosing a cutoff. Reserve separate examples for final reporting. Two test rows can illustrate behavior but cannot support a performance claim.

The label and the intent feature agree on every training row. That is a warning. A reviewer should ask how you obtained intent and whether it secretly encodes the answer. In a real project, compare against the simplest rule using that feature alone.

Continue with [Google's ML Crash Course](https://developers.google.com/machine-learning/crash-course) on logistic regression, classification and overfitting. Then return to [evaluation](../README.md#04-evaluation).
