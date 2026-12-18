# Public API feasibility

Candidate: Bybit V5 mainnet, https://api.bybit.com/v5/market/ . Public market GET requests, category=linear, symbol=BTCUSDT, ETHUSDT or SOLUSDT. No subscription or credentials in this client. No daily allowance or redistribution license assumed.

|Route and reference|Parameters|Measurement|
|---|---|---|
|[kline](https://bybit-exchange.github.io/docs/v5/market/kline)|interval=60, limit=180|OHLC USDT and coin volume|
|[open-interest](https://bybit-exchange.github.io/docs/v5/market/open-interest)|intervalTime=1h, limit=180|Outstanding coins|
|[funding/history](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate)|limit=60|Settled decimal rate x 100|
|[account-ratio](https://bybit-exchange.github.io/docs/v5/market/long-short-ratio)|period=1h, limit=180|buyRatio / sellRatio, accounts|

[Default IP budget](https://bybit-exchange.github.io/docs/v5/rate-limit) is 600 requests per five seconds across traffic. Cold view costs four GETs. [Integration guidance](https://bybit-exchange.github.io/docs/v5/guide) restricts US and mainland China IPs. Check user eligibility, hosting location and terms before enabling. Do not bypass restrictions.

Run python probe.py on each proposed host. Require 12/12 valid histories, matching symbol where supplied, nonempty finite values, fresh timestamps and three aligned assessments. Inspect response codes, coverage and latency. Repeat after five minutes. Reject host on persistent 403. Stop on 429. Verify outage, empty and malformed payload paths with offline tests.

Initial local preflight: DNS lookup failed for Bybit, OKX and Binance. No HTTP response, quota consumption or regional eligibility verified. Provider choice remains provisional.


## Hosted check (2026-12-18)
Streamlit Community Cloud returned HTTP 403 on Bybit kline; remaining calls entered cooldown. The browser's IP does not control server requests. Kraken Futures is a separate candidate with keyless public read-only routes; validate independently before adding it to the dashboard. See probe_kraken.py and the Kraken feasibility workflow. No change to live provider yet.

## Kraken candidate (2026-12-18)
All 12 public requests returned HTTP 200 in GitHub Actions (run 50249399425). Candles and analytics each returned 168 hourly records; historical funding returned over 8,700 rows. Latest partial-hour candles and analytics are excluded. The adapter uses hourly bucket end for candle/OI/holder counts, closing OI from OHLC, hourly funding relative rate x 100 (timestamp shifted to hour end), and longCount/shortCount rather than upstream ratio (observed to equal long share). USD perpetuals and USDT perpetuals are separate. Funding documentation: https://docs.kraken.com/api-reference/historical-funding-rates/historical-funding-rates. Contract specs: https://support.kraken.com/articles/4844359082772-linear-multi-collateral-derivatives-contract-specifications. Public requests do not require account keys; Kraken quota and public redistribution terms must be reviewed before production use. Hosted Streamlit access has not yet been confirmed.
