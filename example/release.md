# Release review · Desk

**Decision: keep Desk in the lab.** The current-only filter fixes expired answers. The score cutoff still lets a price question through.

## Evidence

Run `python desk.py eval --details` on the unmodified example.

```text
run           correct declined miss wrong unsupported error
all editions        9        5    0     3           1     0
  Q01  wrong        expected CAM-2  got CAM-1
  Q02  wrong        expected CAM-2  got CAM-1
  Q11  wrong        expected LAP-1  got CAM-2
  Q15  unsupported  expected -      got CAM-2
current            11        5    1     0           1     0
  Q11  miss         expected LAP-1  got -
  Q15  unsupported  expected -      got CAM-2
```

The baseline searches all editions and accepts any positive score. The current run filters before scoring **and** requires 0.19. To isolate the first change, run `python desk.py eval --cutoff 0 --details` and compare the two rows.

- **Q01 and Q02:** the best-matching edition was retired. Excluding old records repairs both.
- **Q11:** the user says “notebook computer.” The best current scores tie at 0.1036. Declining avoids the incorrect camera answer, but the user still needs LAP-1.
- **Q15:** the user asks for a price. The deadline is a real quote that fails to answer the question.

## A change that looked ready

```bash
python desk.py eval --cutoff 0.35 --details
python desk.py ask "What does a camera cost?" --cutoff 0.35
python desk.py ask "How much does a camera loan cost?" --cutoff 0.35
```

The first command reports **17 correct decisions out of 18**, counting correct refusals. The second declines at 0.3483. The third quotes the three-day deadline at 0.3695. Adding “loan” makes an irrelevant answer look stronger. This follow-up question was written after inspecting the original results. It is a regression candidate, not an independent test set.

## Next change

Label policies by the question they answer, such as duration, renewal or price. Add separate tests for “How long can I borrow it?” and “How much does borrowing it cost?” Measure both wrong replies and unnecessary refusals. Keep the 0.19 version as a reproducible point of comparison.

A librarian should hand us fresh questions before we consider any public pilot. Until then, the system is useful for demonstrating retrieval, failure analysis and evaluation. No real library uses are assumed.
