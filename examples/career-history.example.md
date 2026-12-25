# Career History: Jordan Rivera (FICTIONAL EXAMPLE)

> **This is a fictional example.** Jordan Rivera, Quillfield Health, Orbitwell Logistics,
> Westbrook University, and every metric below are invented to demonstrate the format.
> Your own record lives in the root [`career-history.md`](../career-history.md).

Notice how much more is recorded here than fits on the
[one-page example résumé](resume.example.pdf). The résumé draws on 17 of the 20 recorded
accomplishments (20 bullets, since two entries yield two bullets each), often compressed to one
line. The three unused entries (QH-05, QH-07, OL-05), the details, and the confidentiality notes
stay here for tailored résumés, interview stories, performance reviews, and promotion packets.

<!--
Status tags (see docs/resume/career-history-guide.md):
  [verified]      Confirmed by evidence (doc, dashboard, review, offer letter)
  [reported]      Stated by Jordan from memory; not yet checked
  [estimate]      Approximate number; must be phrased as approximate ("about", "~")
  [ongoing]       Work in progress; never present as completed
  [confidential]  Must not appear in any external document
  [internal-ok]   Fine to discuss in interviews at a high level, but not in writing
  [public]        Approved for résumés, portfolios, and other external documents
-->

_Last updated: 2026-12-20_

---

## Contact

- **Name:** Jordan Rivera
- **Location:** Portland, OR
- **Email:** jordan.rivera@example.com
- **Phone:** 503-555-0142
- **Links:** example.com/in/jordan-rivera (LinkedIn), example.com/jordan-rivera (portfolio)

## Professional Summary

Machine learning engineer (7 years) working on production ML in healthcare and logistics.
Strongest at model serving, evaluation design, and data quality. Increasingly doing technical
leadership: scoping projects, mentoring, and writing review standards.

---

## Employment History

### Quillfield Health

- **Location:** Remote (US)
- **Team:** Clinical ML Platform (7 engineers, reports to Director of ML)
- **Scope:** Owns serving and evaluation for clinical decision-support models
- **Disclosure:** Employer name and roles are `[public]`. Model internals and patient data are `[confidential]`.

#### Role: Senior Machine Learning Engineer, 2024-01 to present `[verified]`

Promotion letter dated 2023-12; see "Corrections and Superseded Claims".

##### QH-02: Subgroup evaluation harness for the triage model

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

##### QH-08: Shadow-traffic canary checks for model releases

- **Status:** completed (2025-02) · `[verified]` · `[public]`
- **Role:** Designer and implementer
- **Context:** Candidate models were compared offline only, so a regression that appeared on
  live request shapes could reach clinical users.
- **Approach:** Replayed a copy of live traffic against each candidate and compared its scores
  with the current model before promotion.
- **Metrics:** 3 regressed candidates blocked before deployment in the first year of use, February
  2025 to January 2026 `[verified]` (release tracker).
- **Technologies:** Python, Kubernetes, OpenTelemetry
- **Skills:** Release engineering, monitoring
- **Attribution:** Jordan designed and built the checks; the platform team reviewed them.
- **Used in:** `resume.tex` (master)

##### QH-09: Consolidated low-traffic models onto shared serving nodes

- **Status:** completed (2025-09) · `[estimate]` · `[public]`
- **Role:** Planned and carried out the migration
- **Context:** Six low-traffic models each had a dedicated serving deployment that sat mostly idle.
- **Approach:** Moved them to shared nodes with per-model request limits and kept each model's
  existing latency target as the acceptance test.
- **Metrics:** Hosting cost down about 25% `[estimate]`, from Jordan's reading of the monthly
  cost report; baseline is the combined cost of the six dedicated deployments. All six models
  stayed within their latency targets `[verified]` (platform dashboard).
- **Technologies:** Kubernetes, Terraform, Docker, AWS (SageMaker)
- **Skills:** Cost optimization, capacity planning
- **Attribution:** Jordan's project; the platform team approved the node changes.
- **Used in:** `resume.tex` (master)

##### QH-10: Input-drift monitoring for the triage model

- **Status:** completed (2025-06) · `[reported]` · `[public]`
- **Role:** Designer and implementer
- **Approach:** Weekly drift checks on the 30 highest-weight input features, with alerts routed
  to the on-call owner of the model.
- **Metrics:** 30 features monitored `[reported]`.
- **Technologies:** Python, PostgreSQL, Airflow
- **Skills:** Monitoring, data quality
- **Used in:** `resume.tex` (master)

