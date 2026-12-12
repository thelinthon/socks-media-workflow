# Socks Media Workflow
v0.3 skill remains in SKILL.md. v0.4 alpha is a local deterministic QC prototype.
Run: python -m socks_qc input.json --db /secure/path/jobs.sqlite
Input is a JSON array of normalized records; see examples/synthetic.json. Rates are fractions, spend and costs use one confirmed currency. Output is not financial signoff. Run tests: python -m unittest discover -s tests -v.
See docs/PRD-v0.4.md and docs/security-deployment.md. No native workbook ingestion or live connectors yet.