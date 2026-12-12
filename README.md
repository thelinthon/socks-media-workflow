# Socks Media Workflow
v0.3 skill remains in SKILL.md. v0.4 alpha is a local deterministic QC prototype.
Run: python -m socks_qc input.json --db /secure/path/jobs.sqlite
Input is a JSON array of normalized records; see examples/synthetic.json. Rates are fractions, spend and costs use one confirmed currency. Output is not financial signoff. Run tests: python -m unittest discover -s tests -v.
See docs/PRD-v0.4.md and docs/security-deployment.md. No native workbook ingestion or live connectors yet.

## Beta workbook reconciliation
Install `python -m pip install -r requirements.txt`, then run `python -m socks_qc.reconcile plan.xlsx actual.xlsx --mapping examples/mapping.json --db /secure/path/jobs.sqlite` after adapting exact sheet/header mappings. See docs/workbook-mapping.md. XLSB support is provisional; use confirmed values-only exports. Alpha JSON runtime remains available.

Sprint 05–07 modules: formulas.inspect, performance.performance, findings.extract/verify_claims. See docs/intelligence-v0.4.md.