##### QH-11: Service-level objectives for the triage API

- **Status:** completed (2024-09) · `[verified]` · `[public]`
- **Role:** Author, with clinical operations
- **Outcomes:** Agreed latency and availability objectives for the triage API with clinical
  operations, and added alerting that pages on-call when an objective is at risk.
- **Evidence:** SLO document (team wiki); alert configuration in the monitoring repository.
- **Skills:** Reliability engineering, stakeholder management
- **Used in:** `resume.tex` (master)

##### QH-05: Readmission-risk model prototype

- **Status:** `[ongoing]` (started 2026-06) · `[reported]` · `[internal-ok]`
- **Role:** Technical lead
- **Context:** Early exploration of a 30-day readmission risk model with two partner hospitals.
- **Notes:** Not launched. Never present it as deployed or as having outcomes. The partner
  hospital names are `[confidential]`.
- **Skills:** Problem scoping, stakeholder management, survival analysis
- **Used in:** none

##### QH-07: Vendor model evaluation for ambient documentation

- **Status:** completed (2025-04) · `[verified]` · `[confidential]`
- **Notes:** Evaluated three third-party transcription vendors. The vendor names, contract,
  and results are confidential. You may mention "evaluated third-party ML vendors" in an
  interview only with care; never put it in writing.
- **Skills:** Vendor evaluation, LLM/ASR evaluation
- **Used in:** none

#### Role: Machine Learning Engineer, 2022-03 to 2023-12 `[verified]`

##### QH-01: Rebuilt the triage model serving path

- **Status:** completed (2023-08) · `[verified]` · `[public]`
- **Role:** Technical lead and primary implementer
- **Context:** The clinical triage model ran as a batch job and a slow synchronous API. Nurses
  waited several seconds during intake, so most sites stopped using the score in real time.
- **Responsibilities:** Profiled the request path, designed the new serving architecture, and
  implemented the feature cache and model server changes.
- **Approach:** Moved feature lookups to a precomputed cache, replaced per-request model loading
  with a long-lived server, and added request-level tracing.
- **Technologies:** Python, PyTorch (model export), FastAPI, Redis, ONNX Runtime, OpenTelemetry, Kubernetes
- **Challenges:** HIPAA constraints on caching patient features; there was no staging traffic
  that looked like production.
- **Outcomes:** Real-time scoring re-enabled during nurse intake.
- **Metrics:** p95 latency 820 ms → 310 ms `[verified]`, from the Q3 2023 platform dashboard
  screenshot in the performance review packet.
- **Evidence:** 2023 H2 performance review; platform latency dashboard (internal).
- **Skills:** ML serving, performance profiling, system design
- **Attribution:** Individual design and implementation; on-call rollout shared with 2 teammates.
- **Used in:** `resume.tex` (master)

##### QH-03: Migrated batch feature pipelines to Airflow

- **Status:** completed (2023-01) · `[reported]` · `[public]`
- **Role:** Lead of a 3-engineer effort
- **Context:** Cron-scheduled feature jobs failed silently, so the team learned about failures
  from downstream users.
- **Approach:** Rebuilt 22 jobs as Airflow DAGs with retries, SLAs, and alerting.
- **Metrics:** Failed nightly runs from about 9/month to about 1/month `[estimate]`, from Jordan's
  memory of the incident tracker. Phrase this with "about".
- **Technologies:** Airflow, dbt, Python, SQL, Bash (the old cron jobs), PostgreSQL, Docker, AWS (S3, ECS)
- **Skills:** Data engineering, project leadership
- **Attribution:** Team of 3; Jordan planned the migration and wrote roughly half of the DAGs.
- **Used in:** `resume.tex` (master)

##### QH-06: On-call runbook overhaul

- **Status:** completed (2022-11) · `[reported]` · `[public]`
- **Outcomes:** Rewrote 12 runbooks; new engineers now handle their first on-call shift
  without shadowing for a full rotation.
- **Skills:** Operational excellence, documentation
- **Used in:** `resume.tex` (master)

##### QH-04: Model review checklist and mentoring

- **Status:** completed (2023-05) · `[verified]` · `[public]`
- **Role:** Author and mentor
- **Outcomes:** Wrote the model review checklist used for every release since mid-2023.
  Mentored 2 junior engineers through their first production launches.
