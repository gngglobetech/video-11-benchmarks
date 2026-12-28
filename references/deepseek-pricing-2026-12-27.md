# DeepSeek official pricing — fetched 2026-12-27

Primary URL: https://api-docs.deepseek.com/quick_start/pricing (webfetch + curl saved HTML
`deepseek-pricing-2026-12-27.html`, 29,632 B; curl exit 0 at session fetch time 2026-12-27).
Rate-limit URL: https://api-docs.deepseek.com/quick_start/rate_limit (HTML saved
`deepseek-rate-limit-2026-12-27.html`, 39,529 B; curl exit 0).

Title: **Models & Pricing | DeepSeek API Docs**; also Rate Limit & Isolation.

## Quoted model facts

- **MODEL:** `deepseek-flash` (1): "Use `deepseek-flash` as the model name. It is now served by
  DeepSeek-V4.1-Flash-1214, and the calling method remains unchanged." (footnote 1)
- **MODEL VERSION:** `DeepSeek-V4.1-Flash-1214`.
- **CONTEXT LENGTH:** 1M. **MAX OUTPUT:** 384K. **VISION:** supported.
- **THINKING MODE:** supports non-thinking and thinking (default) modes.
- **Concurrency Limit:** `deepseek-flash` **2500**; `deepseek-v4-pro` 500 (footnote 3 + rate-limit page).
- Rate-limit page: concurrency limits are account-level; exceeding gives HTTP 429. Server keeps connection
  alive (empty lines / SSE comments) and closes if inference has not started after 10 minutes.

## Official price table (USD per 1M tokens)

| `deepseek-flash` line | Off-peak | Peak |
|---|---|---|
| Input cache hit | $0.003 | $0.006 |
| Input cache miss | $0.15 | $0.30 |
| Output | $0.60 | $1.20 |

Footnote (2): "Off-peak rates are half of the peak rates. Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC,
Monday through Friday, excluding Chinese public holidays. All other hours are off-peak, including weekends and
Chinese public holidays in full."

For comparison, `deepseek-v4-pro` (DeepSeek-V4-Pro-0813): cache hit $0.022/$0.044; miss $0.66/$1.32;
output $1.98/$3.96; concurrency 500. **Not used in the Gap receipt for this episode** (same-checkpoint test is
`deepseek-flash` / V4.1-Flash-1214, model gap 0).

## Independent cross-check (secondary, dated)

See `secondary-pricing-corollary-2026-12-27.md`: DigIntoAI model page checked 2026-12-14; AI Agents Watch post
published 2026-12-26 ("DeepSeek's official pricing table ... checked December 27, 2026"); Mercatus blog
2026-12-17. All list the same off-peak/peak rates and concurrency 2500 for deepseek-flash / V4.1-Flash-1214.

## Paid API throughput / latency

The official pricing and rate-limit pages do **not** publish tok/s or latency figures. Paid API speed is
**UNVERIFIED**; no local-vs-hosted speed claim may be made from these pages.
