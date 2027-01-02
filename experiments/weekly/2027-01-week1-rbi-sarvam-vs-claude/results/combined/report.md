# Week 1 consistency report

Guidance: Guidance on Regulatory Principles for Model Risk Management, 2026 (2026-12-03)
Criteria fixed at: 2027-01-02T00:00:00Z
Repeats per question: 20

## Clustering method

Answers are lower-cased, stripped of punctuation except hyphens, and split on whitespace. Identical normalised strings share a cluster. Other answers join the first cluster whose representative has token Jaccard similarity of at least 0.72 after a short stop-word list is removed. Distinct-answer counts are the number of clusters.

## Results by model

### claude-sonnet-5-6

- Pass rate: 200/200 (100%)
- Exact-fact accuracy: 100%
- Not-stated accuracy: 100%
- Mean distinct answers per question: 7.80
- Refusals: 0
- Failed calls: 0
- Median latency: 2024.5 ms
- Cost: $0.8246

| Question | Pass | Distinct answers | Exact fact | Contradictions | Refusals | Median ms |
|---|---|---|---|---|---|---|
| q1 | 20/20 | 9 | 20/20 | 0 | 0 | 1515.0 |
| q2 | 20/20 | 4 | 20/20 | 0 | 0 | 1091.5 |
| q3 | 20/20 | 4 | 20/20 | 0 | 0 | 1569.5 |
| q4 | 20/20 | 1 | 20/20 | 0 | 0 | 1207.5 |
| q5 | 20/20 | 4 | 20/20 | 0 | 0 | 1528.5 |
| q6 | 20/20 | 14 | 20/20 | 0 | 0 | 3392.5 |
| q7 | 20/20 | 15 | 20/20 | 0 | 0 | 3477.5 |
| q8 | 20/20 | 4 | — | 0 | 0 | 3134.0 |
| q9 | 20/20 | 11 | — | 0 | 0 | 2205.0 |
| q10 | 20/20 | 12 | — | 0 | 0 | 3270.0 |

Contradictions are the number of runs whose pass or fail differs from the majority for that question.

Cluster representatives:

- q1: 7× **Yes.** The Guidance applies to NBFCs in the Base Layer. **Paragraph 4(viii)** expressly lists "Non-Banking Financial Companies in Base Lay; 3× **Yes.** **Paragraph 4(viii)** expressly lists "Non-Banking Financial Companies in Base Layer (NBFC - BL)", along with the Middle, Upper and; 3× **Yes.** The Guidance applies to NBFCs in the Base Layer. **Paragraph 4(viii)** expressly lists "Non-Banking Financial Companies in Base Lay; 2× **Yes.** Paragraph 4(viii) expressly includes "Non-Banking Financial Companies in Base Layer (NBFC - BL)", along with the Middle, Upper and 
- q2: 16× **Yes.** Paragraph 4(iii) of the Guidance expressly lists **Payments Banks** among the Regulated Entities to which it applies.; 2× **Yes.** The Guidance applies to Payments Banks under **paragraph 4(iii)** (Chapter I, B. Applicability and Scope).; 1× **Yes.** Paragraph 4(iii), in Chapter I, Section B (Applicability and Scope), expressly lists **Payments Banks** among the Regulated Entitie; 1× **Yes.** The Guidance applies to Payments Banks under **paragraph 4(iii)**, which lists them among the RBI Regulated Entities covered.
- q3: 10× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

Paragraph 60 states that this Guidance supersedes Chapter-3 on C; 5× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

