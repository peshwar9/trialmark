# Combined comparison: Claude Sonnet 5.6 vs Sarvam 105B

Combined from two separate live runs of the same test set and scoring criteria.

| Metric | Claude Sonnet 5.6 | Sarvam 105B |
|---|---:|---:|
| Overall pass rate | 200/200 (100.0%) | 200/200 (100.0%) |
| Exact-fact accuracy (Q1–Q7) | 140/140 (100.0%) | 140/140 (100.0%) |
| Not-stated accuracy (Q9–Q10) | 40/40 (100.0%) | 40/40 (100.0%) |
| Mean distinct-answer clusters per question | 8.70 | 5.90 |
| Failed calls or recorded answer errors | 0 | 0 |
| Refusals or empty answers | 0 | 0 |
| Median latency | 2.06 s | 3.36 s |
| Median answer length (words) | 69.5 | 38 |
| Input tokens | 1,901,760 | 1,256,940 |
| Output tokens | 60,005 | 144,053 |
| Cost (USD) | $4.4036 | $0.0422 |
| Cost (INR) | ₹412.48 | ₹3.95 |

Costs use the prices recorded in the repository, at ₹93.67 per US dollar.

| Question | Claude pass | Sarvam pass | Claude clusters | Sarvam clusters |
|---|---:|---:|---:|---:|
| Q1 | 20/20 (100%) | 20/20 (100%) | 11 | 5 |
| Q2 | 20/20 (100%) | 20/20 (100%) | 3 | 6 |
| Q3 | 20/20 (100%) | 20/20 (100%) | 4 | 1 |
| Q4 | 20/20 (100%) | 20/20 (100%) | 1 | 1 |
| Q5 | 20/20 (100%) | 20/20 (100%) | 4 | 2 |
| Q6 | 20/20 (100%) | 20/20 (100%) | 14 | 1 |
| Q7 | 20/20 (100%) | 20/20 (100%) | 18 | 2 |
| Q8 | 20/20 (100%) | 20/20 (100%) | 3 | 7 |
| Q9 | 20/20 (100%) | 20/20 (100%) | 14 | 16 |
| Q10 | 20/20 (100%) | 20/20 (100%) | 15 | 18 |
