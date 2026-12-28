# A tool that can stop

Implement this lab in `work/renew.py`. Use an in-memory dictionary and fictional users throughout. The exercise extends Desk. The shipped server only looks up text.

## Define the boundary

A model can request a read-only lookup or propose a draft. The application resolves the current user, checks ownership and reads the actual loan. A confirmation comes from a person using the application. Treat any “confirmed” field from model output as invalid.

Start your local fixture here. The lab adds a seven-day extension as an exercise assumption.

```python
loans = {
    "L7": dict(user="A", item="laptop", due="2027-03-10", renewals=0, version=1),
    "C3": dict(user="A", item="camera", due="2027-03-10", renewals=0, version=1),
}
today = "2027-03-05"
drafts = {}
receipts = {}
```

1. Write `lookup(loan_id, signed_in_user)`. Return a copy of the user's loan. Refuse missing and foreign loans.
2. Write `prepare(loan_id, signed_in_user)`. Require a laptop with zero previous renewals and a future due date. Use `date.fromisoformat` and `timedelta(days=7)`. Save a draft with the ID, owner, version, old date and proposed date. Return a new draft ID and the dates for display. Keep the loan unchanged.
3. Display “Extend L7 from March 10 to March 17?” and require an explicit yes. On cancellation, discard the draft.
4. Write `confirm(draft_id, signed_in_user)`. Check the owner first. Return a previously saved receipt on an identical retry. Otherwise re-read the loan, repeat eligibility checks, require the same version and old date, then update the loan and record the receipt. Increment the version and renewal count.
5. Keep the demonstration single-process. A real concurrent implementation needs a database transaction and a unique receipt key. Two dictionary writes can be interrupted.

## Test each row on fresh state

| Situation | Expected outcome |
|---|---|
| A prepares L7 | A draft exists, due date unchanged |
| A confirms L7 twice with the same draft | One extension, identical receipts |
| B submits A's draft | Refusal, no receipt disclosure |
| A prepares C3 | No draft |
| A tries again after renewal with a new draft | Refusal |
| The loan version changes before confirmation | Stale draft, request fresh review |
| The due date passes between steps | Refusal |

**Extension.** Implement the same operation with SQLite. Simulate an exception between updating the loan and recording the receipt. Verify that the transaction rolls back both operations. Then compare a fixed workflow with a model that chooses between two read-only tools. Count wasted calls and stop each run after three calls.
