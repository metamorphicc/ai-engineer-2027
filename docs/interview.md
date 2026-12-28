# From the project to the interview

## Pick the job before the second project

Read five current job descriptions you would actually apply to. Record the team, product, recurring tasks, required experience and one piece of evidence you could show. Separate hard requirements from wish lists.

| If the work centers on… | Spend the next two weeks on… | Bring to the interview |
|---|---|---|
| Applications using language models | User feedback, retrieval and structured outputs | A short demo with a wrong answer you fixed |
| Training and improving models | Data splits, baselines, optimization and error slices | A reproducible training run and learning curves |
| Inference infrastructure | Batching, queues, memory and reliability | A load report under two traffic patterns |
| Evaluation | Label instructions, disagreements and coverage | A rubric, double-labeled sample and failure taxonomy |

Use the table to choose a direction. A title alone tells you very little about the actual work.

## Your independent project

Choose something narrow enough for a second person to evaluate. Here are three examples.

- **Version-aware help for a Python library.** Ask the same question about two releases. Measure how often the answer quotes the wrong edition. Return a link to the relevant paragraph.
- **Maintenance request routing.** Use invented tickets and a short routing manual. Compare a keyword rule with a learned classifier. Track urgent tickets sent to the wrong queue. Keep human review for uncertain cases.
- **Meeting action review.** Write fictional transcripts containing proposals, decisions and cancellations. Extract assignee and due date only when explicitly stated. Include the supporting line for every field. Measure invented assignments.

## The README a reviewer needs

Put a working command near the top. Under it include one input, one output and one limitation. Then supply:

1. Who has the problem, how they handle it today and why mistakes matter.
2. Data origin, license, labels and the boundary between development and held-out examples.
3. A diagram that identifies where a model can influence the result.
4. A baseline, your change, sample sizes, failure counts, latency and cost assumptions.
5. A hard example where your solution got worse and your next experiment.
6. Exact setup, test command, model version and fallback if the model is unavailable.
7. A short contribution statement identifying starter code and your own work.

A useful résumé sentence has three parts: “Built [specific task] for [user]. Changed [measured outcome] from [baseline] to [result] on [sample]. Kept [constraint] within [observed bound].” Drop any clause you cannot substantiate.

## Three minutes on screen

| Time | Show | Explain |
|---|---|---|
| 0:00–0:40 | A request and the old output | What the user needed |
| 0:40–1:20 | A trace and source | Where the first wrong decision happened |
| 1:20–2:10 | The change and paired results | What improved and what regressed |
| 2:10–2:40 | A failure you kept | Why a higher score was insufficient |
| 2:40–3:00 | The release decision | What evidence would change your mind |

## Practice questions

Answer each in plain English. Then show the file or measurement supporting your answer.

- If I remove the model, which user requests stop working?
- A quote is perfectly accurate. How can the answer still be wrong?
- Why does a new document change the score of an existing document?
- The correct document is absent from the top three. Which component would you work on first?
- Your model refused every question today. Which metric would mistakenly improve?
- What data did you see while choosing a threshold?
- When would you collect more labels instead of switching models?
- What happens if a tool commits a change and the response disappears?
- Where is the boundary between model suggestions and user authority?
- What would break first at ten times the traffic? How would you measure it?

## A final review

Ask a friend to run the project without a call. Watch where they get stuck. Fix the documentation. Practice explaining one technical choice to a product manager and then to an engineer. When applying, link directly to the result that matches the team's work.
