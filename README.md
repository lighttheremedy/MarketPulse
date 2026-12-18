# MarketPulse
**Do rising prices coincide with more open contracts?** Inspect hourly perpetual futures data for BTC, ETH and SOL in one view. Compare completed candles with outstanding exposure, funding payments and the balance of long and short accounts.

[**Open the hosted dashboard**](https://marketpulse-hsxhxc7zkyw8xbsxr6lh66.streamlit.app/) · Choose Kraken public API for exchange observations or Scenario for the fictional walkthrough.

## Walkthrough
Choose Scenario to explore deterministic fictional examples. Switch from BTC to SOL and compare the change in open interest while prices decline. Change the chart window and verify that the 24-hour assessment remains fixed. Download a CSV to inspect the inputs. Scenario data stays separate from exchange responses.

## Run locally
Use Python 3.12 in a fresh virtual environment. Run from the project root.

    python -m venv .venv
    # Windows PowerShell
    .venv\Scripts\Activate.ps1
    # macOS or Linux: source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m unittest discover -s tests
    python -m streamlit run app.py

Run python preview.py for a standalone, offline HTML walkthrough. Run python probe.py separately to validate exchange connectivity from an eligible host. It exits nonzero on failure. No keys required.

## Data quality
Exchange views request Kraken public USD perpetual or Bybit public linear USDT data on interaction. Venue-specific histories and caches are separate. Quotes represent completed hourly closes. Funding is a settled payment rate, not an annualized forecast. Holder ratios count accounts without weighting by size. Each feed has its own timestamp. A missing, old or unaligned input can pause the assessment. No order routing or account connection.

## Deployment
Push to a new public GitHub repository, verify the offline workflow and choose a Python web host with WebSocket support, writable ephemeral storage and permitted network access. Set Python 3.12, install requirements and use the following start command on a Linux host.

    python -m streamlit run app.py --server.address=0.0.0.0 --server.port=$PORT --server.headless=true

Check provider terms and host eligibility before enabling exchange access. Test in an anonymous browser. If only a static host is available, publish the generated MarketPulse.html as index.html for a scenario-only experience. This excludes the Python backend.

## Project notes
- [Product brief and usability plan](docs/PRD.md)
- [Architecture and release gates](docs/Architecture.md)
- [API contracts and regional restrictions](docs/API.md)

Status: deployed to Streamlit Community Cloud. Offline tests passed; the hosted page renders, but the Bybit request returned HTTP 403. All 12 Kraken candidate requests returned HTTP 200 in GitHub Actions. Kraken support on the live Streamlit host remains to be verified.
