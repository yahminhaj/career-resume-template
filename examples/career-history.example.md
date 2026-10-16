# Career History: Jordan Rivera (FICTIONAL EXAMPLE)

> **This is a fictional example.** Jordan Rivera, Quillfield Health, Orbitwell Logistics,
> Westbrook University, and every metric below are invented to demonstrate the format.
> Your own record lives in the root [`career-history.md`](../career-history.md).

Notice how much more is recorded here than fits on the [one-page example résumé](resume.example.pdf).
The résumé uses 10 of the 14 recorded accomplishments, often compressed to one line. The
details, the unused entries, and the confidentiality notes stay here for tailored résumés,
interview stories, performance reviews, and promotion packets.

<!--
Status tags (see docs/career-history-guide.md):
  [verified]      Confirmed by evidence (doc, dashboard, review, offer letter)
  [reported]      Stated by Jordan from memory; not yet checked
  [estimate]      Approximate number; must be phrased as approximate ("about", "~")
  [ongoing]       Work in progress; never present as completed
  [confidential]  Must not appear in any external document
  [internal-ok]   Fine to discuss in interviews at a high level, but not in writing
  [public]        Approved for résumés, portfolios, and other external documents
-->

_Last updated: 2026-10-14_

---

## Professional Summary

Machine learning engineer (6 years) working on production ML in healthcare and logistics.
Strongest at model serving, evaluation design, and data quality. Increasingly doing technical
leadership: scoping projects, mentoring, and writing review standards.

---

## Employment History

### Quillfield Health: Senior Machine Learning Engineer

- **Dates:** 2022-03 to present
- **Location:** Remote (US)
- **Team:** Clinical ML Platform (7 engineers, reports to Director of ML)
- **Scope:** Owns serving and evaluation for clinical decision-support models
- **Disclosure:** Employer name and role are `[public]`. Model internals and patient data are `[confidential]`.

#### QH-01: Rebuilt the triage model serving path

- **Status:** completed (2023-08) · `[verified]` · `[public]`
- **Role:** Technical lead and primary implementer
- **Context:** The clinical triage model ran as a batch job and a slow synchronous API. Nurses
  waited several seconds during intake, so most sites stopped using the score in real time.
- **Responsibilities:** Profiled the request path, designed the new serving architecture, and
  implemented the feature cache and model server changes.
- **Approach:** Moved feature lookups to a precomputed cache, replaced per-request model loading
  with a long-lived server, and added request-level tracing.
- **Technologies:** Python, FastAPI, Redis, ONNX Runtime, OpenTelemetry, Kubernetes
- **Challenges:** HIPAA constraints on caching patient features; there was no staging traffic
  that looked like production.
- **Outcomes:** Real-time scoring re-enabled during nurse intake.
- **Metrics:** p95 latency 820 ms → 310 ms `[verified]`, from the Q3 2023 platform dashboard
  screenshot in the performance review packet.
- **Evidence:** 2023 H2 performance review; platform latency dashboard (internal).
- **Skills:** ML serving, performance profiling, system design
- **Attribution:** Individual design and implementation; on-call rollout shared with 2 teammates.
- **Used in:** `resume.tex` (master)

#### QH-02: Subgroup evaluation harness for the triage model

- **Status:** completed (2024-02) · `[verified]` · `[public]`
- **Role:** Designer and implementer
- **Context:** Release reviews compared overall AUROC only. Clinical leads asked for evidence
  that performance held across patient populations.
- **Approach:** Built an offline harness that slices predictions across 14 subgroups (age band,
  site, intake channel, and others) with bootstrap confidence intervals.
- **Outcomes:** Found a recall gap for one intake channel. The team fixed it with targeted
  data collection before the 2024 release.
- **Metrics:** 14 subgroups `[verified]`. Size of the recall gap is `[confidential]`; do not state it.
- **Technologies:** Python, pandas, scikit-learn, MLflow
- **Skills:** Evaluation design, statistics, responsible ML
- **Attribution:** Jordan built the harness. The fix itself was a team effort; say "the team closed it".
- **Used in:** `resume.tex` (master)

