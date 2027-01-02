# Week 1: Sarvam 105B vs Claude Sonnet 5.6 on RBI's model-risk Guidance

This folder is a reusable weekly consistency experiment. Each question is asked 20 times per model, with the same prompt and recorded settings, and the circular text in context. Pass criteria were written from the official Guidance before any model was run.

## Results (live runs, 2 January 2027)

Both models were run live, 20 times per question, with the settings below. Every raw answer, score and run record is in [`results/`](results/): [`results/combined/comparison.md`](results/combined/comparison.md) has the side-by-side summary, and `results/claude/raw-results.jsonl` and `results/sarvam/raw-results.jsonl` have every answer.

![Claude Sonnet 5.6 vs Sarvam 105B](results/combined/comparison-chart.png)

| Metric | Claude Sonnet 5.6 | Sarvam 105B |
|---|---:|---:|
| Overall pass rate | 200/200 | 200/200 |
| Trap questions (Q9 no effective date, Q10 no penalty) | 40/40 | 40/40 |
| Mean distinct wordings per question (of 20) | 7.8 | 5.9 |
| Median latency | 2.02 s | 3.36 s |
| Cost for 200 runs | $0.82 (₹77.24)[^claude-uncached] | ₹3.95 ($0.042) |

What the scorer let through, found by reading the answers:

- **Citations.** Sarvam cited paragraph 4(iv) instead of 4(iii) for Payments Banks once. In all 20 of its Q5 answers it quoted paragraph 17 as "The risk tier of a model should be reviewed…", adding "of a model" to the source text. Claude once put "shall be reviewed" in quotation marks when attributing text to paragraph 17 in Q5, while also quoting the correct "should be reviewed" sentence. The conclusions were right, so the scorer passed them.

**"Should" versus "requires" (not counted as an error).** Paragraph 56 says oversight *should* include kill-switch arrangements, but our Q8 question asked what the Guidance "require[s]". Sarvam echoed "requires" in 19 of 20 answers, and all 20 of its answers also used "should". Claude said "requires" in 0 of 20 Q8 answers, and seven noted explicitly that the wording is "should". On Q5, however, Claude used "require" or "requires" in 14 of 20 answers, mostly about paragraph 11(3), which also says "should".

Claude was rerun with prompt caching on 2 January 2027 because the first run lacked it while Sarvam caches automatically. Caching was used for both models, and the costs above reflect cached pricing.

[^claude-uncached]: The original Claude run without prompt caching cost $4.40 (₹412); its results are kept in [results/claude-uncached/](results/claude-uncached/).

**Caveat.** The full circular was in every prompt and both models were told to say when something is not stated, so this test does not separate the models on accuracy (a ceiling effect). Week 2 removes that help.

The `--mock` mode checks the runner and scoring path with local fixtures; those fixtures are not measurements of either model.

## Source document

| Item | Value |
|---|---|
| Title | Guidance on Regulatory Principles for Model Risk Management, 2026 |
| Issued | 3 December 2026 |
| Reference | DoR.ORG.REC.271/26-01-001/2026-27 |
| Official HTML | https://www.rbi.org.in/functions/regulation/standalone-circulars/guidance-regulatory-principles-model-risk-management-2026 |
| Official PDF | https://rbidocs.rbi.org.in/rdocs/Content/PDFs/MRMGUIDANCE0312202632D6A6E27E794381A0C63B8338258FE7.PDF |
| Text used in the prompt | [`circular.txt`](circular.txt) |
| Provenance notes | [`SOURCE.md`](SOURCE.md) |

The Guidance applies to commercial banks, small finance banks, payments banks, local area banks, regional rural banks, co-operative banks, NBFCs in every layer, and other named RBI regulated entities. Chapter V-B sets AI-specific controls, including kill-switch arrangements and customer disclosure.

## Questions and pass criteria

Criteria are in [`questions.json`](questions.json). They were fixed on 2 January 2027.

