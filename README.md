<h1 align="center">Video Consistency with SenSa<br>on ORBIA v1.1</h1>

<p align="center">
  <a href="SenSa-ORBIA.pdf"><b>Technical report</b></a> &nbsp;·&nbsp;
  <a href="https://orbia-bench.github.io/#leaderboard">Official leaderboard</a> &nbsp;·&nbsp;
  <a href="results.csv">Results CSV</a> &nbsp;·&nbsp;
  <a href="#verification">Verification</a> &nbsp;·&nbsp;
  <a href="CITATION.cff">Cite this study</a>
</p>

<p align="center">Gary Djigo<br><sub>Independent researcher · France · 31 December 2026</sub></p>

When a camera revisits a region outside the starting view, does the generated scene still agree with its first appearance? SenSa scored **88.85 for generated-content persistence**, second among 35 entries. Its **overall score of 63.81** placed it **12th of 35** across all control interfaces on the [ORBIA v1.1 leaderboard](https://orbia-bench.github.io/#leaderboard).

[![SenSa and the median of 35 ORBIA entries. Persistence was 30.02 points above the median. Visual quality was 17.54 points below.](comparison.png)](SenSa-ORBIA.pdf)

## What survives a revisit?

The Camera submission covered 720 cases, including 480 short and 240 minute-long videos. Input preservation concerns content visible in the starting image. Persistence concerns content first generated during the exploration. This distinction lets us measure whether a scene remains recognizable after it leaves the field of view.

| Dimension | SenSa | Median | Rank of 35 | Weight |
|---|---:|---:|---:|---:|
| Control alignment | 71.42 | 56.72 | 10 | 25% |
| Visual quality | 54.61 | 72.15 | 34 | 25% |
| Input preservation | 73.73 | 59.92 | 6 | 10% |
| **Generated-content persistence** | **88.85** | 58.83 | **2** | 10% |
| 3D self-consistency | 67.52 | 67.39 | 17 | 10% |
| Temporal stability | 51.61 | 48.67 | 13 | 20% |
| **Overall** | **63.81** | **57.98** | **12** | **100%** |

Only Atlas scored higher for persistence, at 90.59. Visual quality was SenSa’s largest deficit relative to the median. It has 2.5 times the weight of persistence in the overall score.

The ranks and medians are our calculations from the displayed scores on 31 December 2026, with the interface filter set to all models. The [comparison counts](standing.csv) include SenSa in the equal column. A rank is one plus the number of strictly higher scores.

## From six dimensions to one score

ORBIA v1.1 combines the dimensions using a weighted geometric mean. Applying the [published weights](https://github.com/worldbench/Orbia/blob/d5b11045e99b73138228f317ef2dcf1a9784f5f2/src/metrics/scoring.json) to the displayed values gives **63.81065**, which rounds to 63.81.

```text
Overall = (71.42 × 54.61)^0.25 × (73.73 × 88.85 × 67.52)^0.10 × 51.61^0.20
```

Two diagnostics provide additional context. SenSa reached both revisit checkpoints in **68.8%** of cases. Tail quality was **0.00** for the lowest-scoring tenth of five-second windows. Neither diagnostic receives a separate weight in the six-term calculation.

## Verification

Run the following commands with Python 3.10 or later. The first check works offline using the Python standard library. The second reads the organizer’s public leaderboard over HTTPS.

```sh
git clone https://github.com/sensa-jepa/sensa-orbia.git
cd sensa-orbia
python -I -B verify.py
python -I -B verify.py --live
```

The [checker](verify.py) verifies the archived files, reconstructs the overall score and derives the ranks from the comparison counts. Online mode checks all nine SenSa values and recalculates ranks and medians from the live table. It does not rerun the video models or the ORBIA evaluator.

[SHA256SUMS](SHA256SUMS) records the file checksums for this snapshot. Later changes to the leaderboard can affect live rankings.

## Sources and related work

- [Official ORBIA leaderboard](https://orbia-bench.github.io/#leaderboard) · Search for SenSa with all interfaces selected.
- [Evaluation protocol](https://github.com/worldbench/Orbia/blob/d5b11045e99b73138228f317ef2dcf1a9784f5f2/docs/evaluation.md) · Definitions of the six dimensions and diagnostics.
- [ORBIA v1.1 release notes](https://github.com/worldbench/Orbia/blob/d5b11045e99b73138228f317ef2dcf1a9784f5f2/docs/v1.1.md) · Changes to aggregation and temporal stability.
- [SenSa on Map-Free](https://github.com/sensa-jepa/sensa-map-free) · Camera localization from a short query sequence.
