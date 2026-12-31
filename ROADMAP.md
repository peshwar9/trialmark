# Roadmap

Trialmark is guided by four habits the tool already practises. Test on your own cases. Fix
the pass mark before you see the results. Repeat each run, because models are not
consistent. Keep a record anyone can check.

Items on this roadmap come from problems practitioners describe in public: engineering
leaders, AI engineers, and risk teams in banks and insurance. Demos pass, then agents
quietly drift weeks later. The same input does not give the same output, so one run proves
little: a 90% success rate on each run still leaves about a 35% chance of passing ten runs
in a row. Risk teams need evidence they can inspect. A correct-looking answer can come from
the wrong process. Acceptance targets move after people see the numbers. A vendor model
update can break every app built on it at once. Teams can show that a person was in the
loop, and still cannot show that the person would have caught the error.

Trialmark claims only what it supports today. Each case is one input and one output.
Multi-turn conversations and tool calls are not supported yet. Reports are text, Markdown
or JSON. Fingerprints catch accidental changes; signed records are planned.

The GitHub milestones are [Agent Testing Release](https://github.com/peshwar9/trialmark/milestone/1),
[Next](https://github.com/peshwar9/trialmark/milestone/2) and
[Later](https://github.com/peshwar9/trialmark/milestone/3).

## Agent Testing Release

This milestone makes "tests agents" an honest claim. A single-turn test cannot show whether
an agent that holds a conversation and calls tools actually works.

**[#10 Support multi-turn conversations with mocked tools](https://github.com/peshwar9/trialmark/issues/10)**
Each case today is one input and one output, while real agents take several turns and call
tools. This work adds scripted follow-up messages, mocked tools with fixed results, and a
transcript in the run record. It sits first because later process checks need those
transcripts.

**[#2 Check the agent's process, not just its final answer](https://github.com/peshwar9/trialmark/issues/2)**
An agent can reach a correct-looking answer by calling the wrong tool, skipping
instructions, or taking a polite but wrong action. Checks on the final answer pass those
runs. This item scores the steps as well as the outcome. It needs the transcripts from #10.

**[#6 Set pass rates by severity](https://github.com/peshwar9/trialmark/issues/6)**
One overall score hides very different failures. Two awkward explanations and two
unauthorised refunds can produce the same score. Each check would carry a severity and its
own required pass rate, so a single critical failure fails the case.

**[#5 Lock the acceptance spec before testing starts](https://github.com/peshwar9/trialmark/issues/5)**
Once stakeholders see early results, they move the goalposts, and a team can keep
re-running until a test happens to pass. The pass mark is already hashed and timestamped
(`pass_mark_hash`, `pass_mark_set_at`), and the test set is hashed too. This item goes
further: a versioned spec covering the repeat count, release-blocking failures and, once
#2 lands, expected tool calls.

## Next

These items reuse the run records Trialmark already writes. One run can already test
several models on the same test set and pass mark, with repeats, and record accuracy, cost
and time for each.

**[#3 Compare two models side by side on the same frozen test set](https://github.com/peshwar9/trialmark/issues/3)**
When a cheaper or newer model appears, teams cannot tell whether switching is safe. A
vendor update can also break every app built on that model at once. A comparison report
would show per-case differences in consistency, accuracy, cost and latency, including
against an earlier run record.

**[#7 Detect drift against a launch baseline](https://github.com/peshwar9/trialmark/issues/7)**
Agents often pass at launch and then slowly get worse, with no error or alert, so problems
surface later through complaints. Each case's normal pass rate and spread would be recorded
at launch, the frozen set re-run on a schedule, and cases that leave that band flagged.
The deployment guide already describes scheduled reruns that keep each record; this item
adds the baseline and the alert.

## Later

Compliance mapping and generated cases wait until the evidence base exists: a locked spec,
severity-aware scoring, comparison and drift records.

**[#4 Map readiness reports to RBI model-risk guidance](https://github.com/peshwar9/trialmark/issues/4)**
Indian bank risk teams need evidence that lines up with RBI's 2026 model-risk management
guidance before they will sign off on an AI system. An export would tag results to those
expectations. It builds on the evidence from #5, #6 and #7. Planned for Trialmark
Enterprise.

**[#8 Generate variation and red-team cases from a seed case](https://github.com/peshwar9/trialmark/issues/8)**
Behaviour needs to hold when users rephrase, leave out information, or try to push the
agent past its limits, and writing every variant by hand does not scale. One seed would
produce reviewed variants that share the same expected policy outcome and run under the
same pass mark.

**[#9 Planted fault cases for human reviewers](https://github.com/peshwar9/trialmark/issues/9)**
Teams can show that a person reviewed the agent's output, and still cannot show that the
reviewer would have caught a mistake. Known-bad outputs would be mixed into review queues,
and the report would show the catch rate for each model version. `trialmark judge-check`
already asks a person to grade a blind sample against the judge; this item is about
reviewers catching planted faults in the agent's work.

## Why this order

Making "tests agents" an honest claim comes first. Comparison and drift then reuse the run
records. Compliance mapping and generated cases come once that evidence base exists.

## How to influence the roadmap

Open a [GitHub issue](https://github.com/peshwar9/trialmark/issues) with the problem you
hit, and say what evidence would settle it.
