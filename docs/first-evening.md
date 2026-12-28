# Your first evening

A terminal runs a command. An editor changes a file. You need both. Open the extracted project in an editor, open its terminal and run `python --version`. Use Python 3.11 or newer. Try `python3` on macOS or Linux and `py` on Windows if needed.

Run `python study.py start`. Create a file called `work/first.py` in the editor.

```python
import json
from pathlib import Path

path = Path("example/handbook.json")
records = json.loads(path.read_text(encoding="utf-8"))
for record in records:
    if "camera" in record["title"].lower():
        print(record["id"], record["current"], record["text"])
```

Run `python work/first.py` **from the folder containing README.md**. You should see CAM-1, CAM-2 and CAM-3. Each is a dictionary. The outer list holds the ten records. The loop gives you one at a time. The condition chooses which records to print.

## Make your first fix

Before typing anything, predict how many lines will remain if you require `record["current"]`. Change only the condition.

```python
if record["current"] and "camera" in record["title"].lower():
```

Keep the indentation from the original file. Repeat the command. Describe the missing line and why that matters. Now move the loop into a function that takes a search term. Try “camera”, “laptop” and “bicycle”.

## When it breaks

| Symptom | Inspect first |
|---|---|
| Python cannot open the script | Run `pwd` or `Get-Location` and check the folder. |
| FileNotFoundError | Check that the folder contains `example/handbook.json`. |
| KeyError | Print `record.keys()`. Compare the spelling of each key. |
| IndentationError | Use four spaces inside the loop and eight inside the condition. |
| A blank terminal after the command | Print the number of records before the loop. Then inspect the condition. |

Before [week 1](../README.md#01-python-and-git), learn enough Python to explain each line without reading this page. The first three weeks of [CS50P](https://cs50.harvard.edu/python/) are a useful detour if this feels too fast.
