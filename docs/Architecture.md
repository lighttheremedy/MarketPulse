# Architecture and release gates

Streamlit session -> market loader -> process lock -> SQLite TTL cache -> HTTPS GET -> schema validation -> UTC pandas frames -> pure assessment -> Plotly and tables.

One Python process per instance. All sessions share a fixed set of 12 cache keys. Persist validated JSON only. Cache for five minutes, allow marked fallback up to one hour after retrieval. On quota errors pause calls globally. Disable redirects and keep request parameters on a fixed allowlist. No user secrets. Local cache is disposable, multi-replica deployments require shared throttling.

Hourly candles use end timestamps. Drop incomplete bars. Inner join OI and closes on exact UTC timestamps. Require endpoints exactly 24 hours apart and the latest pair within two hours of observation. Use the latest settlement at or before that pair within nine hours. Display changes, direction and payer separately. No causal inference. A 0.1% absolute deadband on each change reduces flicker, an illustrative UX choice without predictive validation.

## Stages
1. Review docs and run probe on deployment network. Record failures without inferring geographic blocking from DNS errors.
2. Test parsing, time alignment, cache and failure paths offline.
3. Run Streamlit AppTest in scenario mode and inspect desktop/mobile chart readability. Verify all asset and horizon switches.
4. Run probe twice on eligible host, verify public display rights and current venue restrictions. Compare timestamps and values with exchange UI. Publish only after anonymous access checks and CI. Roll back by redeploying previous commit.
