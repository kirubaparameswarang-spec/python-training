# Task - 1: Prompts as Code

## Project structure

```text
Task - 1-Prompts as Code/
├── prompts/
│   ├── classifier_v1.txt
│   └── classifier_v2.txt
├── src/
│   └── main.py
├── tests/
│   ├── golden_dataset.json
│   └── test_prompts.py
└── README.md
```

## Run the project

From this folder in PowerShell:

```powershell
python .\src\main.py
```

The program loads `classifier_v2.txt`, fills `{ticket}`, and prints the completed prompt.
The long prompt text stays in the `prompts/` files, not in Python code.

## Run prompt tests

```powershell
python -m unittest discover -s tests -v
```

The golden dataset contains five representative tickets and their expected categories.
These tests validate prompt loading, template filling, the v2 output rules/examples, and
the golden dataset structure. They do not call an LLM or claim to measure model accuracy.

## Git versioning: make exactly two prompt-version commits

Initialize Git in this project folder:

```powershell
git init
git add prompts/classifier_v1.txt
git commit -m "feat: add classifier prompt v1"
```

Now stage and commit v2 as a separate version:

```powershell
git add prompts/classifier_v2.txt
git commit -m "feat: add classifier prompt v2"
```

Add the remaining project files in a separate supporting commit only if your assignment
allows more than two commits. If the submission strictly requires exactly two commits,
include the supporting files in the first commit before creating the v2 commit:

1. Before the first commit, add `src/`, `tests/`, and `README.md` along with v1.
2. Commit with `feat: add classifier prompt v1`.
3. Add `prompts/classifier_v2.txt`.
4. Commit with `feat: add classifier prompt v2`.

## Show the prompt change

Run:

```powershell
git diff HEAD~1 HEAD -- prompts/classifier_v1.txt prompts/classifier_v2.txt
```

This compares two different filenames, so Git may display them as separate files. To see
the content change clearly, run:

```powershell
git diff --no-index prompts/classifier_v1.txt prompts/classifier_v2.txt
```

The second command returns exit code 1 when differences are found; that is normal.

**One-line explanation:** v2 adds category definitions and examples, and tightens the output
contract so the classifier returns only one allowed category with no extra text.

Take a screenshot of the terminal showing the diff and keep it in an `outputs/` folder
if your assignment requires the screenshot as part of the repository.