#### QH-03: Migrated batch feature pipelines to Airflow

- **Status:** completed (2023-01) · `[reported]` · `[public]`
- **Role:** Lead of a 3-engineer effort
- **Context:** Cron-scheduled feature jobs failed silently, so the team learned about failures
  from downstream users.
- **Approach:** Rebuilt 22 jobs as Airflow DAGs with retries, SLAs, and alerting.
- **Metrics:** Failed nightly runs from about 9/month to about 1/month `[estimate]`, from Jordan's
  memory of the incident tracker. Phrase this with "about".
- **Technologies:** Airflow, Python, PostgreSQL, Docker
- **Skills:** Data engineering, project leadership
- **Attribution:** Team of 3; Jordan planned the migration and wrote roughly half of the DAGs.
- **Used in:** `resume.tex` (master)

#### QH-04: Model review checklist and mentoring

- **Status:** completed (2023-05) · `[verified]` · `[public]`
- **Role:** Author and mentor
- **Outcomes:** Wrote the model review checklist used for every release since mid-2023.
  Mentored 2 junior engineers through their first production launches.
- **Evidence:** Team wiki page history; mentee feedback in the 2023 review.
- **Skills:** Mentoring, technical writing, engineering standards
- **Used in:** `resume.tex` (master)

#### QH-05: Readmission-risk model prototype

- **Status:** `[ongoing]` (started 2026-06) · `[reported]` · `[internal-ok]`
- **Role:** Technical lead
- **Context:** Early exploration of a 30-day readmission risk model with two partner hospitals.
- **Notes:** Not launched. Never present it as deployed or as having outcomes. The partner
  hospital names are `[confidential]`.
- **Skills:** Problem scoping, stakeholder management, survival analysis
- **Used in:** none

#### QH-06: On-call runbook overhaul

- **Status:** completed (2022-11) · `[reported]` · `[public]`
- **Outcomes:** Rewrote 12 runbooks; new engineers now handle their first on-call shift
  without shadowing for a full rotation.
- **Skills:** Operational excellence, documentation
- **Used in:** none. Useful for SRE-leaning or platform roles.

#### QH-07: Vendor model evaluation for ambient documentation

- **Status:** completed (2025-04) · `[verified]` · `[confidential]`
- **Notes:** Evaluated three third-party transcription vendors. The vendor names, contract,
  and results are confidential. You may mention "evaluated third-party ML vendors" in an
  interview only with care; never put it in writing.
- **Skills:** Vendor evaluation, LLM/ASR evaluation
- **Used in:** none

---

### Orbitwell Logistics: Machine Learning Engineer

- **Dates:** 2019-06 to 2022-02
- **Location:** Seattle, WA
- **Team:** Forecasting (4 engineers)
- **Disclosure:** `[public]`

#### OL-01: Delivery-time forecasting model

- **Status:** completed (2020-09) · `[verified]` · `[public]`
- **Role:** Primary modeler
- **Context:** Dispatch estimated delivery windows with a distance-based heuristic.
- **Approach:** Gradient-boosted model on route, weather, and depot-load features, with
  quantile outputs for delivery windows.
- **Metrics:** MAE down 18% versus the heuristic `[verified]` (launch report). Used at 40+ depots `[verified]`.
- **Technologies:** Python, XGBoost, PostGIS, Airflow
- **Skills:** Forecasting, feature engineering, A/B evaluation
- **Attribution:** Jordan built the model; deployment was shared with the platform team.
- **Used in:** `resume.tex` (master)

#### OL-02: Data validation on GPS feeds

- **Status:** completed (2021-03) · `[reported]` · `[public]`
- **Outcomes:** Schema and range checks on upstream GPS feeds caught drift before it
  reached production models, including one incident that would have corrupted a week of training data.
- **Technologies:** Great Expectations, Python
- **Used in:** `resume.tex` (master)

