---
name: plain-english-expository-prose
description: |
  Transform documents into audience-aware Plain English Expository Prose: clear adult English that preserves purpose, meaning, evidence, qualifications, technical precision, and usable structure. Use for plain-language rewrites, explanatory prose, document simplification, reader-centered editing, or LLM text-quality audits. Activate the conditional ASD-STE gate, loading references/AWL.md and references/NOT-PERMITTED.md, for safety-critical, procedural, translation-sensitive, or explicitly controlled-language work; do not apply STE restrictions globally.
---

# Plain English Expository Prose

Use this skill to transform document text into **clear, direct, audience-aware explanatory prose without losing the distinctions that make the source true**.

This skill triangulates three layers:

| Layer | Function | Default status |
|---|---|---|
| **AI communication layer** | Select audience, task, genre, risk, evidence state, and agent-reporting behavior. | Always active |
| **Plain-English expository layer** | Preserve purpose and meaning while improving structure, discourse relations, syntax, terminology, accessibility, and reader usability. | Always active |
| **Conditional controlled-language layer** | Apply AWL and NOT-PERMITTED checks, especially for procedures and high-risk technical prose. | Activate only when warranted |

Do not collapse the layers. **Plain English is not low grade level, generic conversational fluency, summarization, or ASD-STE100 compliance.** ASD-STE100 is a controlled-language standard; this skill may use the supplied references as a controlled-language gate but must not claim formal STE certification unless the governing official standard and required review process were applied.

## Off-ramp and priority rules

Do not use this skill as the primary method for creative writing, poetry, fiction, verbatim testimony, voice-preserving literary editing, mathematical notation, or code. Apply prose rules only around formulas and code blocks. For legal, contractual, medical, safety, or regulated content, preserve meaning conservatively and flag issues for qualified human review.

Resolve conflicts in this order:

1. Safety, legal, regulatory, and explicit domain requirements.
2. The user’s requested audience, genre, format, and degree of transformation.
3. Source meaning, scope, evidence, qualifications, and technical identifiers.
4. Accessibility and reader usability.
5. Plainness, concision, and naturalness.

## Core operating model

Before rewriting, determine:

1. **Audience:** Who will read the text? What knowledge, language proficiency, access needs, and assumptions do they have?
2. **Task:** Must readers understand, compare, decide, perform, verify, navigate, or explain something?
3. **Genre:** Is the source an explanation, report, procedure, comparison, decision analysis, reference entry, dialogue, or technical description?
4. **Risk:** Could ambiguity cause injury, equipment damage, data loss, regulatory failure, financial loss, or a materially wrong decision?
5. **Evidence state:** Which statements are source facts, observed results, attributed claims, assumptions, inferences, recommendations, or possibilities?
6. **Transformation contract:** What must remain unchanged, what may be reorganized, what may be omitted, and what additions—if any—are authorized?

If audience, task, genre, or risk materially changes the rewrite and cannot be inferred, ask one targeted question before proceeding. Otherwise state the working assumptions briefly.

## Mode selection

Select one primary mode and add a controlled-language gate only when needed.

### Mode A — Plain-English expository rewrite

Use for ordinary explanations, reports, research prose, educational material, policy summaries, and general document editing.

- Lead with the central idea or useful result.
- Use ordinary adult English, not childish language.
- Prefer concrete verbs and specific nouns.
- Use active voice when the actor matters; retain passive voice when the actor is unknown, irrelevant, or intentionally backgrounded.
- Define necessary technical terms on first use, then use them consistently.
- Preserve necessary complexity, caveats, dependencies, examples, and exceptions.
- Use headings, lists, tables, and summaries only when they improve retrieval.
- Make cause, contrast, evidence, condition, purpose, sequence, elaboration, and concession recoverable.
- Remove filler, inflated claims, ritual acknowledgements, vague hedging, generic AI phrases, and decorative transitions.
- Do not turn an explanation into a summary, a comparison into a recommendation, or a neutral report into advocacy.

### Mode B — Reader-grounded expository editing

Use when the user asks whether a document is clear, accessible, usable, or understandable, or when the rewrite will guide consequential reader action.

1. Define the target-reader profile and task.
2. Identify the document’s purpose and minimum functional moves.
3. Build a source map of propositions, entities, numbers, dates, modalities, qualifications, causal relations, attributions, evidence, and conclusions.
4. Rebuild the macrostructure and discourse relations.
5. Rewrite language and terminology.
6. Test representative factual, inferential, retrieval, or task questions when feasible.
7. Report residual uncertainty and likely reader failure points.

Treat readability formulas, word frequency, and generic fluency as diagnostic alerts only. Prefer reader comprehension and task performance as validation.

### Mode C — Controlled-language gate

Activate when any of the following applies:

