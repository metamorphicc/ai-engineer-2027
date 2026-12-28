"""A local lab notebook. No accounts, remote calls or generated grades."""
import argparse
from pathlib import Path

WORK = Path(__file__).resolve().parent / "work"
LABS = [
    ("Python and Git", "Show how you would reproduce the camera error from a clean checkout."),
    ("Data and SQL", "Which records should never reach the user? Show the query and its result."),
    ("Scoring", "Explain the winning document and give one weakness of the score."),
    ("Evaluation", "Which cases changed with your cutoff? Show both numerators and denominators."),
    ("Model contracts", "Show three inputs your parser must reject and their tests."),
    ("Semantic retrieval", "Which questions benefit from semantic search? Include an observed miss."),
    ("Model selection", "Compare options on the same inputs. Identify measured and unmeasured results."),
    ("Tool use", "Trace a proposed action through validation to a human decision."),
    ("Serving", "Provide a successful response and two different failure responses."),
    ("Operations", "Reproduce a failure and demonstrate recovery."),
    ("Independent project", "What did your held-out questions reveal after you froze the system?"),
    ("Portfolio", "Link your reproduction steps, results, design decision and next experiment."),
]
FIELDS = ("What I built", "Evidence", "What broke", "My decision")


def path_for(index):
    return WORK / f"{index:02}.md"


def missing(index):
    path = path_for(index)
    if not path.exists():
        return list(FIELDS)
    parts = path.read_text(encoding="utf-8-sig").split("\n## ")[1:]
    notes = dict((p.partition("\n")[0].strip(), p.partition("\n")[2].strip())
                 for p in parts)
    return [field for field in FIELDS if not notes.get(field)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["start", "status"])
    args = parser.parse_args()
    for i, (title, question) in enumerate(LABS, 1):
        gaps = missing(i)
        if args.command == "status":
            print(f"{i:02}  {'open ' if gaps else 'noted'}  {title}")
        elif gaps:
            WORK.mkdir(exist_ok=True)
            dest = path_for(i)
            if not dest.exists():
                with dest.open("x", encoding="utf-8") as file:
                    file.write(f"# {i:02} / {title}\n\n{question}\n")
                    for field in FIELDS:
                        file.write(f"\n## {field}\n\n")
            print(f"Week {i:02} / {title}\n{question}\nSee README.md and edit work/{dest.name}")
            print("Still blank: " + ", ".join(gaps))
            break
    else:
        if args.command == "start":
            print("All entries have notes. Ask a peer to reproduce your project.")


if __name__ == "__main__":
    main()
