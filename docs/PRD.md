# MarketPulse - Product brief 0.1

## Decision to support
A casual perpetuals trader sees a price move and wants to know whether outstanding exposure expanded and which side last paid funding. Today this comparison requires reconciling different clocks and units across charts. Success means explaining the observation in under a minute without mistaking it for a prediction.

## First session
1. Select BTC, ETH or SOL against USDT. Read the last completed hourly close and 24h move. Inspect one, three or seven days of hourly candles and base volume.
2. Compare open interest in coins, settled funding per event and long/short holder count ratio. Hover for UTC values. Switching chart range keeps the assessment horizon fixed.
3. Read the direction of price and OI over the same 24 hours and the latest eligible funding sign. Check the measurement time and explanation. Rising OI alone cannot identify who initiated positions.

## Acceptance
- P0: all three markets use the same linear contract family. No API keys, wallets, order entry or private endpoints. Never present scenarios as quotes.
- P0: four histories have units and timestamps. Failure of one feed leaves others usable. Missing, stale or misaligned inputs suppress the assessment. A failed refresh identifies cached data.
- P0: dark English UI, keyboard-accessible controls, tabular alternative, clean install test, working anonymous URL and public source before release.
- P1: test a watchlist and alerts after validating repeat usage. Cross-venue comparison needs normalized contract sizes and funding intervals. AI summaries and replay need a timestamped evidence trail.

## Validation plan
Recruit five occasional traders. Ask them to identify the 24h OI direction, funding payer and data age, then switch assets. Target four correct completions within 60 seconds and zero confusion between synthetic and exchange data. Record errors manually with consent. No analytics SDK or performance claims. Track successful fresh assessments per attempted exchange refresh during a pilot. Investigate failures by feed before adding features.