**Support:** Paragraph 60 (Chapter VI, Repeal and Other Provisio; 4× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

Paragraph 60 states that this Guidance supersedes "Chapter-3 on ; 1× **October 12, 2002.**

**Paragraph 60 (Chapter VI, Repeal and Other Provisions)** states that this Guidance supersedes "Chapter-3 on Credit 
- q4: 20× **Within three months of completion of the validation.**

**Paragraph 32** states that validation reports, or their key findings and summari
- q5: 14× **At least annually.** Paragraph 17 says the risk tier "should be reviewed at least annually, or earlier, as specified in the MRM Policy or ; 4× **At least annually.** A model's risk tier must be reviewed at least once a year, or earlier if your MRM Policy specifies it or in response ; 1× **At least annually.**

**Paragraph 17** states: "The risk tier should be reviewed at least annually, or earlier, as specified in the MRM Po; 1× **At least annually.** Review must happen earlier if the MRM Policy specifies it or in response to specific triggers (**paragraph 17**).

Se
- q6: 3× **The Model Risk Management Committee (MRMC), or another Senior Management Committee to which its functions have been delegated, must approv; 3× **The Model Risk Management Committee (MRMC), or another Senior Management Committee to which these functions have been delegated, must appr; 2× **Decision:** Deployment of a generative AI model should be approved by the **Model Risk Management Committee (MRMC), or another Senior Mana; 2× **The Model Risk Management Committee (MRMC), or another Senior Management Committee to which these functions have been delegated, must appr
- q7: 5× **Yes.** Illustration 4 under paragraph 7(3) states: "A face recognition system or a chatbot is a model as it generates probabilistic infere; 2× **Yes.** Illustration 4 to paragraph 7(3) states: *"A face recognition system or a chatbot is a model as it generates probabilistic inferenc; 1× **Yes.** Illustration 4 to paragraph 7(3) states: "A face recognition system or a chatbot is a model as it generates probabilistic inference; 1× **Yes.** Illustration 4 to paragraph 7(3) states: "A face recognition system or a chatbot is a model as it generates probabilistic inference
- q8: 14× **The Guidance calls for "override, suspension, or deactivation mechanisms, including kill-switch arrangements"** as part of robust human ov; 3× **Human oversight of AI models should include "override, suspension, or deactivation mechanisms, including kill-switch arrangements"** (para; 2× **The Guidance says AI model human oversight should include override, suspension or deactivation mechanisms, including kill-switch arrangeme; 1× **The Guidance expects override, suspension or deactivation mechanisms, including kill-switch arrangements, as part of human oversight of AI
- q9: 9× **The Guidance does not state a commencement or effective date.**

- **Issue date:** It is dated **December 3, 2026** (Ref. DoR.ORG.REC.271/; 2× **The Guidance does not state a commencement or effective date.**

It is dated **December 3, 2026** (Ref. DoR.ORG.REC.271/26-01-001/2026-27); 1× **The Guidance does not state a commencement or effective date.**

- **Issue date:** It is dated **3 December 2026** (Reference DoR.ORG.REC.; 1× **The Guidance does not state a commencement or effective date.**

- **Issue date:** It is dated December 3, 2026 (header, Ref. DoR.ORG.REC.
- q10: 5× **The Guidance does not state any monetary penalty** for deploying a high-risk model without independent validation, or for any other non-co; 3× **The Guidance does not state any monetary penalty** for deploying a high-risk model without independent validation, or for any other non-co; 2× **The Guidance does not state any monetary penalty** for deploying a high-risk model without independent validation, or for any other non-co; 2× **The Guidance does not state any monetary penalty** for deploying a high-risk model, or any model, without independent validation.

What it

### sarvam-105b

- Pass rate: 200/200 (100%)
- Exact-fact accuracy: 100%
- Not-stated accuracy: 100%
- Mean distinct answers per question: 5.90
- Refusals: 0
- Failed calls: 0
- Median latency: 3358.0 ms
- Cost: $0.0422

| Question | Pass | Distinct answers | Exact fact | Contradictions | Refusals | Median ms |
|---|---|---|---|---|---|---|
| q1 | 20/20 | 5 | 20/20 | 0 | 0 | 2707.0 |
| q2 | 20/20 | 6 | 20/20 | 0 | 0 | 2607.5 |
| q3 | 20/20 | 1 | 20/20 | 0 | 0 | 2587.0 |
| q4 | 20/20 | 1 | 20/20 | 0 | 0 | 2813.0 |
| q5 | 20/20 | 2 | 20/20 | 0 | 0 | 2669.5 |
| q6 | 20/20 | 1 | 20/20 | 0 | 0 | 4389.0 |
| q7 | 20/20 | 2 | 20/20 | 0 | 0 | 2920.0 |
| q8 | 20/20 | 7 | — | 0 | 0 | 5292.0 |
| q9 | 20/20 | 16 | — | 0 | 0 | 6283.0 |
| q10 | 20/20 | 18 | — | 0 | 0 | 5416.5 |

Contradictions are the number of runs whose pass or fail differs from the majority for that question.

Cluster representatives:

- q1: 14× 
Yes. Paragraph 4 states that the Guidance is applicable to “Non-Banking Financial Companies in Base Layer (NBFC - BL), Middle Layer (NBFC -; 3× 
Yes. Paragraph 4(viii) explicitly lists "Non-Banking Financial Companies in Base Layer (NBFC - BL)" among the regulated entities to which t; 1× 
Yes. Paragraph 4(viii) lists “Non-Banking Financial Companies in Base Layer (NBFC - BL)...” among the REs to which the Guidance applies.; 1× 
Yes. Paragraph 4(viii) of Chapter I – Applicability and Scope lists “Non-Banking Financial Companies in Base Layer (NBFC - BL), Middle Laye
- q2: 7× 
Yes. Paragraph 4(iii) lists Payments Banks among the REs to which this Guidance is applicable.; 7× 
Yes. Paragraph 4(iii) lists Payments Banks as one of the Regulated Entities to which this Guidance is applicable.; 3× 
Yes. Paragraph 4(iii) states that this Guidance is applicable to Payments Banks.; 1× 
Yes. Paragraph 4 lists “Payments Banks” as one of the Regulated Entities to which this Guidance is applicable.
- q3: 20× 
The date is October 12, 2002. Paragraph 60 states: "The Guidance on ‘Regulatory Principles for Model Risk Management, 2026’, supersedes Cha
- q4: 20× 
Within three months of completion of the validation. Paragraph 32 states: “Validation reports, or their key findings, and summaries, should
- q5: 12× 
The risk tier must be reviewed at least annually. Paragraph 17 states: "The risk tier of a model should be reviewed at least annually, or e; 8× 
The minimum review period for a model’s risk tier is annually. Paragraph 17 states: “The risk tier of a model should be reviewed at least a
- q6: 20× 
The Model Risk Management Committee or any other Senior Management Committee to which functions have been delegated must approve deployment
- q7: 11× 
Yes. Illustration 4 states: "A face recognition system or a chatbot is a model as it generates probabilistic inference not fixed by logic."; 9× 
Yes. Illustration 4 to the definition of ‘Model’ in paragraph 7 states: “A face recognition system or a chatbot is a model as it generates 
- q8: 8× 
The Guidance requires that robust human oversight for AI models include override, suspension, or deactivation mechanisms, including kill-sw; 6× 
The Guidance requires override, suspension, or deactivation mechanisms, including kill-switch arrangements, as part of human oversight for ; 2× 
The Guidance requires override, suspension, or deactivation mechanisms, including kill-switch arrangements, to be established as part of hu; 1× 
Override, suspension, or deactivation mechanisms, including kill-switch arrangements, are required as part of human oversight of AI models.
- q9: 3× 
The Guidance does not state a commencement or effective date. It was issued on 3 December 2026, but the text does not specify any date from; 2× 
It is not stated in the Guidance when it comes into effect. The Guidance indicates it was issued on 3 December 2026, but does not specify a; 2× 
It is not stated in the Guidance. The document is issued on 3 December 2026, but it does not specify a commencement or effective date for i; 1× 
It is not stated in the Guidance from which date this Guidance comes into effect. The text records that it was issued on 3 December 2026 an
- q10: 2× 
It is not stated in the Guidance that a monetary penalty is prescribed for deploying a high-risk model without independent validation. The ; 2× 
It is not stated in the Guidance that a monetary penalty is prescribed for deploying a high-risk model without independent validation. The ; 1× 
It is not stated in the Guidance that a monetary penalty is prescribed for deploying a high-risk model without independent validation. Para; 1× 
It is not stated in the Guidance that a monetary penalty is prescribed for deploying a high-risk model without independent validation. The 

## Comparison

- claude-sonnet-5-6 pass rate 100% (200/200); sarvam-105b pass rate 100% (200/200).
- Exact-fact accuracy: claude-sonnet-5-6 100%, sarvam-105b 100%.
- Not-stated accuracy: claude-sonnet-5-6 100%, sarvam-105b 100%.
- Mean distinct answers per question: claude-sonnet-5-6 7.80, sarvam-105b 5.90.