- **Evidence:** Team wiki page history; mentee feedback in the 2023 review.
- **Skills:** Mentoring, technical writing, engineering standards
- **Used in:** `resume.tex` (master), as two bullets

---

### Orbitwell Logistics

- **Dates:** 2019-06 to 2022-02
- **Title:** Machine Learning Engineer `[verified]`
- **Location:** Seattle, WA
- **Team:** Forecasting (4 engineers)
- **Disclosure:** `[public]`

#### OL-01: Delivery-time forecasting model

- **Status:** completed (2020-09) · `[verified]` · `[public]`
- **Role:** Primary modeler
- **Context:** Dispatch estimated delivery windows with a distance-based heuristic.
- **Approach:** Gradient-boosted model on route, weather, and depot-load features, with
  quantile outputs for delivery windows.
- **Metrics:** MAE down 18% versus the heuristic `[verified]` (final launch report, full pilot
  quarter). Used at 40+ depots `[verified]`.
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

#### OL-06: Route-feature service

- **Status:** completed (2021-10) · `[estimate]` · `[public]`
- **Outcomes:** Replaced hand-maintained route lookup tables with a PostGIS-backed feature
  service. Ended a weekly manual refresh `[reported]`.
- **Metrics:** Forecast feature build time from about 45 minutes to about 10 `[estimate]`, from
  Jordan's memory of pipeline run times; no log kept.
- **Technologies:** PostGIS, Python, Airflow
- **Skills:** Data engineering, geospatial
- **Used in:** `resume.tex` (master)

#### OL-04: Routing Visualizer (internal tool)

- **Status:** completed (2021-05) · `[verified]` · `[public]`
- **Outcomes:** Internal map tool overlaying predicted and actual delivery routes; used in
  weekly operations reviews. Replaced manual spreadsheet comparisons.
- **Metrics:** Review preparation from about 2 hours to about 20 minutes `[estimate]`, from an
  operations analyst's recollection. Phrase this with "about".
- **Technologies:** TypeScript, D3, PostGIS
- **Used in:** `resume.tex` (projects), as two bullets

- **OL-05** · completed (2020-02) · `[reported]`: Won 2nd place in the internal hackathon with a
  discrete-event simulator for depot staffing. Used in: none.

---

### Westbrook University Transportation Lab

- **Title:** Data Analyst Intern
- **Dates:** Summers 2017 and 2018
- **Location:** Westbrook, OR

#### WU-01: Transit ridership analysis

- **Status:** completed (2018-08) · `[verified]` · `[public]`
- **Outcomes:** Cleaned and analyzed 2 years of ridership data; Jordan is acknowledged in the
  resulting route-planning paper (not a co-author).
- **Attribution:** Acknowledged contributor. Do not say "co-authored".
- **Used in:** `resume.tex` (master)

#### WU-02: Ridership export standardization

- **Status:** completed (2018-07) · `[reported]` · `[public]`
- **Outcomes:** Wrote a Python script that standardized ridership exports from 3 transit
  agencies into one schema.
- **Technologies:** Python, pandas
- **Used in:** `resume.tex` (master)

---

## Education

- **M.S., Computer Science**, Westbrook University, 2017-09 to 2019-06 `[verified]`
  - Thesis: _Calibrating Delivery-Time Forecasts under Distribution Shift_
- **B.S., Applied Mathematics, Minor in Statistics**, Westbrook University, 2013-09 to 2017-06 `[verified]`

## Certifications

- Certified Kubernetes Application Developer, Cloud Native Computing Foundation, 2024, valid
  through 2027 `[verified]`. Shown only if the optional Certifications section is switched on.
- AWS Certified Machine Learning – Specialty, 2021 `[verified]` (expired 2024). Do not list as current.

## Skills

| Area | Skills | Evidence |
|---|---|---|
| Languages | Python (expert), SQL (advanced), TypeScript (working), Bash | QH-01, QH-03, OL-04 |
| ML & data | PyTorch, scikit-learn, XGBoost, pandas, MLflow, Airflow, dbt | QH-01, QH-02, QH-03, OL-01 |
| Serving & quality | FastAPI, Redis, ONNX Runtime, OpenTelemetry, Great Expectations | QH-01, QH-08, OL-02 |
| Infrastructure | Docker, Kubernetes, AWS (SageMaker, S3, ECS), PostgreSQL, Terraform | QH-01, QH-03, QH-09 |
| Practices | Evaluation design, subgroup analysis, data validation, ML system design, mentoring | QH-02, OL-02, QH-01, QH-04 |
| Learning | Rust (coursework only; no production use), LLM evaluation | PD-01, QH-07 |

