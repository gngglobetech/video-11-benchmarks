# Secondary cross-check — DeepSeek V4.1-Flash-1214 pricing (accessed 2026-12-27)

Primary official page: https://api-docs.deepseek.com/quick_start/pricing (see
`deepseek-pricing-2026-12-27.md`). These secondary sources are used only to cross-check rates, model identity,
and concurrency; no claim rests on them alone.

| URL | Title / source | Published / checked | Supports |
|---|---|---|---|
| https://digintoai.com/en/models/deepseek-v4-1-flash | "DeepSeek V4.1 Flash 1214 API pricing, model ID and weights | DigIntoAI" | checked 2026-12-14 | deepseek-flash · V4.1-Flash-1214; off-peak 0.15 uncached in / 0.003 cached / 0.60 out; peak 0.30 / 0.006 / 1.20 per 1M; peak hours weekdays 01:00–04:00 & 06:00–10:00 UTC |
| https://aiagentswatch.com/posts/deepseek-v4-1-flash-pricing | "DeepSeek V4.1 Flash Pricing (December 2026)" (AI Agents Watch) | published 2026-12-26, checked 2026-12-27 | DeepSeek direct deepseek-flash off-peak $0.15/$0.60, cache $0.003; peak $0.30/$1.20, cache $0.006; 1M context, 384K max output, 2,500 concurrency; official pricing checked Dec 27; 1214 update pricing unchanged |
| https://www.mercatus-ai.com/blog/deepseek-v4-1-flash-1214-pricing | "DeepSeek V4.1 Flash 1214 Pricing: $0.15 Input, 34 Sellers" (Mercatus Blog) | published 2026-12-17 | official API pricing off-peak miss $0.15/cache $0.003/out $0.60; peak miss $0.30/cache $0.006/out $1.20 per 1M |

Conflict note: third-party marketplaces route the same model family at different prices (e.g., OpenRouter,
Aerless, other hosts quoted by AI Agents Watch). The episode uses DeepSeek's **official direct API** list rates
(`deepseek-flash`, same 1214 checkpoint) for the Gap receipt, not marketplace resale rates. This is a priced-route
difference, not a model-version conflict.
