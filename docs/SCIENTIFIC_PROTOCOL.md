# Scientific protocol for hybrid SGP4 residual correction

**Draft for supervisor review.** The study concerns Brazilian CubeSats in low Earth orbit (LEO). No cohort, source access, model performance or operational capability has been established. See the [decision log](DECISIONS.md) and [implementation plan](IMPLEMENTATION_PLAN.md).

## Problem and objective

A correction that reduces average position error may still make particular forecasts substantially worse. The objective is to measure whether an adaptive guardrail can retain a predictive gain over the SGP4 baseline while reducing the frequency and magnitude of harm relative to applying every ML correction. The unit of comparison is one object, forecast issue time and requested horizon, evaluated against one common reference.

The preliminary proposal (§§3–4) motivates learning a residual on top of a physical propagator. The September research brief (§§1–3) narrows the problem to Brazilian CubeSats and correction reliability. The November literature review (Figure 1 and §§5–6) distinguishes learning a correction, establishing evidence of improvement and deciding when to use it. Its heterogeneous references and examples of degradation motivate paired comparisons. Anomaly detection remains a possible extension. No earlier experiment supplies input or benchmark values.

## Research questions and directional hypotheses

Let **B** denote the SGP4 baseline, **M** the same baseline plus the full ML correction, and **G** the same correction subject to an adaptive guardrail. For method j, define e_j as the Euclidean position discrepancy from the reference in km and d_j = e_j − e_B. A positive d_j is harmful. Define F_j as the fraction with d_j > 0 and L_j as the mean of max(d_j, 0) over **all** eligible forecasts, including fallback.

| Question | Proposed test on paired forecasts |
|---|---|
| RQ1. How does baseline discrepancy vary with horizon, and can residual correction reduce it? | Describe B by horizon and RTN component. H1 predicts mean d_M < 0. |
| RQ2. Can a decision at forecast time reduce harmful corrections while preserving gain? | H2 requires all three inequalities together. F_G < F_M, L_G < L_M and mean d_G < 0. Rejecting everything ties B and fails the gain criterion. |
| RQ3. Does the benefit transfer to Brazilian CubeSats unseen during development? | H3 predicts the H2 inequalities on the untouched Brazilian transfer set. Report each object and horizon, including reversals, alongside the international comparison. |

Proposed primary analysis uses one prespecified horizon and equal weight per satellite, averaging within each satellite first. Evaluate H1 and H2 on unseen international objects and H3 separately. For each inequality the null includes equality and the opposite direction. Freeze the horizon, minimum support, uncertainty procedure and decision rule before examining test errors. Report inconclusive evidence when precision is insufficient.

## Assumptions to challenge

The study assumes that residuals contain patterns observable at issue time, that international training objects cover relevant Brazilian flight conditions and that a reliability score can identify elevated risk before a correction is applied. Check these assumptions with the unrestricted comparison, training support diagnostics and harm rates by score band. Inspect whether missing reference matches cluster by object, age or period. Sparse or selective matches limit the population to which a result applies.

## Forecast and reference contract

