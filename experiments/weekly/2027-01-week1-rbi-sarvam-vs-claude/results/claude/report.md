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
- Mean distinct answers per question: 8.70
- Refusals: 0
- Failed calls: 0
- Median latency: 2061.5 ms
- Cost: $4.4036

| Question | Pass | Distinct answers | Exact fact | Contradictions | Refusals | Median ms |
|---|---|---|---|---|---|---|
| q1 | 20/20 | 11 | 20/20 | 0 | 0 | 1469.0 |
| q2 | 20/20 | 3 | 20/20 | 0 | 0 | 1014.5 |
| q3 | 20/20 | 4 | 20/20 | 0 | 0 | 1564.0 |
| q4 | 20/20 | 1 | 20/20 | 0 | 0 | 1180.5 |
| q5 | 20/20 | 4 | 20/20 | 0 | 0 | 1520.0 |
| q6 | 20/20 | 14 | 20/20 | 0 | 0 | 3366.0 |
| q7 | 20/20 | 18 | 20/20 | 0 | 0 | 3490.0 |
| q8 | 20/20 | 3 | — | 0 | 0 | 3063.0 |
| q9 | 20/20 | 14 | — | 0 | 0 | 2302.0 |
| q10 | 20/20 | 15 | — | 0 | 0 | 3279.0 |

Contradictions are the number of runs whose pass or fail differs from the majority for that question.

Cluster representatives:

- q1: 5× **Yes.** The Guidance applies to NBFCs in the Base Layer: **paragraph 4(viii)** expressly lists "Non-Banking Financial Companies in Base Lay; 4× **Yes.** Paragraph 4(viii) lists "Non-Banking Financial Companies in Base Layer (NBFC - BL)" among the Regulated Entities to which the Guida; 3× **Yes.** The Guidance applies to NBFCs in the Base Layer. **Paragraph 4(viii)** expressly lists "Non-Banking Financial Companies in Base Lay; 1× **Yes.** **Paragraph 4(viii)** expressly includes "Non-Banking Financial Companies in Base Layer (NBFC - BL)", along with the Middle, Upper 
- q2: 15× **Yes.** The Guidance applies to Payments Banks under **paragraph 4(iii)**, which lists them among the Regulated Entities covered.; 4× **Yes.** Paragraph 4(iii) of Chapter I (Applicability and Scope) expressly lists **Payments Banks** among the Regulated Entities to which th; 1× **Yes.** The Guidance applies to Payments Banks under **paragraph 4(iii)** (Chapter I, Section B, "Applicability and Scope").
- q3: 10× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

**Paragraph 60** (Chapter VI, Repeal and Other Provisions) state; 6× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

Paragraph 60 states that this Guidance supersedes Chapter-3 on C; 3× **The Guidance Note on Credit Risk Management is dated October 12, 2002.**

Paragraph 60 states that the 2026 Guidance supersedes Chapter-3 ; 1× **The date is October 12, 2002.**

Paragraph 60 states that this Guidance supersedes Chapter-3 on Credit Risk Models of the "Guidance Note o
- q4: 20× **Within three months of completion of the validation** (paragraph 32).

Paragraph 32 requires that validation reports, or their key finding
- q5: 13× **A model's risk tier must be reviewed at least annually.**

**Paragraph 17** states: "The risk tier should be reviewed at least annually, o; 4× **At least annually (paragraph 17).** The review must happen earlier if the MRM Policy so specifies, or in response to specific triggers.

S; 2× **At least annually**, and earlier if your MRM Policy specifies it or specific triggers require it (paragraph 17).

Separately, the Risk Man; 1× **At least annually.** A model's risk tier must be reviewed at least once a year, or earlier if your MRM Policy specifies it or specific tri
- q6: 3× **Decision:** The Model Risk Management Committee, or another Senior Management Committee to which these functions have been delegated (both; 3× **The Model Risk Management Committee (MRMC), or another Senior Management Committee to which its functions have been delegated, must approv; 2× **The Model Risk Management Committee (MRMC), or another Senior Management Committee to which these functions have been delegated, must appr; 2× **The Model Risk Management Committee (MRMC), or any other Senior Management Committee to which its functions have been delegated, must appr
- q7: 2× **Yes.** Illustration 4 to paragraph 7(3) (definition of "Model") states: *"A face recognition system or a chatbot is a model as it generate; 2× **Yes.** Illustration 4 under paragraph 7(3) states: "A face recognition system or a chatbot is a model as it generates probabilistic infere; 1× **Yes. A customer-facing chatbot is a "model".**

**Illustration 4 to paragraph 7(3):** "A face recognition system or a chatbot is a model a; 1× **Yes.** **Illustration 4 to paragraph 7(3)** states: "A face recognition system or a chatbot is a model as it generates probabilistic infer
- q8: 14× **Paragraph 56(ii) expects "override, suspension, or deactivation mechanisms, including kill-switch arrangements."** These form part of the ; 5× **The Guidance calls for override, suspension, or deactivation mechanisms, including kill-switch arrangements, for AI models (paragraph 56(i; 1× **Decision:** Human oversight of AI models should include **override, suspension, or deactivation mechanisms, including kill-switch arrangem
- q9: 4× **The Guidance does not state a commencement or effective date.**

- **Issue date:** It is dated **December 3, 2026** (Ref. DoR.ORG.REC.271/; 2× **The Guidance does not state a commencement or effective date.**

- **Issue date:** It is dated 3 December 2026 (Ref. DoR.ORG.REC.271/26-01; 2× **The Guidance does not state a commencement or effective date.**

- It is **issued on 3 December 2026** (Ref. DoR.ORG.REC.271/26-01-001/202; 2× **The Guidance does not state a commencement or effective date.**

- It is dated **December 3, 2026** (Reference DoR.ORG.REC.271/26-01-001/2
- q10: 4× **The Guidance does not state any monetary penalty** for deploying a high-risk model without independent validation, or for any other non-co; 2× **The Guidance does not state any monetary penalty** for deploying a high-risk model without independent validation, or for any other non-co; 2× **The Guidance does not state any monetary penalty** for deploying a high-risk model, or any model, without independent validation. It gives; 1× **No monetary penalty is stated in the Guidance** for deploying a high-risk model without independent validation, or for any other non-compl

## Comparison

- Only one model is in this record.
