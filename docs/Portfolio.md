# MarketPulse | Product and data case study

**Role** �� Independent product design, data analysis and AI-assisted development

**Problem** �� A trader can see a price rally but still needs to reconcile open contracts, funding and account positioning across different observation windows.

**Design decision** �� Keep the decision window fixed at 24 hours while allowing chart exploration. Surface settlement time separately. Withhold the state when measurements cannot be aligned. Use explicit synthetic scenarios for repeatable demonstrations.

**Demo script** �� Compare BTC and SOL in Scenario mode. Both show falling prices. BTC open interest contracts while SOL open interest expands. Ask the viewer what the difference tells them about exposure. Neither observation identifies the initiating side. Switch to ETH to see positive funding and check the payer.

**Resume bullet** �� Designed and built a Python and Streamlit dashboard for three crypto perpetual markets, integrating four public API routes with timestamp-aligned analysis, SQLite caching and automated failure-path tests.

**Next evidence** �� Measure time to a correct interpretation, misunderstanding of account ratios and the proportion of fresh assessments. No user or growth outcomes have been measured.
