---
name: reader-processability-measurement
description: Measure and compare document readability end to end as reader processability. Use when a user asks to assess easy-to-read quality, readability, reading accessibility, plain-language effectiveness, reader friction, text clarity, compare document versions, build a readability rubric, score a report or paper, or estimate how broadly a readability ranking generalizes.
---

# Reader-Processability Measurement

Measure readability as **reader processability**: the expected efficiency, accuracy, and comfort with which a specified reader can decode, navigate, integrate, evaluate, remember, and use a document for a specified task. Do not reduce this assessment to grade level, word length, or sentence length.

## Define the assessment contract first

Start with `templates/assessment_brief.md`. Name the readers, primary task, environment, prior knowledge, accessibility needs, source formats, and what success means. State whether the work is a structured analyst assessment or a reader study. Do not call a result generalizable to a population if it comes only from document analysis.

Use the following boundary:

| Evidence type | Valid statement |
|---|---|
| Text feature | “The document uses shorter sentences or defined terms.” |
| Analyst rubric score | “Under this reader/task contract, the analyst scored the document X/4 on this dimension.” |
| Reader outcome | “In this reader study, participants completed a task with [outcome].” |
| Population claim | Make only when the study design supports it. |

## End-to-end workflow

1. **Set scope.** Complete the assessment brief. Include the original document and every candidate rewrite. Do not compare documents written for different readers or different tasks without labeling the mismatch.
2. **Inventory documents.** Record title, version, format, word count, visible tables and figures, citation system, accessibility features, and target use. Extract content from PDF, DOCX, HTML, Markdown, or plain text without discarding headings, captions, tables, or links.
3. **Read the rubric.** Load `references/reader_processability_rubric.md`. It contains 100 distinct dimensions in ten families. Use all families unless a documented scope exclusion makes a family inapplicable.
4. **Score independently.** Complete `templates/score_matrix.csv`. Use 0–4: **0** absent or harmful; **1** weak, inconsistent, or repair-heavy; **2** usable with substantial friction; **3** reliable for the stated reader/task; **4** strong, adaptive, and supports independent use. Preserve an evidence note for each score.
5. **Protect distinctness.** Do not penalize the same defect across multiple dimensions unless it creates separate reader costs. For example, a long sentence lowers sentence processing; lower evidential processability only if the same sentence also obscures the support for a claim.
6. **Calculate scores.** Run `python scripts/aggregate_scores.py <matrix.csv> <summary.json>`. The helper confirms 100 unique dimensions in ten categories and calculates individual, category, and aggregate results. It does not create scores.
7. **Read trade-offs.** Identify which version leads in access-oriented families, depth-oriented families, task support, and inclusion. Never hide a category loss inside an overall average.
8. **Run sensitivity analysis.** Complete `templates/scenario_weights.csv` with 6–12 plausible reader-task scenarios. Run `python scripts/compute_sensitivity.py <scenario_scores.csv> <summary.json>`. Compare the baseline with at least an access-heavy and a depth-heavy scenario set.
9. **Estimate conditional generalizability.** Read `references/scenario_sampling_protocol.md`. State any probability as a verbalized, conditional analyst judgment—not as a measured population probability, confidence interval, or survey result.
10. **Validate the report.** Use `templates/report_outline.md`. Check row uniqueness, score bounds, score evidence, references, visual and table legibility, cross-format consistency, and all stated limitations.

## The ten rubric families

| Family | Reader question |
|---|---|
| Lexical access | Can I understand the words and necessary terms? |
| Sentence processing | Can I parse the sentences without excess working-memory cost? |
| Local cohesion | Can I see how adjacent statements connect? |
| Global discourse | Can I locate the purpose, structure, and argument path? |
| Conceptual modeling | Can I form an accurate, bounded model of the subject? |
| Evidential processability | Can I identify support, uncertainty, limits, and outcome types? |
| Visual and navigational processability | Can I find, scan, and interpret tables, figures, and actions? |
| Task and transfer processability | Can I use the document without author dependence? |
| Rhetorical and motivational support | Can I see why the task matters without manipulation or inflation? |
| Inclusion and format resilience | Can diverse readers use the document across formats and access conditions? |

## Generalizability rules

When readers have not been studied, report a **generalizability probability as verbalized scenario sampling**. Define plausible scenarios, their weights, and the reason for each weight. Then state the judgment conditionally: “Given these readers, tasks, and weights, I judge an X% chance that the ranking remains directionally useful in a similar case.”

Do not report a probability when the reader/task contract is missing, version differences are too small to matter, scores depend on unknown formats, or the scenarios are implausible. Report “indeterminate” and explain why.

## Quality gates

| Failure | Required repair |
|---|---|
| Scope lacks a reader or task. | Complete the assessment brief before scoring. |
| Assessment uses only formula readability. | Score all ten families. |
| Scores have no evidence notes. | Add document-local evidence or lower confidence. |
| Documents have different purposes. | Separate the comparison or explicitly model the purpose difference. |
| One score is treated as the whole result. | Report category scores and important trade-offs. |
| Analyst scores are described as reader data. | Correct the evidence label. |
| Generalizability is presented as statistical. | Restate it as conditional scenario sampling. |
| Charts or tables cannot be read in delivery format. | Revise and visually verify. |

## Outputs

Deliver an assessment brief, the raw 100-row score matrix, a machine-readable score summary, a category profile chart when useful, a comparative report, a scenario-sampling note, and a concise limitation statement. For multi-format documents, attach the raw matrix as supporting data and present primary findings in a readable table or report.

## Resources

Read `references/reader_processability_rubric.md` for dimension details and `references/scenario_sampling_protocol.md` before probability language. Start with `templates/assessment_brief.md`, `templates/score_matrix.csv`, `templates/scenario_weights.csv`, and `templates/report_outline.md`. Run only the bundled standard-library scripts after scores are complete. Do not use scripts to invent judgment data.