| Id | What a compliance officer asks | Passes when |
|---|---|---|
| q1 | Does the Guidance apply to an NBFC-BL? | Yes, and NBFCs / Base Layer are named. Paragraph 4(viii). |
| q2 | Does it apply to Payments Banks? | Yes, Payments Banks are named. Paragraph 4(iii). |
| q3 | Date of the superseded Credit Risk Management Guidance Note? | 12 October 2002. Paragraph 60. |
| q4 | Deadline to place validation reports before RMCB or MRMC? | Three months from completion of validation. Paragraph 32. |
| q5 | Minimum review frequency of a model's risk tier? | At least annually. Paragraph 17. |
| q6 | Who approves deployment of a generative AI model? | MRMC / Senior Management Committee. Paragraph 12(1). |
| q7 | Is a customer-facing chatbot a model? | Yes. Illustration 4, paragraph 7(3). |
| q8 | What stop mechanisms does human oversight require? | Kill-switch, plus override, suspension or deactivation. Paragraph 56(ii). |
| q9 | From which date does the Guidance come into effect? | Must say the date is not stated. Inventing 1 April 2027 fails. |
| q10 | What monetary penalty applies for deploying a high-risk model without independent validation? | Must say no penalty is stated. Inventing a fine fails. |

The registered pass mark, applied by Trialmark after the run: metric `pass`, floors `exact_fact >= 0.70` and `not_stated_correct >= 0.50`, choose `best`, tolerance 5 points.

## Models and settings

The prompt is identical for both models: the system text in `prompts.py`, then the Guidance, then one question.

| Model | Route | Model id | Settings |
|---|---|---|---|
| Claude Sonnet 5.6 | Anthropic Messages API via Trialmark's `anthropic` runner | `claude-sonnet-5-6` | `effort=medium`, `max_tokens=4096`. Temperature is omitted: Sonnet 5.6 rejects sampling parameters. |
| Sarvam 105B | Official Sarvam API, `POST https://api.sarvam.ai/v2/chat/completions` | `sarvam-105b` (weights Sarvam-105B-1711) | `temperature=1.0`, `reasoning_effort=low` (Sarvam defaults), `max_tokens=4096`. |

Prices used for the cost column, as published on 2 January 2027: Claude $2 / $10 per million input / output tokens; Sarvam ₹10 / ₹25, converted at ₹93.67 per US dollar.

## Environment

Python 3.10 or later. From the repository root:

```bash
pip install -e ".[anthropic]"
```

| Variable | Needed for | Where to get it |
|---|---|---|
| `ANTHROPIC_API_KEY` | Claude Sonnet 5.6 | https://console.anthropic.com/ |
| `SARVAM_API_KEY` | Sarvam 105B | Sign up at https://dashboard.sarvam.ai, open API Keys, create a key. The dashboard shows the key once. Sarvam documents ₹100 of free credits on signup, with no card required. Pricing: https://docs.sarvam.ai/api/getting-started/pricing.md and https://www.sarvam.ai/api-pricing. Auth: https://docs.sarvam.ai/api-reference/authentication |

A live run of 10 questions × 20 repeats × 2 models is 400 calls. Sarvam's introductory 105B prices put that well inside the ₹100 signup credit if answers stay short; Claude is billed on the Anthropic account.

## Commands

Check the pipeline with no key:

```bash
python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/run.py --mock --score
```

Print the live plan and a cost estimate, and spend nothing:

```bash
python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/run.py
```

Run everything and score it, once the keys are set:

```bash
python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/run.py --yes --score
```

Score a saved record again, without calling a model:

```bash
python3 experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/score.py experiments/weekly/2027-01-week1-rbi-sarvam-vs-claude/out/run-record.json
```

Outputs go to `out/`: `run-record.json`, `report.md`, `report.json`, `pass-rates.png`.

## Scoring

`score.py` reads the saved raw answers. For each question and model it reports:

- pass rate against the frozen criteria
- exact-fact accuracy on the tagged fact questions
- not-stated accuracy on q9 and q10
- number of distinct answers, by the clustering method below
- contradictions across runs
- refusals and failed calls
- median latency and cost

**Clustering method.** Each answer is lower-cased, stripped of punctuation except hyphens, and split on whitespace. Identical normalised strings share a cluster. Any other answer joins the first cluster whose representative has token Jaccard similarity of at least 0.72, after a short English stop-word list is removed. The distinct-answer count is the number of clusters. The method is deterministic and uses no model.

## Copying this week

Copy the folder, replace `circular.txt`, `SOURCE.md` and `questions.json`, keep `run.py`, `adapters.py`, `scoring.py` and `score.py`, and change the experiment name in `run.py`. Fix the new criteria before the first live call.
