# Recommended Additional Ingests for Semi-Automated SOC

This document summarizes four recommended data ingests mentioned during review, evaluates whether they are needed for a semi-automated SOC, prioritizes them, and gives brief implementation notes.

## 1) Ingest NVD / full CVE feed
- Necessity: High
- Why: `kev` is a small, high-value subset. Full NVD/CVE coverage provides vulnerability metadata (CVSS, affected products, published dates, references) needed to correlate alerts to vulnerabilities beyond the KEV list and to estimate risk/severity programmatically.
- Implementation notes: pull the NVD JSON feeds (or use NVD bulk download / OSV), normalize by `cveID`, store fields (cveID, description, cvss, vendors/products, publishedDate, references). Create a Milvus collection like `nvd_cve` or a hybrid DB table + vector index for natural-language descriptions. Schedule: daily.
- Effort: small→medium. Deduplicate on `cveID`.

## 2) Ingest threat actor & software/malware profiles (MITRE STIX / other sources)
- Necessity: Medium–High
- Why: Mapping techniques to known groups and malware families improves explanation context (who uses this technique, typical campaigns) and helps triage. Useful for analyst confidence and prioritization.
- Implementation notes: ingest MITRE STIX objects (`groups`, `software`) or curated Intel reports. Store structured fields (name, aliases, techniques used, campaigns, references) and embed descriptions for semantic retrieval. Update weekly or on changes.
- Effort: small.

## 3) Import internal runbooks / post-incident reports
- Necessity: High (operationally critical)
- Why: Internal runbooks and past incident reports provide environment-specific procedures, owners, and idiosyncratic steps (AD names, network segments, bespoke scripts). These make the response recommendations actionable and minimize risky generic advice.
- Implementation notes: ingest from your internal docs repo (Confluence / Git / shared drives), tag with environment metadata (team, critical services, owner), and enforce ACLs. Prefer private collection(s) with restricted read/write access. Sync on changes (CI hook or periodic pull).
- Effort: medium (requires access controls and mapping of internal metadata).

## 4) Run retrieval smoke-tests against `nist_ir` and `mitre_techniques`
- Necessity: Immediate / High
- Why: Before adding more data, validate that current embeddings, metadata filters, and index settings retrieve relevant results for representative queries. This is the fastest way to detect problems (embedding model mismatch, bad chunking, missing metadata) and prevent garbage recommendations.
- Implementation notes: pick 10–20 representative queries (one per major attack category + a few real alert examples), run top-K retrieval, and verify expected technique pages / playbooks appear in top results. Produce a short report with precision@k and examples.
- Effort: small.

## Priority (recommended order)
1. Run retrieval smoke-tests — confirm current corpus quality and retrieval settings.
2. Import internal runbooks / post-incident reports — required for actionable semi-automated responses.
3. Ingest NVD/CVE feed — extend vulnerability coverage beyond KEV.
4. Ingest threat actor & malware profiles — enrich explanations and campaign context.

## Quick next steps I can take for you
- Run the retrieval smoke-tests now and report results.
- Add a daily NVD pull & ingest script and a Milvus collection skeleton for `nvd_cve`.
- Add a small pipeline to ingest MITRE STIX `groups`/`software` into Milvus or an auxiliary collection.
- Scaffold an internal-runbook ingestion helper (requires repo access and ACL design).

If you want, I can run the smoke-tests now and share the results; otherwise I can scaffold the NVD ingest script next.
