[中文](README.md) | **English**

# Dukou (渡口) · AI Business Analytics for Cross-border E-commerce

**Cross-border E-commerce AI Analytics**　|　AI product manager personal practice · Level 1

**When AI gives the right numbers, can operators make the right call?** I tested SQLBot with 60 simulated orders, turned what its first answers missed into an interactive business review prototype, and then ran a controlled trial with a real person to check whether ready-made AI answers help someone deliver correct results faster.

**Online demo:** [Open the review prototype →](https://sjiayi093-debug.github.io/cross-border-ecommerce-ai-analytics/)

Linked documents and the prototype are in Chinese: [evaluation](testing/evaluation_report.md) · [PRD](docs/PRD.md) · [prototype source](design/index.html) · [controlled trial](business-value/review.md) · [architecture](deployment/status.md)

## At a glance (STAR)

| | |
| --- | --- |
| **Situation** | AI querying returns numbers, but operators may still not reach the right judgment. |
| **Task** | Test whether ready-made AI answers can support a business review, and design for the gaps. I owned topic, acceptance criteria, design trade-offs and answering. |
| **Action** | Asked 30 questions over 60 simulated orders; turned the misses into a replayable prototype; ran a 1-person, 3-question trial and 5-user feedback. |
| **Result** | 28/30 first answers met requirements; the trial did not keep quality, so no rollout is advised; all 5 found the highest-margin country, but none would put it straight into a weekly report. |

## Users and pain point

**For (assumed, no interviews):** cross-border e-commerce operators preparing weekly reports, and the people who check their conclusions.

**Pain:** AI querying returns tables and numbers but may leave out trends, analysis and advice; the operator still has to judge whether the conclusion is usable.

![Offline prototype: country sales ranking on the left, my business reading and next check on the right](design/market.png)

## Three results, three different denominators

|Question|Result|Product judgment|
|---|---|---|
|Did SQLBot's first answer meet all requirements?|[28/30, 93.33%](testing/formal_cases.csv). All 24 numeric questions were calculated correctly; 6 abnormal questions were reasonably refused|E07 missed the trend and peak; E15 missed business advice. Score correct calculation and task completion separately|
|Does the design work end to end?|[11/11 historical questions replay](design/checks.json)|Metric switching, date coverage notes, SQL check and safe rephrasing. The live model was not retested|
|With correct reference values, can a person answer well?|[One person, three questions](business-value/scores.json): manual spreadsheet 1/3 correct, with historical answers 0/3 correct|**Quality was not maintained.** Do not recommend rollout on this basis|

The two rounds took 213.229 s and 58.996 s, 72.33% shorter. The first question accounts for 82.19% of the difference, and the two rounds share no correctly answered question. Fixed order, repeated questions and a single participant limit the conclusion. It does not show faster work at equal quality, causation or commercial gain. The assisted group used SQLBot's historical values, not the prototype's pre-written readings.

## From problem to design

|Observation|Design decision|How to check|
|---|---|---|
|Japan ranked first in sales, Korea first in margin. The E15 first answer gave a table without analysis|Separate scale from efficiency and prompt a cost structure check|[Check view](design/verify.png) · [historical SQL and results](testing/evidence/records.json)|
|E07 covers 55 calendar days, only 35 with orders|Mark zero-filled days; show sample range with monthly change|[Original chart](screenshots/round1/E07.png) · [trend design](design/trend.png)|
|No age or gender data, so customer segments cannot be answered|Keep the refusal; explain the limits of substitute metrics before rephrasing|[Error path](design/missing.png) · [narrow screen](design/mobile.png)|

[Market, competitors and needs](research/stage3.md) are based on official sources and local tests. User personas are unverified assumptions; no user interviews were done. In the assisted round, the final total-sales-quantity answer summed only 6 rows. A design worth testing next is checking the question and filter range before submitting; current logs cannot determine the cause.

## Prototype feedback

5 real users: a student who shops online often, an office worker who cooks, a person not used to digital products, an operations worker and a person with design and technical background. A small sample: it shows where problems are, not a statistical conclusion. This is feedback on the prototype, separate from the one-person trial above.

| Measure | Result |
| --- | --- |
| Finding the country with the highest margin | all 5 alone |
| Understanding the evidence panel | yes 1, partly 3, no 1 |
| Knowing why a missing field cannot be answered | yes 4, vaguely 1 |
| Would put it in a weekly report | yes 0, after checking 4, no 1 |
| More helpful than the AI table alone | yes 4, about the same 1 |

> "I can't read the JSON and SQL." (translated)

Still missing in their view: currency, ad spend and refunds, and there are only 60 orders.

**Changed as a result:** the evidence panel starts with one plain sentence, and raw results and SQL are folded one level deeper. No retest yet.

## Failure cases

1. **Right numbers, no analysis (E15).** The four-country table was correct, but the first answer lacked the requested analysis and advice. Fix: show scale and efficiency separately, with a next check and the limits of the evidence.
2. **A chart without a reading (E07).** The line and zero-filling were right, but trend and peak were missing. Fix: daily view, with the reading kept apart from the raw result.
3. **Reference answers, still wrong.** The assisted round got 0 of 3 fully correct; one total summed only 6 of 60 rows. Logs cannot determine why. Next to test: show the question's conditions beside the actual filter before submitting.

The controlled trial had one participant and no quotes were recorded.

## Try it locally

Download and unzip the project, then open these HTML files in a desktop browser (GitHub only shows the source). Both work offline with no account, model key or Docker.

1. [Review prototype](design/index.html): choose 市场表现 → 利润率 → 核查依据 (market → margin → evidence) to check Korea's rank and the original SQL. Then try the daily trend and missing field views. Only fixed questions are supported; new readings are pre-written examples.
2. [Trial tool](business-value/trial.html): filter the table by hand, then check against historical answers. You can download your record. The new version exports relative milliseconds and events. Answers stay on your computer; do not commit them to a public repository.

## Evidence and reproduction

The [simulated workbook](data/sqlbot_sales_demo.xlsx) has 60 unique orders and 10 fields. Currency is unknown; profit subtracts only product cost and shipping. Dates were imported as text. The [deployment check](deployment/S1-002.json) and [technical notes](deployment/status.md) record the environment and the limits of the model-chain evidence.

With Python 3.11+ and openpyxl 3.1.5, run these read-only commands from the project root. They do not call any model.

```bash
python3 scripts/check_sales.py
python3 scripts/verify_stage2.py
python3 scripts/score_trial.py
```

- The first should give 649 items, sales 42,480, profit 17,987.
- The second checks the [30-question baseline](testing/formal_expected.json) and [test workbook](testing/test_results.xlsx). The first ten questions are a subset. Judging text and charts included human review.
- The third recalculates from the workbook and [six answers](business-value/trial.json), comparable with the [frozen scores](business-value/scores.json). The cost at 30 CNY per hour is only a scenario estimate; the historical model bill is unknown.

### Score a new record

Replace the example path with your downloaded JSON file; keep the quotes if the path has spaces.

```bash
python3 scripts/score_trial.py "/path/to/S5-trial-example.json"
```

Without a path it re-checks the frozen stage 5 record. With a path it only reads that file and prints results; nothing is overwritten. The script accepts both record formats for the same workbook and six-question order. The new one uses `offset_ms`, milliseconds from the first question; the old `at` is an ISO time with time zone, converted in memory only. Do not mix the fields. Skipped counts as wrong, and both E28 numbers must be correct. `scenario_only` in the output is only an estimate under an assumed rate.

### First-round standard charts

The charts for the [first-round cases](testing/test_cases_round1.csv) and [expected answers](testing/expected_results.json) are in the charts folder. They are computed from simulated data and are not SQLBot's original screenshots. "Pending" in the first-round file is the design-time status; see the formal evaluation for results.

[Overview](testing/charts/totals.png) · [Sales by country](testing/charts/countries.png) · [Product volume](testing/charts/products.png) · [Margin](testing/charts/rates.png) · [Daily trend](testing/charts/daily.png)

## Contribution and limits

- **Mine:** business topic, local deployment, questions and acceptance criteria, design trade-offs, answering as the participant and stage sign-off.
- **SQLBot Community 1.10.4 and DeepSeek:** the original querying, SQL generation, results and charts. This project does not include SQLBot source code or model services.
- **Codex:** research checks, script and page implementation, browser checks, documentation and recalculation. My design page is not connected to a live system.

The published copy removes real people and the absolute times of historical model records, keeping relative times, durations, questions, answers and failures. Original evidence and archives are kept locally.
