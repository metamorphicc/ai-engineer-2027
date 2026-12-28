"""Compare first-stage retrieval on answerable questions using a local embedding model."""
import argparse
import json
import math
from urllib.request import Request, urlopen

from desk import handbook, rank, read


def embed(texts, model):
    payload = json.dumps({"model": model, "input": texts, "truncate": False}).encode()
    req = Request("http://127.0.0.1:11434/api/embed", payload, {"Content-Type": "application/json"})
    with urlopen(req, timeout=90) as response:
        vectors = json.load(response)["embeddings"]
    if not vectors or len(vectors) != len(texts):
        raise ValueError("Unexpected number of embeddings")
    result = []
    for vector in vectors:
        norm = math.hypot(*vector)
        if not math.isfinite(norm) or not norm or len(vector) != len(vectors[0]):
            raise ValueError("Invalid embedding")
        result.append([v / norm for v in vector])
    return result


def compare(model):
    docs = [r for r in handbook() if r["current"]]
    cases = [c for c in read("questions.json") if c["expected"]]
    texts = [r["title"] + " " + r["text"] for r in docs] + [c["question"] for c in cases]
    vectors = embed(texts, model)
    counts = {"words": [0, 0], "vectors": [0, 0]}
    print("case  expected  words   vectors")
    for case, query in zip(cases, vectors[len(docs):], strict=True):
        lexical = [r["id"] for _, r in rank(case["question"], docs)]
        scores = [sum(a*b for a, b in zip(query, v, strict=True)) for v in vectors[:len(docs)]]
        semantic = [docs[i]["id"] for i in sorted(range(len(docs)), key=scores.__getitem__, reverse=True)]
        expected = case["expected"]
        print(f"{case['case']:<6}{expected:<10}{lexical[0]:<8}{semantic[0]}")
        for key, order in [("words", lexical), ("vectors", semantic)]:
            counts[key][0] += int(order[0] == expected)
            counts[key][1] += int(expected in order[:3])
    for key, (one, three) in counts.items():
        print(f"{key}: top 1 {one}/{len(cases)}, top 3 {three}/{len(cases)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Name of an embedding model installed in Ollama")
    try:
        compare(parser.parse_args().model)
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Embedding comparison failed: {error}") from error
