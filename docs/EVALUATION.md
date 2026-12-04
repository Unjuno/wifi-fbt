# Reproducible evaluation plan

**H (testable hypothesis)**: adding Wi-Fi-derived action states improves movement onset detection or naturalness relative to the HMD-only baseline, without causing substantially more unintended motion.

**T (minimum study)**: engineering trials with 3 users in 2 rooms, then an exploratory beta with >=10 users in >=2 rooms. Each participant performs idle, in-place stepping, squat, and rise with 10 repetitions per condition. Keep held-out recording sessions and held-out people; do not leak temporally adjacent windows between train/test. Randomize A/B presentation order for naturalness ratings.

**D (suggested engineering gates, not verified measurements)**:

- Output rate >=30 Hz, target 60 Hz
- Movement-onset latency p95 <=300 ms from independently recorded onset to tracker output
- <=1 unintended movement per 5-minute idle session
- Macro-F1 >=0.80 on previously unseen sessions for action classification
- Require a clearly reported improvement over HMD-only baseline; avoid declaring superiority solely based on a prettier animation

**C (alternative explanations)**: CSI may detect arms/furniture instead of legs; the model may memorize a room; visual motion may look plausible while contradicting the user's intent; extra latency may eliminate any benefit.

**U (uncertainty)**: record capture clock offset/drift, sample dropout, room geometry, Wi-Fi traffic, human labeling delay, PC CPU/GPU and clock, input/output update rates and batching. Use confidence intervals based on participant/session groups, not correlated per-frame samples. Report combined uncertainty for an explicitly defined measured quantity when the error model is available; no fabricated uncertainty figures.

For performance comparisons, publish CPU/GPU model, operating system, Python version, radio settings, pipeline stage timings, batch size, warm-up, number of trials and median/p95. The synthetic demo is not an accuracy benchmark.
