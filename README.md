# 5 of 55 kidney cancer trials posted registry results within a year

Prepared for Pharosyn by Rounak Das, 16 December 2026

By 16 December 2026, 41 trials had first posted results more than 365 days after primary completion. Another 9 had no results posting in this registry. Among the 46 with posted results, the median interval was 433.5 days. The first rows identify studies where a commercial research team should check journals and congresses separately.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BPhase%5D%28PHASE2+OR+PHASE3%29+AND+AREA%5BPrimaryCompletionDate%5DRANGE%5B2019-01-01%2C+2023-12-31%5D+AND+AREA%5BOverallStatus%5DCOMPLETED&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Renal+Cell+Carcinoma)

The search selected completed phase 2 or 3 trials with actual primary completion in 2019–23, a renal cell or kidney cancer condition and explicit renal cancer or RCC title wording and a drug or biological arm. We measured days to the first posted results on ClinicalTrials.gov. Without a posting, days stop at 16 December 2026 and give only a lower bound. Each study had more than one year of observation.

Records without a posting come first. Within each group the longest observed intervals come first, then trial ID.

Primary completion is the last collection of primary outcome data. A registry posting is distinct from a journal paper or conference disclosure. No posting is evidence about this registry only. Studies can cover several cancers. The 365-day comparison is descriptive and does not assess compliance.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
