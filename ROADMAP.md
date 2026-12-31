# Roadmap

Trialmark is guided by four habits the tool already practises. Test on your own cases. Fix
the pass mark before you see the results. Repeat each run, because models are not
consistent. Keep a record anyone can check.

Items on this roadmap come from problems practitioners describe in public: engineering
leaders, AI engineers, and risk teams in banks and insurance. Bank risk teams reading
RBI's 2026 model-risk management guidance are one source. Trialmark aims to produce
evidence for independent validators, not to make anyone compliant.

Demos pass, then agents quietly drift weeks later. The same input does not give the same
output, so one run proves little: a 90% success rate on each run still leaves about a 35%
chance of passing ten runs in a row. Risk teams need evidence they can inspect. A
correct-looking answer can come from the wrong process. Acceptance targets move after
people see the numbers. A vendor update can break every app built on that model at once.

Trialmark claims only what it supports today. Each case is one input and one output.
Multi-turn conversations and tool calls are not supported yet. Reports are text, Markdown
or JSON. Fingerprints catch accidental changes; signed records are planned. What is built
today, and why, is in [Why each feature](docs/why-each-feature.md).

The GitHub milestones are [Agent Testing Release](https://github.com/peshwar9/trialmark/milestone/1),
[Next](https://github.com/peshwar9/trialmark/milestone/2) and
[Later](https://github.com/peshwar9/trialmark/milestone/3).

## Agent Testing Release

This milestone makes "tests agents" an honest claim. A single-turn test cannot show
whether an agent that calls tools actually works.

**[#10 Support multi-turn conversations with mocked tools](https://github.com/peshwar9/trialmark/issues/10)**
Each case today is one input and one output, while real agents take several turns and call
tools. This work adds scripted follow-ups, mocked tools, and a transcript in the run
record. It sits first because later process checks need those transcripts.

**[#2 Check the agent's process, not just its final answer](https://github.com/peshwar9/trialmark/issues/2)**
An agent can reach a correct-looking answer by calling the wrong tool, skipping
instructions, or taking a polite but wrong action. This item scores the steps as well as
the outcome, including whether the agent stops at an action limit and asks for approval.
It needs the transcripts from #10, and a check that every action is in that transcript.

**[#6 Set pass rates by severity](https://github.com/peshwar9/trialmark/issues/6)**
One overall score hides very different failures. Two awkward explanations and two
unauthorised refunds can produce the same score. Each check would carry a severity and its
own required pass rate, so a single critical failure fails the case.

**[#5 Lock the acceptance spec before testing starts](https://github.com/peshwar9/trialmark/issues/5)**
Once stakeholders see early results, they move the goalposts, and a team can keep
re-running until a test happens to pass. The pass mark is already hashed and timestamped
(`pass_mark_hash`, `pass_mark_set_at`), and the test set is hashed too. This item goes
further: a versioned spec covering the repeat count, release-blocking failures, the pinned
model version, and, once #2 lands, expected tool calls.

**[#17 Built-in HTTP runner for agents served as a service](https://github.com/peshwar9/trialmark/issues/17)**
Trialmark is meant to be framework-agnostic: it tests your system through a small adapter,
so it can work with whatever agent framework or runtime you use. Today anything beyond the
built-in OpenAI and Anthropic runners needs a Python adapter. Many agents run as a service
behind an HTTP endpoint. This item adds a built-in `http` runner, so an agent served over
HTTP can be tested from configuration alone, with no Python code. Once #10 lands, the same
runner can carry a session across turns and read tool calls when the service returns them.

## Next

These items reuse the run records Trialmark already writes. One run can already compare
several models, with repeats, and results can already be broken down by tag.

**[#3 Compare two models side by side on the same frozen test set](https://github.com/peshwar9/trialmark/issues/3)**
When a cheaper or newer model appears, teams cannot tell whether switching is safe. A
vendor update can also break every app built on that model at once. A comparison report
would show per-case differences, including against an earlier run record. Suites that
share a vendor or model could be grouped and rerun together after an update.

**[#7 Detect drift against a launch baseline](https://github.com/peshwar9/trialmark/issues/7)**
Agents often pass at launch and then slowly get worse, with no error or alert. Each case's
normal pass rate and spread would be recorded on the approval run, the frozen set re-run
on a schedule, and amber and red trip wires would name the action to take. The deployment
guide already describes scheduled reruns that keep each record.

**[#12 Report confidence intervals and allow pass marks on the bound](https://github.com/peshwar9/trialmark/issues/12)**
A pass rate from a small test set can look good by luck. Four errors in 1,000 is 0.4%, but
the 95% upper bound is about 1.0%. Reports already show the mean and the range across
repeats. This item adds a confidence interval on each rate, and lets the pass mark sit on
the bound.

**[#13 Measure self-consistency and confidence calibration](https://github.com/peshwar9/trialmark/issues/13)**
Models do not answer the same way every time. A classifier can give three different
categories in five runs on the same complaint. Every case already runs several times, so
the raw data is in each record. This item scores how often repeats give the same answer,
and, when a runner returns a confidence, whether that confidence is calibrated.

**[#14 Approve a model per segment, not just overall](https://github.com/peshwar9/trialmark/issues/14)**
A model approved on one segment can later be used on another it was never tested on.
Results are already broken down by tag. This item lets the pass mark apply per tag, and
records the approved scope.

**[#15 Test multi-agent pipelines and trace failures to the agent that caused them](https://github.com/peshwar9/trialmark/issues/15)**
When several specialist agents feed one agent that makes the final call, a wrong final
answer does not show which agent went wrong first. This item records each agent's output,
scores per-agent consistency, and traces a failure to the agent that caused it. It needs
the transcripts from #10 and the process checks from #2.

## Later

Compliance mapping and generated cases wait until the evidence base exists: a locked spec,
severity-aware scoring, comparison, drift records, confidence bounds, consistency and
approved scope.

**[#4 Map readiness reports to RBI model-risk guidance](https://github.com/peshwar9/trialmark/issues/4)**
Indian bank risk teams need evidence that lines up with RBI's 2026 model-risk management
guidance before they will sign off on an AI system. An export would map Section B, paras
48 to 59, to the Trialmark evidence for each paragraph. It builds on the earlier items.
Planned for Trialmark Enterprise, as evidence for independent validators.

**[#8 Generate variation and red-team cases from a seed case](https://github.com/peshwar9/trialmark/issues/8)**
Behaviour needs to hold when users rephrase, leave out information, or try to push the
agent past its limits, and writing every variant by hand does not scale. One seed would
produce reviewed variants. The report would show attack success rate by type, with
personal-data leakage as its own metric.

**[#9 Planted fault cases for human reviewers](https://github.com/peshwar9/trialmark/issues/9)**
Teams can show that a person reviewed the agent's output, and still cannot show that the
reviewer would have caught a mistake. Known-bad outputs would be mixed into review queues,
early and late in a shift. Planted cases test the control. `trialmark judge-check` already
asks a person to grade a blind sample.

## Why this order

Making "tests agents" an honest claim comes first. Comparison, drift, confidence bounds,
consistency and per-segment approval then reuse the run records. Compliance mapping and
generated cases come once that evidence base exists.

## How to influence the roadmap

Open a [GitHub issue](https://github.com/peshwar9/trialmark/issues) with the problem you
hit, and say what evidence would settle it.