1. **Issue time.** Choose a schedule independently of later records. At issue time t₀, select the latest eligible GP record A for that object with epoch t_A ≤ t₀ and documented availability by t₀. Use only versions actually available then. Retain epoch, publication or first verified availability, and retrieval time separately. A historical download cannot establish prior availability. With unknown availability, restrict analysis to a separately labeled retrospective scenario with explicit timing assumptions.
2. **Target time.** Set t = t₀ + h. Candidate horizons are 24, 48 and 72 hours, plus 168 hours if coverage permits. Keep lead time h, input age t₀ − t_A and propagation interval t − t_A distinct. Freeze features and predictions before matching evaluation records.
3. **Proxy.** The initial design compares A propagated to the epoch of a later GP record B′ with B′ evaluated at its own epoch. This supports a retrospective comparison at realized horizons. For fixed lead times, the proposed extension selects the latest same-object epoch in (t₀, t] within a prespecified tolerance of t, from records released after issue. Propagate that record to t as well. Log the offset and revision rule. At zero offset the definitions coincide. Keep analyses separate and count unmatched targets. Never derive a requested horizon, feature or decision from a future match.
4. **State convention.** Use an established library with direct GP/OMM initialization for both records. Verify source time scale, UTC conversion, gravity constants, library version and TEME output before comparison. Use position in km and velocity in km/s. Check each propagation status and finiteness. An invalid baseline leaves no fallback. A missing or invalid reference leaves an unscored forecast. Report both counts separately.
5. **Position target.** At t use the baseline state (r_B, v_B) to construct R = unit(r_B), N = unit(r_B × v_B), T = N × R. With Q = [R T N] as columns, learn y = Qᵀ(r_ref − r_B) in radial, transverse and normal (RTN) components. Apply a predicted RTN correction c as r_B + Qc. Reject undefined bases and log the reason. Velocity defines the basis and is outside the correction target.

A later GP record measures catalog consistency. Shared orbit estimates, revisions and reference propagation can bias this proxy. Absolute orbital accuracy requires separate evidence. Evaluate independent ephemerides only after checking provenance, time scales, frame transformations and alignment. Report each reference separately.

## Leakage controls and comparison

- Freeze cohort assignments, time boundaries and record identities before forming examples or fitting anything. Use disjoint international objects for training, validation, calibration and test sets in the transfer study. Reserve Brazilian objects for zero-shot testing. Keep model development chronologically earlier than the forecasts it evaluates.
- Build pairs within partitions. Track every input, revision family, history window and label. Purge boundary crossings and embargo for lookback, horizon, matching tolerance and publication delay. Require labels to be available by the relevant fit or selection cutoff. Audit actual overlap even after imposing a gap.
- Evaluate later periods for previously seen objects in a separate blocked temporal study. If Brazilian calibration is approved, use an earlier Brazilian calibration set and a disjoint later test period. Freeze both designs before examining Brazilian outcomes. Keep this scenario separate from zero-shot transfer.
- Fit preprocessing, training support statistics and regressors on training data only. Compare a simple residual predictor and a random forest on validation data. Reserve calibration data for the chosen policy's thresholds. Freeze all artifacts before testing.
- Start with a fixed magnitude cap as a simple comparator. For an adaptive candidate, use horizon, predicted correction norm and distance from training support. Test whether higher scores predict harm on development data. Dispersion is only a candidate signal. For example, accept low-risk proposals in full, cap the norm or attenuate the vector at intermediate risk, and reject at high risk. Compare limiting and attenuation separately. On rejection or an invalid proposal, return the original valid baseline position directly. Log the action and reason. No guardrail guarantees improvement.

## Evaluation and limitations

Use the same eligible rows across methods. Reconcile missing predictions and exclusions by reason. Record implementation failures separately. Report by satellite, horizon and period, including counts, sample dispersion, median, mean, RMSE, P90 and P99 of 3D discrepancy, and component MAE in the same RTN basis. For percentage gain use 100 × (mean e_B − mean e_j) / mean e_B.

Report improvements, ties, F, L, mean excess km conditional on harm and extreme increases. Report fractions above 2× and 5× baseline with a prespecified near-zero denominator rule and excluded counts. Retain absolute differences for these rows. Mark empty conditional groups as undefined. Show action frequencies, the fraction receiving any correction, risk among corrected forecasts and the trade-off between coverage and error. Compare against a fixed cap and an always-reject control. If prediction intervals are produced, check empirical coverage and width.

Estimate paired differences with uncertainty intervals by resampling satellites and contiguous time blocks where support allows. Preserve method pairing and dependence across horizons. Sparse histories, correlated errors, domain shift and selective reference availability may limit inference. Report unsupported strata and individual outcomes explicitly. Avoid generalizing beyond observed coverage.