#### OL-03: Model health reporting with operations

- **Status:** completed (2021-08) · `[verified]` · `[public]`
- **Outcomes:** Defined service-level metrics with operations analysts; the weekly model
  health report was adopted by 3 teams.
- **Skills:** Cross-functional collaboration, metric design
- **Used in:** `resume.tex` (master)

#### OL-04: Routing Visualizer (internal tool)

- **Status:** completed (2021-05) · `[verified]` · `[public]`
- **Outcomes:** Internal map tool comparing predicted and actual routes; used in weekly operations reviews.
- **Technologies:** TypeScript, D3, PostGIS
- **Used in:** `resume.tex` (projects)

#### OL-05: Hackathon: depot staffing simulator

- **Status:** completed (2020-02) · `[reported]` · `[public]`
- **Outcomes:** Won 2nd place in the internal hackathon with a discrete-event simulator for
  depot staffing.
- **Used in:** none

---

### Westbrook University Transportation Lab: Data Analyst Intern

- **Dates:** Summers 2017 and 2018
- **Location:** Westbrook, OR

#### WU-01: Transit ridership analysis

- **Status:** completed (2018-08) · `[verified]` · `[public]`
- **Outcomes:** Cleaned and analyzed 2 years of ridership data; Jordan is acknowledged in the
  resulting route-planning paper (not a co-author).
- **Attribution:** Acknowledged contributor. Do not say "co-authored".
- **Used in:** `resume.tex` (master)

---

## Education

- **M.S., Computer Science**, Westbrook University, 2019 `[verified]`
  - Thesis: _Calibrating delivery-time forecasts under distribution shift_
- **B.S., Applied Mathematics, Minor in Statistics**, Westbrook University, 2017 `[verified]`

## Certifications

- AWS Certified Machine Learning – Specialty, 2021 `[verified]` (expired 2024). Do not list as current.

## Skills

| Area | Skills | Evidence |
|---|---|---|
| Languages | Python (expert), SQL (advanced), TypeScript (working), Bash | QH-01, OL-01, OL-04 |
| ML & data | PyTorch, scikit-learn, XGBoost, pandas, Airflow, dbt, MLflow | QH-02, QH-03, OL-01 |
| Infrastructure | Docker, Kubernetes, AWS (SageMaker, S3, ECS), PostgreSQL, Terraform | QH-01, QH-03 |
| Practices | Evaluation design, subgroup analysis, data validation, ML system design | QH-02, OL-02 |
| Learning | Rust (coursework only; no production use), LLM evaluation | PD-01, QH-07 |

## Leadership and Collaboration

- Led a 3-engineer migration (QH-03); mentored 2 engineers (QH-04).
- Ran the Clinical ML reading group, 2023–2024 `[reported]`.

## Research and Publications

- Acknowledged contributor, route-planning study, Westbrook Transportation Lab, 2019 (see WU-01).
- Master's thesis (see Education).

## Awards and Recognition

- 2nd place, Orbitwell internal hackathon, 2020 (OL-05).
- Quillfield "Platform Impact" peer award, 2023 `[verified]`.

## Volunteer Experience

- Data volunteer, Portland Food Bank Network, 2022–present `[reported]`. Built a weekly
  donation forecast in a spreadsheet; about 3 hours a month.

## Personal Projects

### PP-01: tidyeval (open source)

- **Status:** `[ongoing]` maintained since 2023 · `[public]`
- **What:** Python library that generates subgroup performance reports from prediction logs.
- **Metrics:** Contributors from 4 organizations `[verified]` (GitHub contributor list).
- **Used in:** `resume.tex` (projects)

## Professional Development

- **PD-01:** Rust fundamentals course, 2025. Completed coursework; no production experience.
- Attended an ML systems conference in 2024; no talk given.

## Open Questions

- QH-03: confirm the failure-rate numbers from the incident tracker, then mark `[verified]`.
- QH-05: ask whether the prototype has an approved external description.
