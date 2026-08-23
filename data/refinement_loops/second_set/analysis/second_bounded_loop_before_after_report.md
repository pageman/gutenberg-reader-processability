# Additional Bounded Loop: Before-versus-After Report

## Decision

The additional bounded refinement set completed **one of four permitted rounds** and then stopped. Its 1.0% acceptance rate was below the predeclared 2% threshold. This is the intended convergence behavior: the loop did not spend the unused rounds producing variants with insufficient validated proxy improvement.

![Before-versus-after bounded-loop comparison](before_after_bounded_loop_comparison.png)

*Figure 1. Processability-proxy trajectory across the two bounded loop sets. The line shows the current accepted-parent mean; bars show accepted artifacts per loop set. The second set added only ten strict score improvements, which triggered its early-stop rule.*

| Metric | Before any loop | After first loop | After second loop | Change, first-to-second baseline |
|---|---:|---:|---:|---:|
| Mean proxy (/4) | 3.9190 | 3.9376 | 3.9384 | +0.0008 |
| Net change from published original-loop baseline | 0.0000 | +0.0190 | +0.0194 | +0.0008 |
| Accepted improvements in set | -- | 178 | 10 | -- |
| Candidates evaluated in set | -- | 2,000 | 1,000 | -- |
| Acceptance rate in final round | -- | 1.7% | 1.0% | -- |
| Mean accepted gain in final round | -- | 0.080/4 | 0.080/4 | -- |
| Structural failures | -- | 0 | 0 | -- |

## Interpretation

The second loop began from the first loop's final accepted-parent state: **3.9376/4**. It ended at **3.9384/4**, an incremental change of **+0.0008/4**. Ten companions achieved a strict positive gain; 990 candidates tied or did not improve their parent under the declared proxy. The gain is real within the experiment's deterministic scoring model, but it is small compared with the first loop's **+0.0190/4** published gain.

This pattern indicates diminishing returns. The first loop repaired the most visible missing support functions. The second loop had fewer remaining structural gaps to repair because the current parent state already retained source links, non-replacement language, terms, boundaries, verification, and next-step structure. A further self-optimization round would be unlikely to generate meaningful proxy movement without changing the scoring rule, which would break comparability.

## Before-versus-after integrity check

The prior loop was preserved unchanged. The additional loop used the final first-loop parent artifact for each of the 1,000 works. Independent verification confirmed 1,000 second-loop records, ten accepted artifact files, strictly positive deltas for every accepted artifact, retained source-preservation language, one workspace update, zero structural failures, a baseline equal to the first-loop final mean, and the correct early-stop reason.

## Recommendation

Treat **3.9384/4** as the current proxy ceiling for this particular companion architecture and deterministic feature model. Do not launch a third corpus-wide self-refinement set. The next valuable measurement is a human-reader study that tests whether accepted second-loop artifacts improve source comprehension, navigation, confidence calibration, and perceived preservation of voice relative to their parents and rejected candidates.