## Leadership and Collaboration

- Led a 3-engineer migration (QH-03); mentored 2 engineers (QH-04).
- Ran the Clinical ML reading group, 2023–2024 `[reported]`.

## Research and Publications

- M.S. thesis, _Calibrating Delivery-Time Forecasts under Distribution Shift_, Westbrook
  University, 2019 `[verified]`. Shown only if the optional Publications section is switched on.
- Acknowledged contributor, route-planning study, Westbrook Transportation Lab, 2019 (see WU-01).
  Not an author.

## Awards and Recognition

- 2nd place, Orbitwell internal hackathon, 2020 (OL-05).
- Quillfield "Platform Impact" peer award, 2023 `[verified]`.

## Volunteer Experience

- Data volunteer, Portland Food Bank Network, 2022–present `[reported]`. Built a weekly
  donation forecast in a spreadsheet; about 3 hours a month.

## Projects

### PP-01: tidyeval (open source)

- **Status:** `[ongoing]` maintained since 2023 · `[public]`
- **What:** Python library that generates subgroup performance reports from prediction logs.
- **Outcomes:** Reports include bootstrap confidence intervals since v0.3 (2024-05) `[verified]`.
- **Metrics:** Contributors from 4 organizations `[verified]` (GitHub contributor list). Test
  suite covers 92% of the codebase `[verified]` (CI coverage report, 2026-09).
- **Attribution:** Jordan maintains the library and wrote the confidence intervals and the test suite.
- **Technologies:** Python, pandas, GitHub Actions
- **Used in:** `resume.tex` (projects), as two bullets

The Routing Visualizer project is recorded as OL-04 under Orbitwell Logistics.

## Professional Development

- **PD-01:** Rust fundamentals course, 2025. Completed coursework; no production experience.
- Attended an ML systems conference in 2024; no talk given.

## Résumé Wording

Bullets as printed in `resume.tex`, by entry. Metrics are exactly as printed.

- QH-02: Designed an offline evaluation harness that scores the clinical triage model across 14
  patient subgroups, surfacing a recall gap the team closed before the 2024 release
- QH-08: Added shadow-traffic canary checks to model releases, blocking 3 regressed candidates
  before deployment
- QH-09: …cutting hosting cost by about 25% while holding every model to its existing latency targets
- QH-10: Set up weekly input-drift monitoring on 30 key triage-model features, routing alerts to
  the on-call owner
- QH-11: Defined latency and availability objectives for the triage API with clinical operations,
  and added alerting that pages on-call when an objective is at risk
- QH-01: … cutting p95 latency from 820 ms to 310 ms and restoring real-time scoring during nurse intake
- QH-03: Led a 3-engineer migration of 22 batch feature jobs to Airflow, cutting failed nightly
  runs from about 9 a month to about 1
- OL-01: … lowering mean absolute error 18% against the distance-based heuristic; used by dispatch at 40+ depots
- OL-06: … cutting forecast feature build time from about 45 minutes to about 10 and ending a
  weekly manual refresh
- OL-04: … from about 2 hours to about 20 minutes
- PP-01: … with contributors from 4 organizations; … a test suite covering 92% of the codebase

Unused wording kept for tailoring:

- OL-05: Won 2nd place in an internal hackathon with a discrete-event simulator for depot staffing
- QH-02 (short form): Built a 14-subgroup evaluation harness for the clinical triage model

## Corrections and Superseded Claims

- **Title at Quillfield, 2022-03 to 2023-12.** An older résumé said "Senior Machine Learning
  Engineer since 2022". The offer letter says Machine Learning Engineer; the promotion letter is
  dated 2023-12. Use the two-role dates above.
- **OL-01 error reduction.** The launch-week dashboard showed 22% lower MAE; the final launch
  report, covering the full pilot quarter, shows 18%. Use 18%. Never print 22%.
- **WU-01 authorship.** An early draft said "co-authored a route-planning study". Jordan is
  acknowledged, not an author.

## Open Questions

- QH-03: confirm the failure-rate numbers from the incident tracker, then mark `[verified]`.
- QH-05: ask whether the prototype has an approved external description.
- QH-09: get the monthly cost report numbers to replace the estimate.
- OL-06 and OL-04: no logs survive for the pipeline run times or the review-prep time; keep as estimates.
