# PulseOps Engineering & Anti-Hallucination Rules

1. **Verify Before Claiming**: Never state a file path, symbol, package version, or test result without observing it directly in tool output.
2. **Latest Stable Only**: Pin or verify exact installed versions in `pyproject.toml` and `package.json` after installation.
3. **Failure-First Design**: Every ingestion, worker, and UI feature must handle duplicates, out-of-order data, and disconnects.
4. **Tests & Reports Required**: Every implementation step must include `pytest` coverage and regenerate `backend/reports/test_report.html` before merging.
5. **Branch Per Step**: Implement each phase from `docs/steps/` on its dedicated `feat/step-*` branch.
