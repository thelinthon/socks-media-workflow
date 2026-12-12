# Socks Portable AI Agent — proposed product specification
Owner: product owner. Status: development proposal, not a release.
## Tiers
Lite: portable SKILL.md, public generic media SOP, source/approval rules, basic calculations and synthetic examples. No hosted service required; host execution varies. Acceptance: clean installation in two independently verified hosts, golden reach and QC cases, clear unsupported capability disclosure.
Pro: Lite plus MCP tools wrapping deterministic Python core, workbook reconciliation, formula inspection, performance, reach, scenario ranking, optional local persistence. Hosted service only after authentication, isolation, quotas, deletion and security acceptance. Acceptance: 50-case evaluation, reproducible package install, two MCP host tests, no silent scope mismatch, explicit user approval.
Enterprise: Pro plus tenant-scoped knowledge, SSO/RBAC, audit, retention, approved connectors, human approval workflow and support. No autonomous campaign changes. Acceptance: tenant isolation, access review, restore test, contractual data rights and security review.
Pricing hypotheses only: Lite free or one-time; Pro subscription or usage; Enterprise contract. Validate willingness to pay before building billing.
## Non-goals
No model training, mandatory OpenAI API, autonomous sends, live campaign edits, or dashboard expansion in current sprint.
