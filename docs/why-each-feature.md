# Why each feature

This page lists what Trialmark supports today, and why each piece is there. The design
decisions behind the tool are in [What makes Trialmark different](design.md). Planned work
is in the [roadmap](../ROADMAP.md). Today Trialmark tests single-turn AI systems, such as
RAG Q&A, extraction and classification. Each case is one input and one output.
Conversations, tool-calling agents and multi-agent pipelines are not built yet. Agent
testing is in progress.

For each feature: what it does, who has the problem, the problem in their words, and how
the feature answers it.

## The core

These parts stay the same for every kind of task. [Architecture](../ARCHITECTURE.md) says
how a run flows.

**Pass mark fixed and hashed before the results.** The rule is written in the
configuration, hashed, and stored with the time it was set, before any model is called.
Who: business owner, and risk and compliance reviewer. Problem: "Once we see the numbers,
someone will move the bar." Answer: the record shows which rule the run was judged
against. See [design.md](design.md#1-the-decision-is-registered-before-the-results-exist).

**Test set hashed.** The cases are hashed, so a rerun can prove it used the same questions.
Who: developer, and risk and compliance reviewer. Problem: "I cannot tell whether this
report used the same cases as last time." Answer: the hash covers the cases, not the name
or version of the set.

**Repeats.** Every model answers every case several times. The report shows the mean and
the range across repeats.
Who: developer, and business owner. Problem: "The same input does not give the same
output, so one run proves nothing." Answer: a difference inside the range is treated as no
difference. A 90% success rate on each run still leaves about a 35% chance of passing ten
runs in a row.

**Per-tag breakdown.** Cases can carry tags, such as "simple fact" or "needs several
parts". `--by-tag` shows the scores for each tag.
Who: business owner. Problem: "The overall score looks fine, but I do not know where it
slips." Answer: a cheap model is often as good as an expensive one on easy cases and worse
on hard ones.

**Cost and time.** Each result records cost, tokens and time. The report shows cost per
100 cases and median time.
Who: business owner. Problem: "A bigger model is usually more accurate, but is the cheaper
one good enough, and what will it cost?" Answer: accuracy, cost and speed sit side by side,
and the pass mark can choose the cheapest or the fastest model that passes.

**Cost estimate that spends nothing.** `trialmark run` prints the plan and an estimated
bill. Models are called only when you add `--yes`. `--limit` and `--only` run part of the
set.
Who: developer. Problem: "I do not want a first run to spend money before I have seen the
plan." Answer: the estimate spends nothing. The record holds what was actually spent.

**A model with a failed call cannot pass.** A call that errors is recorded, scored zero,
and leaves that model's scores incomplete.
Who: developer. Problem: "A run that dropped half the cases should not look like a pass."
Answer: incomplete results count as a failure.

**Reproducible run record.** Every run saves one file: the test set hash, the models and
settings, the pass mark and its hash, the judge, the plugins, and every answer with its
cost.
Who: risk and compliance reviewer. Problem: "Risk teams need evidence they can inspect."
Answer: a colleague can check what was tested and how it was marked. Fingerprints catch
accidental changes. Signed records are planned. See
[design.md](design.md#4-a-record-built-to-be-checked-by-someone-else).

**The CI gate.** `trialmark gate` exits 0 if a named model meets the pass mark, and 1 if
not. `--test-set` also fails if the run used a different test set.
Who: developer. Problem: "A model switch should not land unless it meets the rule we
wrote down." Answer: the pipeline can refuse the change.

**JSON Schema for every format.** `trialmark schema` prints the schema of the test set,
the pass mark and the run record.
Who: developer. Problem: "I need another tool to read these files without guessing the
shape." Answer: the formats are published schemas.

**Plugins.** Runners, scorers, loaders and report writers can be added without forking
Trialmark. `trialmark plugins` lists what is installed.
Who: developer. Problem: "Our model, or our way of marking, is not one of the built-in
ones." Answer: a new task or model is a plugin. See
[design.md](design.md#2-one-decision-method-for-every-task-only-the-marking-changes).

**Testing your own system.** The `python` runner calls a function of yours and marks the
answer it returns.
Who: developer. Problem: "Our app retrieves documents, or does more than call a model. A
bare-model test is not the system we ship." Answer: Trialmark tests the whole function.
It still marks one output per case.

**Judge check.** `trialmark judge-check` gives a person a blind sample of answers to
grade, then reports how often they agreed with the judge.
Who: developer, and risk and compliance reviewer. Problem: "A model is marking the
answers. How do I know the marks are right?" Answer: agreement is measured before the
judge is trusted.

## Scorers for each supported kind of system

How each scorer is set up is in [What you can test](tasks.md). The kinds of system, with
what is planned, are in [What Trialmark tests](tasks.md#what-trialmark-tests).

**Q&A and retrieval: the `judge` scorer.** A judge model compares each answer with the
reference and marks `correct`, `partial` and `declined`. When it is given the documents,
it also marks `grounded`.
Who: business owner, and risk and compliance reviewer. Problem: "The answer looks fluent.
Did it stick to our documents, and did it say it did not know when the documents do not
say?" Answer: groundedness is scored when the documents are given. A correct decline is a
correct answer. `declined` flags an answer that declined when that was not correct. The
`qa` starter tags questions by kind, so `--by-tag` shows results by question type.

**Extraction: the `fields` and `json-schema` scorers.** `fields` marks the share of fields
right. `json-schema` checks that the answer is JSON of the required shape.
Who: developer, and business owner. Problem: "A missing invoice total is a different
failure from a reply that is not JSON at all." Answer: the report shows per-field accuracy
and whether the shape matched. The `extraction` starter uses both.

**Classification: the `label` scorer and `trialmark confusion`.** The label is checked
against the reference. Confusion then gives precision and recall for each category.
Who: business owner. Problem: "Overall accuracy hides which categories the model mixes
up." Answer: the label check scores each case. Confusion shows which labels were mistaken
for which. The `classification` starter uses the label scorer.

**Calculating: the `number` scorer.** The number in the answer is compared with the
reference, within a relative or absolute tolerance. A `marker` such as `Answer:` lets the
model show its working first.
Who: developer. Problem: "The first number in the working is not the answer, and a figure
can be a fraction out." Answer: the scorer reads the marked number and applies the
tolerance. The `calculation` starter uses this.

**Summarising: the `checklist` scorer.** A judge marks each checklist item met or not met.
Who: business owner. Problem: "There is no single right summary, but I still need to know
whether it covered what we asked." Answer: the report shows the share of items met, and
which items were missed. The `summarisation` starter uses this.

**Exact match.** The output is compared with the reference, ignoring case and punctuation
by default.
Who: developer. Problem: "For a short answer such as a date, a judge is more than we
need." Answer: exact match costs nothing and needs no judge.

## What this page does not cover

Confidence intervals, self-consistency scores, per-segment approval, comparison reports,
drift alerts, agent transcripts and multi-agent tracing are planned. They are listed on
the [roadmap](../ROADMAP.md).
