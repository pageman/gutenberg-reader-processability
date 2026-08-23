---
name: extreme-readability-amalgamation
description: Create an evidence-preserving, extreme-readability master document from one or more source or rewrite versions. Use when a user asks to amalgamate, merge the best parts of, optimize a document for extreme readability, create a best-of-all-versions rewrite, apply a no-regression readability pass, compare rewrite versions with a reader-processability rubric, or design layered reading paths for novices and specialists.
---

# Extreme-Readability Amalgamation

Create a document that reduces unnecessary reader effort **without deleting needed evidence, mechanisms, limits, or action guidance**. Treat readability as **reader processability**: the expected efficiency, accuracy, and comfort with which a named reader can decode, navigate, integrate, evaluate, remember, and use a document for a named task.

## Set the reader and task first

Define reader population, reading environment, prior knowledge, accessibility needs, and intended task before scoring or rewriting. Do not call a version “most readable” without this scope. Use layered reading paths when readers need different depths.

## Inputs and outputs

Inputs are one or more source documents, a source of truth for facts and citations, a reader/task definition, and visual assets that must be preserved. If versions conflict, create a claim ledger and retain ambiguity until the user chooses a source of truth.

| Deliverable | Requirement |
|---|---|
| Amalgamation design | Complete `templates/amalgamation_design.md` before drafting. |
| Optimized master | Preserve source claims, citations, figures, and limitations; add layered entry points. |
| Score matrix | Score every version, including the original, with `templates/score_matrix.csv`. |
| Comparison report | Report individual, category, and aggregate scores; state the reader scope and limitations. |
| Scenario note | Give conditional generalizability judgments, not empirical probabilities, unless reader-study data exists. |
| Validation record | Confirm file integrity, visual readability, claim preservation, and score-matrix uniqueness. |

## Workflow

1. **Inventory and classify sources.** Read every candidate version. Label each claim as source fact, supported interpretation, design choice, hypothesis, or unsupported. Register citations, figures, terminology, tables, and non-negotiable limitations.
2. **Define the reader/processability contract.** State: “For [reader] performing [task] in [environment], processability means [outcomes].” Identify where novice and specialist needs differ.
3. **Score before rewriting.** Read `references/reader_processability_rubric.md`. Complete the matrix. Use `scripts/aggregate_scores.py` only after all rows are scored.
4. **Map the strongest function, not the prettiest prose.** Identify the version that best supports each rubric family. Typical roles are source document for drills and provenance; AI-style version for direct agency and evidence labels; plain-English version for orientation and transitions; controlled-language version for procedures, warnings, and short action sentences.
5. **Write the no-regression contract.** Preserve material claims, evidence boundaries, technical names, citations, figures, and usable practice artifacts. Do not raise a surface-readability score by deleting uncertainty, conditions, counterexamples, or research limits.
6. **Design layered reading paths.** Default to three layers: **Scan** for a one-minute model and success test; **Use** for a field guide, practice sequence, or procedure; **Verify** for evidence, limitations, and governance. Let readers stop at a layer without being misled.
7. **Draft with stable information units.** Use **claim → mechanism → test → next action → limit**. Prefer one idea per paragraph. Use short active sentences for tasks, score anchors, and warnings. Keep technical names when needed; define them at first use and avoid synonym drift.
8. **Preserve evidence discipline.** Separate capability, visible diagnostic, intermediate outcome, and final outcome. Do not equate attention, ratings, views, voice, gaze, confidence, or applause with comprehension, decision quality, or transfer.
9. **Score the completed master.** Add the amalgamated version to the same matrix. Check whether it improves processability without a material score loss in conceptual modeling, evidential processability, task support, or reader autonomy.
10. **Run a sensitivity check.** Compare equal-weight results with at least two task-oriented views: access-heavy and depth-heavy. If the winner changes, report the conditional result.
11. **Validate and publish.** Verify figures, tables, links, references, DOCX/PDF if requested, and matrix integrity. Explain that analyst scores and verbalized generalizability probabilities are not empirical reader-study results.

## Scoring rules

Use 0–4 anchors: **0** absent or harmful; **1** weak, inconsistent, or repair-heavy; **2** usable with significant friction; **3** reliable for the stated reader/task; **4** strong, adaptive, and supports independent use. Score the document, not the author. Preserve a short evidence note for every score.

Use the 100 dimensions as a controlled assessment vocabulary. Do not duplicate one defect across several dimensions. For example, a long sentence affects sentence processing; it should not automatically lower evidence, task support, and inclusion scores unless it causes independent defects in those families.

## Quality gates

| Failure | Required repair |
|---|---|
| Reader scope is missing. | Define reader, task, environment, and access needs. |
| “Readability” is only word or sentence length. | Score all 10 rubric families. |
| Evidence, caveats, or counterexamples disappear. | Restore them in the Verify layer or a compact evidence card. |
| A delivery proxy is presented as the final outcome. | Separate diagnostics from comprehension, decision, and transfer outcomes. |
| The amalgam merely averages styles. | Reassign each version’s strongest function to a specific document layer. |
| The score claims empirical validity. | Label it analyst judgment unless data from readers supports it. |
| The generalizability probability looks measured. | State the sampled scenarios, subjective basis, and conditional interpretation. |

## Resources

Read `references/reader_processability_rubric.md` before scoring. Start with `templates/amalgamation_design.md` and `templates/score_matrix.csv`. Run `python scripts/aggregate_scores.py <completed-matrix.csv> <output-json>` to validate the matrix and calculate means. Do not use the script to invent scores.
