<p align="center">
  <img src="docs/cover.png" width="440" alt="The Complete Guide to Becoming an AI Engineer in 2027. From your first script to a working AI product.">
</p>

# The Complete Guide to Becoming an AI Engineer in 2027

**A 12-week route from your first Python script to a project you can defend in an interview.**

A student borrows a camera on Monday. Your assistant says they have 14 days to return it. It even quotes the library handbook. The camera is due Thursday.

How did it get that wrong?

```console
$ python desk.py ask "How long can I keep a camera?" --baseline
```

Here are the first two search results.

| Rank | Match | Document | What it says |
|---|---:|---|---|
| 1 | 0.7272 | CAM-1 | The camera loan period is 14 days. |
| 2 | 0.5366 | CAM-2 | Cameras are due back in 3 days. |

The old policy uses the student's exact words. It wins the search. You can spend the afternoon rewriting a prompt, or you can look at [the first two records](example/handbook.json) and notice the field called `current`.

Run the same command without `--baseline`. The expired policy never enters the search. The answer changes to **3 days**. You just fixed the data the model would have seen.

That is the kind of work this guide teaches. You will build a small support assistant called **Desk**, inspect its mistakes, and use the same techniques on an independent project. The handbook and questions are fictional. You can inspect every score.

[Start here](#start-here) · [12 weeks](#the-route) · [Worked release review](example/release.md) · [Portfolio and interviews](docs/interview.md) · [Reading list](docs/library.md)

## Start here

Install [Python 3.11 or newer](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). Open a terminal in a directory where you keep projects.

```bash
git clone https://github.com/metamorphicc/ai-engineer-2027.git
cd ai-engineer-2027
python desk.py eval --details
python -m unittest discover -s tests -v
python study.py start
```

If your shell uses `python3` or `py`, substitute it for `python` throughout. You can also [download a ZIP](https://github.com/metamorphicc/ai-engineer-2027/archive/refs/heads/main.zip), extract it and open a terminal inside the folder. Git exercises need a checkout or your own initialized repo.

**First time writing code?** Start with [the first evening](docs/first-evening.md). Take as long as you need with Python before starting the weekly schedule.

**Already building software?** Run the evaluation, explain Q11 and Q15, then try the experiments in weeks 4–7. Skip a week when you can pass its check.

**Working with a coding assistant?** Open this directory in a tool that reads [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md) and type `start`. Or paste a weekly prompt into any chat along with the relevant files and output. Never paste credentials or customer data. Every lab also works as a self-directed exercise.

**Keep your place.** Run `python study.py start` to see your next task and create a Markdown template in `work/`. Edit the file. Fill the four sections and run the command again. `python study.py status` shows your entries. The script checks whether you wrote something. You or a reviewer must check whether it is true. Git ignores the notebook by default.

The core labs use the Python standard library. The optional [local model track](docs/models.md) needs separate software, storage and compute. The calendar assumes about six hours a week, roughly two for reading, three for building and one for explaining what broke. This is a suggested pace for an applied AI portfolio. Research engineering and training large models require further study.

## The route

| Week | Learn | Leave with |
|---|---|---|
| [01](#01-python-and-git) | Python and Git | A reproducible bug |
| [02](#02-data-and-sql) | Validation, SQL and versioning | An audit of the source data |
| [03](#03-scoring) | Features, vectors and similarity | A ranking you can calculate by hand |
| [04](#04-evaluation) | Labels, metrics and holdouts | A threshold decision |
| [05](#05-model-contracts) | Tokens, transformers and structured output | A tested model interface |
| [06](#06-semantic-retrieval) | Embeddings and retrieval | A side-by-side search experiment |
| [07](#07-model-selection) | Reranking, latency and cost | A model decision with evidence |
| [08](#08-tool-use) | Tools, approval and retries | A safe draft workflow |
| [09](#09-serving) | HTTP, errors and integration tests | A local service another app can call |
| [10](#10-operations) | Monitoring, deployment and recovery | An incident report |
| [11](#11-independent-project) | Product scope and user testing | Your own working application |
| [12](#12-portfolio) | Technical writing and interviews | A public case study and a demo |

## 01 Python and Git

Your first teammate should be able to reproduce the bug before you explain it. Learn variables, lists, dictionaries, functions, file paths, exceptions and tests. Then learn the four Git commands you will use to inspect every change: `git status`, `git diff`, `git add` and `git commit`.

**Build.** Create a branch with `git switch -c camera-policy`. Find `ask` in [desk.py](desk.py). Follow the question from `tokens` to `rank` to the returned quote. Add a test that asks the same question in uppercase. Look at [the existing tests](tests/test_desk.py) for the shape of an assertion.

**Check.** Change the expected ID in your new test to `CAM-1`. See the failure, then put the correct ID back. Run the entire suite from the repository root. Save the command and the failure in your notebook.

> Tutor prompt — Give me one small change to make inside the camera test. Before showing code, ask me to predict the exact assertion that will fail. Wait for my terminal output.

**Read:** [CS50 Python](https://cs50.harvard.edu/python/) on functions, exceptions and unit tests. [Pro Git](https://git-scm.com/book/en/v2) on recording changes.

## 02 Data and SQL

The handbook is tiny enough to read in full. That makes it useful for finding errors that become expensive when the collection grows. Each edition has its own ID, title, policy text and publication flag.

**Build.** Run `python audit.py`. It loads the records into SQLite in memory. Add a query to [audit.py](audit.py) that returns current policies mentioning a camera. Bind the search term as a parameter.

```python
rows = db.execute(
    "SELECT id, body FROM policy WHERE current = 1 AND lower(body) LIKE ? ORDER BY id",
    ("%camera%",),
)
print(rows.fetchall())
```

**Check.** You should get CAM-2 and CAM-3. One covers duration and the other renewals. Two current records about cameras can be valid. Two contradictory current rules for the same action need investigation. Sketch how you would add a policy family, effective date and expiry date to detect overlaps.

> Tutor prompt — Review my schema as the editor who publishes a replacement policy on Friday. Give me three ways old information could still appear on Monday. Ask which one a database constraint could catch.

**Read:** [SQLite in Python](https://docs.python.org/3/library/sqlite3.html). Try a primary key violation and explain why it occurs.

## 03 Scoring

A search engine needs a way to turn words into numbers. Here each distinct word gets a coordinate. A document gets a larger weight for words it repeats, with a discount for words that appear everywhere.

```text
idf(word) = 1 + ln((1 + document count) / (1 + documents containing the word))
weight    = word count × idf(word)
cosine    = dot(query, document) / (length(query) × length(document))
```

For the vocabulary `[camera, duration, laptop]`, try two already weighted vectors `[1, 1, 0]` and `[1, 0, 1]`. Their dot product is 1. Both lengths are √2. The cosine is 0.5. That number measures alignment. It cannot tell you the probability an answer is true.

**Build.** Print the tokens for Q01 and Q11. Remove just one alias in a temporary branch. Rerun the evaluation. Explain which inputs changed. Then implement the tiny [supervised learning exercise](docs/learning.md) where you actually fit a parameter to examples.

**Check.** Explain why the CAM-2 score changes when the expired edition is removed even though the CAM-2 text stays identical. Hint: inspect both terms in the IDF fraction.

> Tutor prompt — Give me a three-document corpus. Let me compute document frequency and cosine on paper. Correct my first arithmetic error and ask me to finish.

**Read:** [Text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html).

## 04 Evaluation

Read [all 18 questions](example/questions.json). Twelve have an expected policy. Six have no supporting policy, represented by `null`. A good assistant needs both skills.

```bash
python desk.py eval --details
python desk.py eval --cutoff 0.35 --details
python desk.py eval --cutoff 0.50 --details
```

| Run | Right source / 12 | Correct refusal / 6 | Missed answer | Wrong source | Unsupported reply |
|---|---:|---:|---:|---:|---:|
| All editions, take any positive match | 9 | 5 | 0 | 3 | 1 |
| Current, cutoff 0.19 | 11 | 5 | 1 | 0 | 1 |
| Current, cutoff 0.35 | 11 | 6 | 1 | 0 | 0 |
| Current, cutoff 0.50 | 10 | 6 | 2 | 0 | 0 |

**The trap.** At 0.19, Q15 asks what a camera costs. The top document scores 0.3483 and gives a deadline. Raise the bar to 0.35 and the error disappears by 0.0017. Would you trust that margin on the next question?

**Build.** Write five price questions with different wording. Label each before running it. Record every reply. Keep these questions separate from the original 18.

**Check.** Report correct source selections divided by answerable cases, and unsupported replies divided by unanswerable cases. Count model errors separately. An outage must never earn credit for a refusal. Read [the release review](example/release.md) after making your own decision.

> Tutor prompt — Challenge my cutoff. Ask which examples I inspected before choosing it and what evidence I would need before shipping. Make me state the denominator of every rate.

## 05 Model contracts

A language model processes tokens, which can be parts of words. The model learns representations during training. Attention lets the representation of one position draw on information at other positions. During generation, a decoder predicts a distribution over the next token, then repeats the process with a longer sequence.

That flexibility is valuable for interpreting a question. Desk gives the model a narrow job. It can select a source ID or return `PASS`. Python supplies the exact policy text.

```json
{"source": "CAM-2"}
```

**Build.** Read `model_pick`. Add a test for a return value with an extra field, then try a valid candidate ID that answers the wrong question. Separate the two failure modes. A shape check can catch the extra field. The relevance error requires an example with a known answer.

**Check.** Show what happens on malformed JSON, an invented ID, a timeout and an intentional refusal. Run `python -m unittest discover -s tests -p test_desk.py -v`. These tests use simulated responses so the results are repeatable.

> Tutor prompt — Act as a model at this interface. Produce four plausible outputs, including one that passes my parser but would mislead a reader. Hide the labels until I classify them.

**Read:** [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1). Follow one sentence through tokenization, attention and decoding.

## 06 Semantic retrieval

Try `python desk.py ask "When is my notebook computer due?"`. The handbook says laptop. The word matcher misses the connection. Embeddings give you another way to compare phrases by mapping them to vectors learned from data.

**Build.** Run [the embedding comparison](docs/models.md) or, offline, add a phrase normalization rule for “notebook computer” before tokenization and run the same 18 cases. Keep ordinary paper notebooks in mind. A synonym rule can introduce new mistakes.

**Check.** For each answerable question record whether the expected source is first and whether it appears anywhere in the best three. A reranker restricted to those three has no way to recover a missing source. Evaluate refusals separately.

> Tutor prompt — Look at my three highest scoring documents for each miss. Separate retrieval failures from ranking failures. Suggest one experiment that changes only the candidate list.

**Read:** [Semantic search with FAISS](https://huggingface.co/learn/llm-course/chapter5/6). For nine current documents, an exhaustive scan is easy to inspect.

## 07 Model selection

An expensive model can make an answer worse. Ask which errors a second step repairs, how many new errors it introduces and how long it takes.

**Build.** Run `python desk.py eval --model YOUR_LOCAL_MODEL --details` with [the optional adapter](docs/models.md). It sends only positive matches from the best three after the top result clears the cutoff. Compare the same questions in the same order. If you have no model installed, use the mocked tests and write an experiment design. Leave the live result blank.

**Check.** Report counts of repaired cases and newly broken cases, timeouts, median latency and the slowest requests. Separate first load from warm calls. For a paid API, account for retries. With hypothetical prices of $2 and $8 per million tokens, 1,000 input and 100 output tokens cost $0.0028 per call. Ten thousand identical calls cost $28 before retries.

> Tutor prompt — I will paste two per-question result tables. Pair the rows by case ID, flag missing runs, then ask which mistakes are expensive enough to justify an extra call.

## 08 Tool use

A student asks, “Can you renew my camera?” A policy lookup can answer the question. Changing a loan is a separate action. Begin with a read-only lookup and build a draft that a person can inspect.

**Build.** Implement the [tool exercise](docs/tools.md). Make one function prepare a renewal request and another confirm it against a fictional local record. Supply the authenticated user and current loan from application state. Give the model no write function.

**Check.** A double click produces one change. A different user cannot approve the draft. A camera never reaches confirmation. A changed loan invalidates the old approval.

> Tutor prompt — Trace the exact objects passed between lookup, draft and confirmation. Highlight every field the model could accidentally control. Ask me to move one authority decision into application code.

## 09 Serving

A teammate needs to call your assistant from a different program. Give them a predictable interface.

```bash
python serve.py
```

Open [a camera query](http://127.0.0.1:8765/ask?q=How+long+can+I+keep+a+camera) in a browser. Try [a blank question](http://127.0.0.1:8765/ask?q=) and [the health check](http://127.0.0.1:8765/health). Press Ctrl+C in the terminal to stop.

**Build.** Add a readiness endpoint that checks the handbook. Keep the existing health endpoint as a basic process check. The demo binds to loopback and uses the offline ranker. Use fictional questions only. Browser history can store query strings.

**Check.** Distinguish an unsupported question (200 with no source), invalid input (400), a missing route (404) and an unavailable handbook (503). The integration tests use a temporary local port.

> Tutor prompt — Review my API as a client developer. Give me one response where I should retry, one where I should change the request and one where the correct user action is to ask a librarian.

## 10 Operations

A release can fail even with identical code. A handbook update changes the search index and every score that depends on its vocabulary.

**Build.** Follow [the release drill](docs/operations.md). Track the code revision, data revision, cutoff, model identifier and evaluation result together. Insert a bad record in a disposable copy. Test recovery. Then run the same suite from a clean checkout.

**Check.** Have a partner roll back the release using only your instructions. Write down what they had to ask you. A minimal incident report contains impact, first symptom, cause, recovery command and the new test.

> Tutor prompt — Be the engineer taking the next shift. Read my runbook. Stop at the first step that requires knowledge I failed to write down.

## 11 Independent project

Change the domain. A second copy of this library assistant tells a reviewer very little about your choices.

**Build.** Pick a public software manual, a local transit FAQ or a club rulebook that permits your use. Find one real reader. Ask for the last three questions they struggled with. Choose one task. Define what the system must refuse. Build a baseline and one alternative.

Write 30 development questions and reserve another 15 from someone else. Include dated documents, paraphrases and cases the source never covers. Freeze the implementation before opening the reserved questions. If you tune on those answers, mark them as development data and collect another set.

**Check.** Show one useful result, one refusal and one unresolved failure with its source. Give the reader an independent way to verify the answer. Follow [the evidence checklist](docs/interview.md).

> Tutor prompt — Interview me about my intended user. Keep narrowing the project until a stranger can tell whether a single example succeeded. Then ask me to name the smallest baseline.

## 12 Portfolio

Your demo is three minutes long. Spend the first minute showing what went wrong. Use the second to explain the change. Spend the third on the remaining failure and the decision you made because of it.

**Build.** Publish a small case study with setup commands, evaluation inputs you have permission to share, a results table and a release decision. Credit starter code and identify your own contribution. Keep private questions and logs out of the repository.

**Check.** A person who has never seen your machine should be able to run the core example and disagree with your decision using the evidence you provide. Practice the [interview questions](docs/interview.md) without a coding assistant.

> Tutor prompt — Conduct a technical interview about my repository. Ask one question at a time. When I make a claim about quality, latency or cost, ask me to point to a measurement.

## The beaver on the cover

The first fix in this project is a small change upstream. It keeps an old policy out of every answer downstream. That is why I put a beaver on the cover.

## Credits and reuse

The format takes inspiration from [helicerat's trading roadmap](https://github.com/helicerat/trade-with-ai). The handbook, lessons, exercises and code here were written for this project. [MIT license](LICENSE).
