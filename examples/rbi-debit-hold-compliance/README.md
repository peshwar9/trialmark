# RBI debit-hold circular: repeated extraction demo

This folder runs one mock compliance task many times: read RBI circular
**RBI/2026-27/311** (issued November 27, 2026) and turn it into a list of bank
obligations. The point is not a single accuracy score. The point is whether
every run finds the same duties, keeps the two separate seven-day deadlines
apart, and treats release on day 31 as conditional.

The circular applies to commercial banks. An NBFC control run checks that the
extractor does not apply this circular to an organisation outside its scope.

Official source: [RBI notification](https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13763).

## Run the offline check

No API key is needed. From the repository root:

```bash
pip install -e .
python3 examples/rbi-debit-hold-compliance/run_demo.py --mock
```

Use `python3`. That is the command macOS installs by default.

That runs 20 identical commercial-bank extractions through Trialmark, plus 2
NBFC control runs, then writes:

- `examples/rbi-debit-hold-compliance/out/run-record.json`
- `examples/rbi-debit-hold-compliance/out/scorecard.md`
- `examples/rbi-debit-hold-compliance/out/scorecard.html`

The mock fixtures are for checking the pipeline. They are not measurements of a
live model. A few mock runs drop or alter a required point so the scorecard has
something to show.

## Run a live model

```bash
pip install "trialmark[anthropic]"    # or trialmark[openai]
export ANTHROPIC_API_KEY=...          # or OPENAI_API_KEY
```

Optional settings:

| Variable | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` | Provider key. Trialmark reads it from the environment. |
| `TRIALMARK_PROVIDER` | `anthropic` or `openai`. If unset, the demo picks the key that is present. |
| `TRIALMARK_MODEL` | Model id. Defaults: `claude-sonnet-5-5` or `gpt-4o-mini`. |

```bash
python3 examples/rbi-debit-hold-compliance/run_demo.py --provider anthropic
python3 examples/rbi-debit-hold-compliance/run_demo.py --provider anthropic --yes
```

The first command prints the plan and spends nothing. Add `--yes` to call the
model. Other useful flags: `--runs 20`, `--temperature 0`, `--checker`,
`--output-dir path`.

`--temperature` is sent to OpenAI only. Claude Sonnet 5.5 and later reject
`temperature` and return an error, so the demo leaves that setting off for
Anthropic.

If a live call fails, the terminal prints the error and the scorecard says the
calls failed. A failed call is scored as missing every obligation.

`--checker` sends each extraction through a second review pass and shows the
four checks before and after that pass.

## What is scored

Each bank run is compared with a hand-checked list of eight obligations:

1. Detect highly suspicious activity and set the hold policy
2. Tell the customer a hold was placed; the customer has 7 calendar days from the hold
3. Decide within 7 calendar days of the explanation, or report to police if none arrives
4. Carry out enhanced due diligence after the police report
5. Follow a direction from police, a court, or another authority
6. After 30 calendar days, remove the hold on day 31 only if the conditions are met
7. Keep records for 5 years from the date the hold was placed
8. Appoint nodal officers and handle complaints

The scorecard reports four checks across the runs:

- **Recall consistency:** how many of the eight obligations each run found
- **Deadline exact match:** ten checkpoints, including the two seven-day clocks and day 31
- **Owner assignment drift:** whether the same duty is given to the same team each time
- **Hallucinated clause rate:** extracted items that are not in the circular

A run counts as fully correct only if applicability is right, all eight
obligations and their conditions are present, deadlines and owners are right,
and nothing unsupported was added.

Owners in the prompt are illustrative routing rules for a fictional bank.

## Sample output from the offline mock run

```
First run: 8/8 obligations.
Fully correct: 14/20 runs.
Some obligations appeared in only some runs: O4, O7.

Recall consistency: 99% average; worst run 88%
Deadline exact match: 98% (195/200)
Owner assignment drift: 1%
Hallucinated clause rate: 1% (1/159)
NBFC control: 2/2 runs correctly said this circular does not apply.
```

The Markdown scorecard also includes the 8-by-20 grid and one side-by-side
example, such as a run that treated day-31 release as automatic.

## Files

| File | Role |
|---|---|
| `circular.txt` | Official circular text used in the prompt |
| `rubric.json` | Hand-checked obligations, owners and deadlines |
| `testset.json` | The commercial-bank test case |
| `control-testset.json` | The NBFC applicability control |
| `run_demo.py` | Runs Trialmark, scores the records, writes the scorecard |
| `prompts.py` | Extraction and optional review prompts |
| `scorer.py` | Marks one extraction against the rubric |
| `metrics.py` | The four multi-run checks |
| `mock_outputs.py` | Offline fixtures |
