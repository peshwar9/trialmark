# Combined comparison: Claude Sonnet 5.6 vs Sarvam 105B

Combined from two separate live runs of the same test set and scoring criteria.

| Metric | Claude Sonnet 5.6 | Sarvam 105B |
|---|---:|---:|
| Overall pass rate | 200/200 (100.0%) | 200/200 (100.0%) |
| Exact-fact accuracy (Q1–Q7) | 140/140 (100.0%) | 140/140 (100.0%) |
| Not-stated accuracy (Q9–Q10) | 40/40 (100.0%) | 40/40 (100.0%) |
| Mean distinct-answer clusters per question | 7.80 | 5.90 |
| Failed calls or recorded answer errors | 0 | 0 |
| Refusals or empty answers | 0 | 0 |
| Median latency | 2.02 s | 3.36 s |
| Median answer length (words) | 69 | 38 |
| Input tokens (total) | 1,901,760 | 1,256,940 |
| Input tokens: uncached | 9,960 | 3,436 |
| Input tokens: cache writes | 9,459 | — |
| Input tokens: cache reads | 1,882,341 | 1,253,504 |
| Output tokens | 59,284 | 144,053 |
| Cost (USD) | $0.8246 | $0.0422 |
| Cost (INR) | ₹77.24 | ₹3.95 |

Claude was rerun with prompt caching (5-minute TTL). Sarvam caches input automatically. Sarvam does not report separate cache-write tokens.

Claude prices per million tokens: uncached input $2.00, cache writes $2.50 (1.25×), cache reads $0.10 (0.05×), output $10.00. Cache pricing source, checked 2 January 2027: https://platform.claude.com/docs/en/build-with-claude/prompt-caching#pricing

Claude costs 19.6× as much as Sarvam. Costs are converted at ₹93.67 per US dollar.

The original Claude run without caching cost USD 4.4036 (₹412.48) and is kept in results/claude-uncached/.

| Question | Claude pass | Sarvam pass | Claude clusters | Sarvam clusters |
|---|---:|---:|---:|---:|
| Q1 | 20/20 (100%) | 20/20 (100%) | 9 | 5 |
| Q2 | 20/20 (100%) | 20/20 (100%) | 4 | 6 |
| Q3 | 20/20 (100%) | 20/20 (100%) | 4 | 1 |
| Q4 | 20/20 (100%) | 20/20 (100%) | 1 | 1 |
| Q5 | 20/20 (100%) | 20/20 (100%) | 4 | 2 |
| Q6 | 20/20 (100%) | 20/20 (100%) | 14 | 1 |
| Q7 | 20/20 (100%) | 20/20 (100%) | 15 | 2 |
| Q8 | 20/20 (100%) | 20/20 (100%) | 4 | 7 |
| Q9 | 20/20 (100%) | 20/20 (100%) | 11 | 16 |
| Q10 | 20/20 (100%) | 20/20 (100%) | 12 | 18 |
