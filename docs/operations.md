# The release drill

Run this exercise on a local checkout. The supplied [HTTP service](../serve.py) uses [Python's development server](https://docs.python.org/3/library/http.server.html). Keep it on your machine.

## Reproduce the release

Save `git rev-parse HEAD`, `python --version`, `git status --short` and `python desk.py eval --details`. A revision only reproduces files committed at that revision. Start with a clean checkout.

```bash
git worktree add --detach ../desk-rehearsal HEAD
cd ../desk-rehearsal
python -m unittest discover -s tests -v
python audit.py
python serve.py
```

With the server running, open the health endpoint and a camera query. In **the rehearsal copy only**, change the first `current` value in `example/handbook.json` from `false` to the string `"false"`. Keep the JSON valid. Run the same requests. The process is healthy, yet lookup returns 503. Desk reloads the file on each query.

Confirm the change using `git diff -- example/handbook.json`. Undo only your deliberate edit in this disposable checkout. Recheck both endpoints. Stop the server with Ctrl+C. Rerun the suite. Keep the incident report outside the rehearsal directory.

## Instrument it

For each request, record a generated request ID, revision, outcome category, elapsed milliseconds and model call count. A source ID may be sensitive in another application. Decide what can leave the machine. Keep raw user text out of diagnostic logs.

| Symptom | First comparison | Immediate response |
|---|---|---|
| New wrong source | Candidate IDs before and after the index update | Restore the previous validated index |
| Many timeouts | Cold versus warm latency, request volume and queue time | Limit traffic or pause the optional model step |
| Sharp rise in refusals | Score distribution by topic and language | Inspect a permitted sample before adjusting cutoffs |
| Healthy process, failed queries | Data readiness and load errors | Take the instance out of rotation |

Choose your own alert thresholds using observed traffic. For a small lab report all timings. A percentile from five requests gives a misleading sense of precision.

## From laptop to a pilot

1. Separate the lookup function from the HTTP framework. Test the same input and output contracts.
2. Build an isolated runtime with pinned dependencies. Record the model and document revisions alongside it. Learn [container basics](https://docs.docker.com/get-started/) by packaging the CLI first.
3. Before any internet exposure, use a maintained production server, authenticated access, request limits, timeouts, encrypted transport, a retention policy and an owner on call. Run load tests against your own staging environment.
4. Replay permitted questions against both versions. Agree on release criteria before looking at the results. Route a small pilot to the candidate only after review.
5. Preserve the prior build and matching data snapshot. Test a rollback with a colleague. Record recovery time.

## Incident note

Copy into your notebook. Use precise observations.

```text
Affected user and task:
First failing request ID:
Last known working revision:
Unexpected change:
What the health check missed:
How we restored service:
Recovery time and evidence:
Test that would catch this next time:
```
