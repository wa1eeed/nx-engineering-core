# Government integration readiness guide

Use the [shared procedure and private worksheet](../standards/government-integration.md) and [specialist](../roles/government-integration-specialist.md). Run `python3 scripts/nx_team.py ibp government-integration` for a plan. The role coordinates fulfillment. Cybersecurity owns technical assurance. QA owns test results. The authorized representative owns formal communications. The authority decides acceptance. An independent assessor supplies any mandated independent opinion.

## Saudi source register — starting points reviewed 2026-12-20

| Source | How to use it | Limit |
|---|---|---|
| [Insurance Authority innovation announcement](https://www.ia.gov.sa/ar/media-center/news/119) and [portal](https://il.ia.gov.sa/) | Check whether the proposed activity belongs in the regulatory sandbox. For broker software clarify who performs the regulated activity and who requests access. | An innovation announcement does not establish a software vendor's licensing duties or API eligibility. |
| [REGA regulatory sandbox framework](https://rega.gov.sa/الأنظمة-والقرارات/الأنظمة-واللوائح-والأدلة/ضوابط/الإطار-التنظيمي-للبيئة-التنظيمية-التجريبية/) | If applicable, map entry, experiment boundaries, customer protections and exit plan. | Review separate service terms before querying property information or redistributing results. |
| [NCA Essential Cybersecurity Controls](https://nca.gov.sa/ar/regulatory-documents/controls-list/ecc/) | Verify the effective edition, scope, affected entity and inherited contract clauses. Map applicable organizational and technical controls to evidence. | A repository review alone cannot verify organization-wide operation. |

For any other agency repeat the same procedure with its own current source pack. A portal change triggers review, never automatic adoption. Monitoring these government sources is not automated. No product has been assessed by this guide.

## Acceptance exercises

- A broker is licensed but the supplier wants to reuse customer data for another purpose. Hold the new use pending explicit authority and data review.
- A property experiment ends while credentials still work. Escalate expiry and follow the approved exit plan. Credential validity proves no continuing right.
- A mandated independent report is missing despite passing internal checks. Keep the submission blocked and assign the report and retest to the responsible party.
