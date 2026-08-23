# Bounded Gutenberg Companion Improvement Loop

## Objective

The loop may create a new companion only when it improves the existing layered companion on the established deterministic reader-processability proxy while preserving source identity, source link, adaptation limit, and non-replacement language. More output is not itself an improvement.

## Candidate and acceptance rule

Each round generates at most one candidate for each of the 1,000 parent companions. A candidate must include the headings **Scan**, **Essential Terms**, **Use**, **Boundaries**, **Verify**, **Next Reading Step**, and **Source and Limit**; its canonical Gutenberg URL; and the exact sentence, “This guide does not replace the original text.” It must use no new biographical, historical, or scholarly facts beyond its parent card and companion.

The loop accepts a candidate only when all structural checks pass and its score strictly exceeds the parent score under the predeclared amalgam-base deterministic proxy. A tie is rejected. A failed or rejected candidate remains in the round log but does not overwrite its parent.

## Ceiling and convergence

The loop has a hard ceiling of four rounds and at most 1,000 candidates per round. It stops early if either of these conditions occurs:

| Stop condition | Rationale |
|---|---|
| Fewer than 2% of candidates are accepted in a completed round | The candidate generator no longer produces enough score-improving artifacts to justify another full pass. |
| Mean score gain among accepted artifacts is below 0.03/4 for two consecutive rounds | Improvements are too small to justify continued corpus-wide refinement. |
| Four rounds complete | A hard budget prevents open-ended self-optimization. |
| Source-preservation or structural failure exceeds 5% of a round | The loop stops for human review rather than optimizing around a broken gate. |

## Workspace reporting

After each round, the loop appends a compact status record to `workspace_updates.md`. The record reports candidate count, accepted count, rejected count, failure count, acceptance rate, mean accepted gain, cumulative accepted artifacts, and the remaining stopping conditions. The session also publishes a progress message after each completed round.

## Interpretation

The score improvement is a deterministic artifact-proxy change, not evidence of greater human comprehension, literary merit, factual accuracy, or accessibility. The final convergence analysis must report this limit.