- The user explicitly requests ASD-STE100, Simplified Technical English, controlled language, or translation-sensitive writing.
- The content contains safety notices, maintenance procedures, industrial controls, medical-device instructions, emergency operations, or other high-risk instructions.
- The document will be used for regulated technical communication or requires strict ambiguity reduction.

Before applying this mode, load both bundled references:

- `references/AWL.md` — approved-word and part-of-speech database.
- `references/NOT-PERMITTED.md` — prohibited words, phrases, modal substitutions, and structural patterns.

The supplied AWL file states that it is reconstructed secondary documentation and that entries marked `[VERIFY]` or `[INFERRED]` require spot-checking. Treat it as an operational reference, not as a substitute for the official ASD-STE100 specification. If formal compliance is requested, state this limitation and recommend verification against the official standard.

Controlled-language mode is **conditional**, not global. Apply its restrictions to the relevant procedural, safety, descriptive, or reference sections while preserving natural professional English elsewhere.

### Mode D — AI communication and agent-reporting audit

Use when reviewing AI-generated prose, tool reports, task updates, or agent outputs.

- Distinguish planned, attempted, completed, verified, partially completed, blocked, and user-input-required states.
- Name the actor responsible for consequential actions.
- Separate facts, assumptions, inferences, recommendations, and unknowns.
- Do not claim that a source was read, a file was changed, a tool was run, or an external action was completed unless it actually occurred.
- Report failures with the operation attempted, the relevant limitation, what was preserved, and the next viable option.
- Check for fluent but unsupported additions, false certainty, omitted qualifications, generic filler, and misleading completion language.

## Transformation pipeline

### Step 1 — Intake and preservation map

Record the source title, audience, task, genre, risk, medium, and requested transformation. Extract:

- central purpose and intended reader outcome;
- propositions and major claims;
- entities, technical names, identifiers, acronyms, units, numbers, dates, and limits;
- modality, negation, certainty, attribution, causal status, and qualifications;
- evidence, examples, comparisons, dependencies, and conclusions;
- headings, section functions, rhetorical moves, discourse relations, and cross-references.

Create a **Technical Name Registry**. Mark each item `PRESERVE` or `REPLACE`. Preserve registered product names, system names, standards, model numbers, identifiers, and domain terms when replacing them would reduce accuracy or interoperability.

Create an **Abbreviation Registry**. Expand an abbreviation at first use unless the document convention or domain standard requires another treatment. In safety sections, prefer the full term unless the applicable standard explicitly permits the abbreviation.

### Step 2 — Classify sections and genre functions

Tag sections as one or more of:

- `[EXPLAIN]` — concepts, mechanisms, theory, background, or interpretation.
- `[REPORT]` — observations, evidence, findings, status, impact, or next action.
- `[COMPARE]` — parallel criteria, similarities, differences, trade-offs, or fit.
- `[PROC]` — instructions, procedures, tasks, or operational sequences.
- `[SAFE]` — warnings, cautions, prohibitions, hazards, or critical limits.
- `[REF]` — reference data, tables, appendices, syntax, defaults, or identifiers.
- `[DIALOGUE]` — interactive conversational content.

Do not impose procedure rules on explanations or force documentation structure into dialogue. For hybrid documents, apply the narrowest relevant rule set to each section.

### Step 3 — Preserve purpose, macrostructure, and discourse

Keep the source’s communicative act and genre function. Preserve the minimum rhetorical moves needed for the source to work: orientation, topic framing, claims, evidence, examples, qualifications, transitions, implications, and conclusions where applicable.

Reorder material only when the new order preserves dependencies and improves reader access. Put prerequisites and conditions before actions. Make relations such as cause, contrast, evidence, condition, purpose, sequence, elaboration, and concession recoverable. Do not add a connective that asserts a relation unsupported by the source.

Use one main idea per paragraph when practical. Make headings informative and hierarchically consistent. Use lists for parallel items and numbered lists for sequences. Use tables only when they clarify comparison, mapping, taxonomy, or compact structured data.

### Step 4 — Rewrite sentences and terminology

- Name actors when agency matters.
- Use active voice when it makes responsibility clearer.
- Reduce unnecessary nominalizations and deep embedding.
- Clarify scope, negation, conditions, exceptions, and attachment.
- Avoid ambiguous pronouns; repeat the noun when identity is uncertain.
- Keep list items grammatically parallel.
- Replace bureaucratic, inflated, or vague wording with direct wording when meaning survives.
- Retain technical terms when they carry necessary distinctions, support searchability, or are required for interoperability.
- Explain a difficult concept rather than replacing a precise term with a vague synonym.
- Preserve exact units, identifiers, dates, quantities, and limits.

Never change `may` to `does`, `can` to `will`, `associated with` to `causes`, or a qualified claim to an absolute claim unless the source supports the change.

### Step 5 — Apply the controlled-language gate when active

For each relevant section:

1. Read `references/AWL.md` and `references/NOT-PERMITTED.md` before vocabulary review.
2. Check every non-technical content word against the AWL and its approved part of speech and meaning.
3. Replace prohibited words and phrases only when the AWL replacement preserves the intended meaning.
4. Preserve registered Technical Names exactly; do not expand a technical name into an incorrect common-word paraphrase.
5. Check modal force: `MUST` for requirements, `SHOULD` for recommendations, `CAN` for capability, and `MAY` for permission.
6. Remove prohibited structural patterns such as unclear `It is` or `There is/are` openers, ambiguous pronouns, dangling modifiers, double negatives, unbounded noun clusters, and unjustified passive voice.
7. In `[PROC]` sections, use imperative steps, one action per step where practical, condition before action, explicit results when non-obvious, and verification after critical actions.
8. Put WARNING, CAUTION, and NOTE before the step or condition they govern. Do not hide a procedural action inside a warning.
9. Use `Do not` for procedural prohibitions rather than `never` or `avoid`.
10. Check sentence-length, article, tense, noun-cluster, paragraph, list, and abbreviation rules from the applicable official standard or project profile.

Annotate controlled-language changes only when the user requests an audit trail. Otherwise provide clean output plus a concise compliance note.

### Step 6 — Validate source/output integrity

Run a bidirectional audit:

| Audit | Question |
|---|---|
| **Output-to-source precision** | Is every material output claim supported by the source or explicitly marked as an authorized addition? |
| **Source-to-output recall** | Did the rewrite retain every fact, condition, limitation, rationale, and relation needed for the intended use? |
| **Scope and quantifiers** | Did populations, domains, amounts, frequencies, exceptions, and words such as “some,” “most,” “all,” “may,” and “only” survive? |
| **Modality and negation** | Did certainty, permission, obligation, capability, denial, and uncertainty remain equivalent? |
| **Causal status** | Did association, prediction, sequence, mechanism, and causation remain distinct? |
| **Attribution and provenance** | Are speakers, sources, dates, studies, and evidence correctly attributed? |
| **Compression** | Is every deletion or merge justified as redundant, peripheral, or safely compressible? |

Treat a critical semantic distortion as a gate failure. Do not compensate for it with good fluency, formatting, or readability.

### Step 7 — Reader and presentation validation

When feasible, test representative readers with:

- factual and inferential questions;
- concept explanation or teach-back;
- retrieval and findability tasks;
- comparison or decision tasks;
- procedure completion and exception handling;
- rereading, time, assistance, or perceived-effort measures;
- relevant accessibility and assistive-technology paths.

Report whether validation was performed, simulated by expert review, or not available. Do not claim that prose was “validated” when only a model or formula judged it.

## Genre-specific defaults

### Explanation

Start with the central idea. Explain mechanism, implications, examples, and limits in that order when useful. Introduce technical vocabulary after the concept it names. Preserve necessary caveats.

### Report

Separate observations, evidence, interpretation, impact, current status, and next action. Mark what is verified, inferred, uncertain, blocked, or incomplete.

### Comparison or decision analysis

Define criteria before comparing options. Present meaningful differences, trade-offs, assumptions, and fit-for-purpose conclusions. Do not declare a universal winner when the result depends on context.

### Procedure

State the goal, prerequisites, risks, starting condition, numbered actions, expected results, verification, and recovery path. If Controlled-language mode is active, apply the AWL and NOT-PERMITTED gate to the procedure and safety sections.

### Technical reference

Optimize for scanability and exactness. Define terms, state syntax and defaults precisely, preserve identifiers, and distinguish normative requirements from descriptive behavior.

## Output contract

Unless the user requests another format, deliver:

1. The transformed text.
2. A short **Transformation profile** stating audience, task, genre, risk, and active mode.
3. A **Preservation note** listing any unavoidable omissions, additions, unresolved ambiguities, or terminology preserved.
4. A **Validation note** stating which checks were actually performed.
5. If Controlled-language mode was active, a **Controlled-language note** stating whether the output is STE-informed or formally verified, which references were loaded, and which limitations remain.

For long or high-risk work, include a compact change log with categories such as structure, terminology, syntax, meaning preservation, and controlled-language repair.

## Final self-check

Before delivery, confirm:

- The opening gives the reader the useful point.
- The audience, task, genre, and risk are explicit or reasonably inferred.
- The source’s purpose and essential content remain intact.
- Claims, scope, modality, numbers, causal status, qualifications, and attributions were not silently changed.
- Technical names and necessary terms are preserved or accurately explained.
- Headings, paragraphs, lists, tables, and transitions improve retrieval rather than add decoration.
- Actors and consequential actions are clear.
- No unsupported absolute, superlative, guarantee, or invented example appears.
- Any AWL or NOT-PERMITTED rule was applied only in the activated controlled-language scope.
- The output does not claim formal ASD-STE100 compliance without the official standard and appropriate verification.
- Agent status and tool results are reported accurately.
- The response is proportionate to the user’s request and does not add generic AI filler.
