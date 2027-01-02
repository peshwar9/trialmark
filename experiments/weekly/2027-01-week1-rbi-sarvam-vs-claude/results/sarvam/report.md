# Week 1 consistency report

Guidance: Guidance on Regulatory Principles for Model Risk Management, 2026 (2026-12-03)
Criteria fixed at: 2027-01-02T00:00:00Z
Repeats per question: 20

## Clustering method

Answers are lower-cased, stripped of punctuation except hyphens, and split on whitespace. Identical normalised strings share a cluster. Other answers join the first cluster whose representative has token Jaccard similarity of at least 0.72 after a short stop-word list is removed. Distinct-answer counts are the number of clusters.

## Results by model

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

- Only one model is in this record.
