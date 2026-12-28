# Two local model experiments

The default assistant ranks text and returns a quotation. This track adds two independent experiments. Each calls a local [Ollama](https://ollama.com/) service on port 11434. Install it separately, start the service and run `ollama list`. Download models only if you have the disk space and permission to use them. Check the model licenses. Use the fictional data for both labs.

## A. Can a different representation find the right page?

```bash
ollama pull embeddinggemma
python compare.py embeddinggemma
```

[compare.py](../compare.py) sends the current documents and the 12 answerable questions to the [embedding endpoint](https://docs.ollama.com/api/embed). It normalizes each vector and computes dot products. The word and vector rankers see the same records. There is no cutoff in this comparison.

**Read the table.** Top 1 is the count of questions with the right source first. Top 3 counts questions where that source appears anywhere in the first three. Inspect Q11. If both systems retrieve the laptop policy somewhere, can you improve ranking without changing the index?

The script deliberately excludes unsupported questions. A vector index will still find a nearest neighbor for an unrelated query. A refusal policy needs its own evaluation.

## B. Can a model choose a better source?

```bash
ollama pull qwen3:0.6b
python desk.py ask "What does a camera cost?" --model qwen3:0.6b
python desk.py eval --model qwen3:0.6b --details
```

Use any locally installed chat model that supports the [structured output format](https://docs.ollama.com/capabilities/structured-outputs). The example [small model](https://ollama.com/library/qwen3:0.6b) is a starting point for an experiment. Its performance is yours to measure.

The adapter uses the original word ranker, **independently of experiment A**. It sends a question and up to three candidate records through [chat](https://docs.ollama.com/api/chat). A model can select a candidate or return PASS. The application validates the result and copies the source text itself.

| Reason | Meaning | Next check |
|---|---|---|
| low_score | No candidate cleared the initial gate | Check candidate recall. No chat request happened. |
| model_pass | The model declined | Compare against the expected label. |
| model_error | The local call failed or produced unusable output | Check the service, model name, logs and timeout. |
| quote | The app returned an existing source | Verify that it answers the question. |

If any model call fails, the evaluation exits with code 2. Because low scores bypass chat, check the trace before assuming your model ran. A first load can exceed the 60-second timeout. Try a single question before a batch.

## Record the experiment

Save model tags and IDs from `ollama list`, hardware, commit, threshold, candidate count and date. Repeat the same inputs three times. Report disagreements. Do not mix a cold load with warm calls. Use `elapsed_ms` from individual queries for timing. Report **unmeasured** when you cannot run a model.

| Variant | Improved IDs | Regressed IDs | Errors | Median warm latency |
|---|---|---|---|---|
| Word ranker + chat | | | | |

For an offline alternative, inspect the mocked transport in [the tests](../tests/test_desk.py) and complete the synonym experiment in [week 6](../README.md#06-semantic-retrieval). Mock results show protocol behavior only.
