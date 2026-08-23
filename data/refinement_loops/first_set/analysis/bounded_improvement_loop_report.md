# Bounded Improvement Loop: Convergence Report

## Decision

The current-session loop stopped after **two of four permitted rounds**. It correctly stopped because Round 2 accepted **17 of 1,000 candidates (1.7%)**, below the predeclared 2% acceptance threshold. Continuing would have created more candidate text without enough validated score improvement to justify another corpus-wide pass.

![Convergence chart](bounded_loop_convergence.png)

*Figure 1. Mean deterministic processability proxy across the bounded loop. The line shows the accepted-parent state after each round; bars show accepted new artifacts. The sharp drop from 161 accepted artifacts in Round 1 to 17 in Round 2 triggered the convergence stop rule.*

| Metric | Round 1 | Round 2 | Cumulative / final |
|---|---:|---:|---:|
| Candidate refinements | 1,000 | 1,000 | 2,000 |
| Accepted improvements | 161 | 17 | 178 |
| Rejected candidates | 839 | 983 | 1822 |
| Structural failures | 0 | 0 | 0 |
| Acceptance rate | 16.1% | 1.7% | 8.9% |
| Mean accepted gain | 0.108/4 | 0.080/4 | 0.106/4 |
| Mean current parent proxy | 3.919/4 | 3.936/4 | 3.938/4 |

## What improved

Round 1 added 161 accepted variants. These artifacts improved the declared proxy by adding required term support, explicit boundaries, verification instructions, task-oriented next steps, and source-preserving structure where the parent amalgam lacked one or more of those functions. Round 2 produced only 17 further gains. This decline is expected because accepted Round 1 artifacts already contained the most score-relevant structural elements.

The overall parent-state mean rose by **0.019/4**. This is a bounded artifact-proxy improvement. It does not establish an effect on human comprehension, literary value, historical accuracy, reader enjoyment, or accessibility for a particular population.

## Why the loop stopped

The ceiling was not a convenience threshold; it was a quality safeguard. A further round would have begun from already improved companions while the underlying deterministic scoring features were nearly saturated. The sub-2% acceptance rate indicates that the candidate generator no longer produced enough strict score gains. The loop therefore preserved the current 178 accepted artifacts, retained every rejected candidate in the audit log, and stopped before the unused third and fourth rounds.

## Verification

Independent verification confirmed that both rounds contained 1,000 records, all 178 accepted artifacts were present, every accepted artifact had a strictly positive score delta, all accepted artifacts retained the non-replacement statement, two workspace updates were written, the hard four-round ceiling was respected, and the recorded stop reason matched the predeclared threshold.

## Recommendation

Do not restart the same loop immediately. The right next intervention is a **human-reader validation loop**, not another proxy-optimization loop. It should sample accepted, rejected, and baseline companions; test source comprehension, navigation, confidence calibration, and perceived preservation of voice; and revise the proxy only when reader evidence supports the change.
