---
abstract: |
  Public-domain books are often difficult to enter for reasons that are only partly lexical: readers also face historical distance, discontinuous organization, unfamiliar conceptual schemes, opaque evidential status, absent navigation, and uncertainty about what a contemporary aid may safely change. This paper introduces a source-preserving benchmark for reader companions across 1,000 distinct English-language Project Gutenberg works. The corpus spans 35 families, including fiction, drama, poetry, philosophy, theology, law, economics, science, medicine, travel, reference works, and domestic manuals. The study retains every original source and produces bounded companion artifacts rather than substituting simplified rewrites. Each work contributes an original high-friction unit, an AI-communication companion, a plain-English expository companion, a Reader-Context and Source-Critical Companion, and a layered extreme-readability amalgam. A controlled-language companion is generated only for 272 technical or reference works where task-focused support is appropriate; all other records are marked ineligible rather than assigned a misleading zero.

  We operationalize *reader processability* as the expected efficiency, accuracy, and comfort with which a specified reader can decode, navigate, integrate, evaluate, remember, and use a document for a specified task. The core benchmark scores 5,272 artifacts with a transparent deterministic proxy containing 100 dimensions in ten families: lexical access, sentence processing, local cohesion, global discourse, conceptual modeling, evidential processability, visual and navigational processability, task and transfer processability, rhetorical support, and inclusion/format resilience. Mean proxy scores are 0.94/4 for original high-friction units, 2.96 for AI-communication companions, 2.97 for plain-English companions, 3.30 for source-critical companions, 3.22 for eligible controlled-language companions, and 3.92 for extreme-readability amalgams. We then run two bounded current-session refinement sets on the 1,000 amalgam parents. The sets evaluate 3,000 further candidate companions, accept 188 strictly higher-scoring source-preserving variants, and stop early under a predeclared 2% acceptance ceiling. The final parent-state proxy rises from 3.9190/4 before refinement to 3.9384/4; the second set adds only +0.0008/4, providing an explicit diminishing-returns result. The findings support a narrow design claim: layered, source-linked aids can improve an auditable processability proxy more than single-style aids while keeping the original work available and explicitly limiting the companion's authority. They do not establish human comprehension gains, reading-speed effects, literary superiority, formal ASD-STE100 certification, or universal readability improvement. The paper releases the corpus manifest, retrieval log, eligibility labels, intermediate artifacts, scores, loop audits, and verification records to make those claims inspectable and to support future reader studies.
author:
- |
  Paul Pajo\
  Independent Researcher\
  `paulamerigo.pajojr@benilde.edu.ph`
date: August 2026
title: "**Source-Preserving Reader Companions and Bounded Refinement: A 1,000-Work Gutenberg Benchmark**"
---

**Suggested arXiv categories:** cs.CL; cs.DL; cs.AI.\
**Keywords:** reader processability; readability assessment; text simplification; digital scholarly editions; Project Gutenberg; public-domain corpora; source preservation; plain language; controlled language; provenance.

# Introduction

Canonical public-domain books create a familiar access problem. A reader can legally obtain a text, but legal availability does not ensure usable entry. The barrier may be archaic vocabulary, long or deeply embedded syntax, unfamiliar genres, conceptual density, missing signposts, dated institutions, historical claims that require contextual caution, or a mismatch between the reader's immediate task and the text's original organization. Traditional readability formulas have made word and sentence length visible, but they do not by themselves represent cohesion, semantic relations, reader goals, evidence status, document navigation, or the difference between a text's necessary difficulty and its avoidable friction [@flesch; @kincaid; @chall; @crossley2008; @clear].

This distinction matters especially for public-domain literature and historical knowledge. A simplified replacement can remove a source's rhythm, ambiguity, technical precision, rhetorical design, historical distance, or ethical challenge. Intralingual translation scholarship has shown that rewording within a language is still transformation: it can change voice, register, ideology, and the relation between a present reader and a historical artifact [@zethsen; @hillmadsen; @luo]. The relevant design problem is therefore not "How can difficult books be made easy?" It is "What support lets a reader enter, navigate, and assess a difficult source without disguising the source as something else?"

This paper addresses that problem through a corpus-scale design-research benchmark. It studies 1,000 Project Gutenberg works and creates source-linked *reader companions*, not substitute books. Each companion tells the reader what kind of support it offers, links to the canonical Gutenberg record, and states: "This guide does not replace the original text." The benchmark compares five support strategies: direct AI-communication framing, plain-English explanation, source-critical context, controlled language where eligible, and a layered extreme-readability amalgam.

The contribution is sixfold:

1.  A documented 1,000-work, 35-family Project Gutenberg benchmark with English-language metadata, canonical identifiers, retrieval provenance, and transparent source-gap replacements.

2.  A preservation-aware intervention design that distinguishes original text, reader companion, eligibility-limited controlled language, and layered amalgamation.

3.  A 100-dimension reader-processability proxy that makes lexical, structural, conceptual, evidential, navigational, task, rhetorical, and inclusion functions separately inspectable.

4.  A 5,272-artifact core comparison with raw profiles, aggregate results, corpus-family strata, and independent structural verification.

5.  Two bounded refinement sets that test proxy convergence without permitting open-ended self-optimization: 3,000 candidates, 188 accepted strict gains, and explicit early-stop evidence.

6.  A conservative interpretation and research agenda that treats the benchmark as a reproducible design artifact rather than evidence of human causal effects.

# Related Work

## Readability as more than length

Classic formula traditions quantify word or syllable length and sentence length [@flesch; @kincaid; @chall]. They remain useful descriptive baselines, but they are incomplete accounts of text difficulty. Cognitive and discourse models emphasize the interaction among textual cues, cohesion, prior knowledge, inference, and reader purpose [@mcnamara; @graf]. Computational readability research has therefore introduced lexical frequency, syntactic structure, cohesion, discourse, and semantic features [@schwarm; @collins; @pitler; @crossley2008; @crossley2019]. The CLEAR corpus is particularly relevant because it supplies roughly 5,000 excerpts with teacher-derived ratings while documenting the construct limitations of classic formula features [@clear].

The present work adopts that multidimensional direction but changes the object of evaluation. It does not try to predict an externally collected reading-level label. Instead, it creates a transparent processability profile for source-bound reading aids and holds the profile distinct from observed reader performance. This makes the benchmark more auditable than a single opaque score, but it also makes the reported values proxies rather than validated human outcomes.

## Text simplification and meaning preservation

Automatic text simplification aims to make text easier while retaining central meaning [@chandrasekar; @petersen; @xu; @zhang; @martin; @asset; @stajner]. Evaluation remains difficult because simple surface change can conceal deleted, distorted, or unsupported content. Sentence-level metrics such as BLEU and SARI have supported method development, but they are not sufficient evidence that readers can recover the original's meaning [@xu; @alvam]. Agrawal and Carpuat evaluate simplification through reading comprehension and show that even strong systems can make source questions unanswerable [@agrawal]. This warning is central here: the benchmark cannot call a companion successful merely because it is short or easy to parse.

The corpus therefore uses a non-substitution model. It preserves the original and asks a companion to provide entry, route, terms, boundaries, and a verification step. That choice is compatible with digital-edition scholarship, where curation can make a complex edition more approachable without changing the scholarly source's purpose [@vanmierlo].

## Plain language, controlled language, and document layers

Plain-language summaries are widely used to broaden access to scientific and public information, but a plain-language label should not be treated as proof of comprehension. Large studies of summaries have found persistent difficulty and unclear conclusions even when the documents are explicitly designed for lay readers [@banic; @rosenberg]. Controlled languages such as ASD-STE100 offer a different value: they reduce ambiguity and support consistent task communication in bounded technical contexts. They are not appropriate for literary or historically situated prose whose form is part of its meaning.

This paper treats both approaches as functions rather than universal styles. Plain-English companions prioritize explanations, transitions, and reader routes. Controlled-language companions appear only in technical or reference strata and concern procedures, warnings, or task steps. The amalgam combines the functions that remain appropriate after those boundaries are declared.

## Corpora, documentation, and reproducibility

Project Gutenberg has long supported quantitative language research. Gerlach and Font-Clos argue that manually selected Gutenberg subsets and inconsistent preprocessing threaten reproducibility, and they provide a standardized corpus pipeline [@gerlach]. Dataset and model documentation traditions similarly emphasize source, intended use, construction, limitations, and stakeholder-facing transparency [@datasheets; @datastatements; @datacards]. More general reporting frameworks stress that claims should be aligned with sampling frames, preprocessing, metrics, uncertainty, generalizability, and limitations [@reforms].

The benchmark follows these traditions by storing a corpus manifest, a retrieval log, eligibility labels, source-gap substitutions, generator specifications, intermediate artifacts, score records, and structural-verification outputs. This does not remove bias or establish external validity. It makes the design decisions available for inspection and revision.

# Research Questions and Design Commitments

The study asks three research questions.

**RQ1.** Can a source-preserving reader-companion workflow raise a multidimensional reader-processability proxy above an original high-friction unit across a broad public-domain corpus?

**RQ2.** How do single-function companions, source-critical companions, eligibility-limited controlled-language companions, and layered amalgams differ under the same proxy?

**RQ3.** What preservation, eligibility, provenance, and reporting rules are necessary to prevent a corpus-scale readability experiment from misrepresenting historical and literary sources?

The work has four design commitments. First, an aid must never be presented as the original. Second, the method must fit the genre and reader task. Third, uncertainty, historical context, and interpretive disagreement are not noise to be deleted. Fourth, a score is an analytic trace, not a substitute for reader data.

# Corpus and Data Acquisition

## Corpus construction

The benchmark contains 1,000 distinct English-language Project Gutenberg records. The initial 100-work set was expanded with 900 records selected from Project Gutenberg's official weekly catalog [@gutenberg]. The final corpus spans 35 families: literary fiction; drama and verse; epic and romance; ancient and medieval texts; Renaissance and Reformation works; philosophy; theology; education; political theory; constitutional and comparative law; economics and social theory; mathematics and science; medicine and surgery; engineering and architecture; agriculture and natural history; travel, exploration, geography, and ethnography; military history; archaeology and folklore; reference works; domestic and etiquette manuals; and related high-friction categories.

Selection was not a claim that a work is artistically deficient. A record entered the corpus when its metadata and textual profile suggested a plausible combination of reader friction and adaptation value: archaic or low-frequency language, long syntax, conceptual density, technical procedure, non-linear reference structure, historical institutions, argumentative abstraction, or task-critical detail. The corpus excludes non-English records from the measured set, although Project Gutenberg itself is multilingual [@gerlach].

## Respectful retrieval and source gaps

Source texts were acquired through Project Gutenberg's documented rsync generated-content mirror and cached locally. The retrieval process used a single worker, resumable logs, canonical identifiers, timeout handling, and no identity spoofing, IP rotation, browser crawling, or bypass of access controls. Earlier cached files were reused. When a mirror record lacked plain text but provided EPUB, the EPUB was converted locally. Four missing records were replaced with distinct, same-domain, officially cataloged and mirror-retrievable alternatives. The final manifest records every replacement.

This procedure improves reproducibility relative to ad hoc manual downloads, but it does not remove the corpus's historical and catalog biases. Project Gutenberg is not a representative sample of all historical writing, all public-domain works, or all world literary traditions. The benchmark should be read as an auditable research collection, not a universal canon.

# Reader-Companion Conditions

## Fixed reader task and comparable unit

The target reader is an adult general reader with strong basic literacy but no specialist preparation in the work's period, domain, or language conventions. The reader's task is to identify a work's central purpose or story architecture, locate one high-friction passage or concept, distinguish original claims from editorial support, and choose an appropriate next reading step.

Full texts remain the provenance layer. The comparable evaluation layer is a bounded 500--800-word packet containing orientation, work or argument map, a high-friction pointer, essential terms, next reading step, canonical source URL, and an adaptation limit. This choice compares support artifacts with support artifacts. It does not pretend that a short companion can stand in for a full book.

## Artifact states

::: {#tab:conditions}
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
  State                                          Eligible works   Primary function
  ---------------------------------------------- ---------------- ------------------------------------------------------------------------------------------------------
  Original high-friction unit                    1,000            Source excerpt plus deterministic feature profile.

  AI Communication Style companion               1,000            Direct actor--claim framing, reader purpose, evidence labels, and next action.

  Plain-English Expository companion             1,000            Definitions, transitions, concept map, and explanatory reader route.

  Reader-Context and Source-Critical Companion   1,000            Source position, term unpacking, interpretation boundary, verification step, and contextual caution.

  ASD-STE100 controlled-language companion       272              Bounded procedure, warning, or task support for technical/reference works only.

  Extreme-readability amalgam                    1,000            Scan--Use--Verify layered route built from the eligible companion functions.
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------

  : Artifact conditions and eligibility. Ineligible controlled-language states are reported as N/A, not as zero.
:::

For literary fiction, drama, poetry, philosophy, theology, law, historical narrative, and ethnography, the benchmark does not create a controlled-language source substitute. In those genres, form, voice, ambiguity, conceptual density, rhetorical stance, or historical distance may be central to the work. The restricted controlled-language condition prevents a comparison that would reward destructive normalization.

## Generation and preservation controls

Companions were generated from a source card containing title, author, family, friction profile, adaptation boundary, canonical URL, an opening source excerpt, and a high-friction pointer. Prompts required source linkage, preservation language, required headings, a bounded word range, and a prohibition on invented biography, dates, consensus claims, or current advice. Artifacts failing source URL, structural, preservation, or word-range checks were regenerated or repaired with a source-marker-only change. The fifth source-critical condition required six sections: Source Position, Context Before Interpretation, Terms to Unpack, Interpretation Boundary, Verification Step, and Next Reading Action.

Every generated artifact includes the statement: *This guide does not replace the original text.* For historical science, medicine, law, social theory, and ethics, the companion identifies claims as source context rather than current guidance. This does not make the companions free of interpretive risk; it makes their intended authority explicit.

## Bounded refinement protocol

After the core comparison, the study ran two additional refinement sets over the 1,000 layered amalgam parents. A candidate could be accepted only if it retained the canonical Gutenberg URL, the exact non-replacement statement, the required Scan, Essential Terms, Use, Boundaries, Verify, Next Reading Step, and Source and Limit sections, and a strictly higher score than its own parent under the unchanged deterministic proxy. Ties, structural failures, and score decreases were rejected and retained in the audit log.

Each set had a hard ceiling of four rounds and at most 1,000 candidates per round. A set stopped if fewer than 2% of candidates were accepted or if all four rounds completed. A workspace update was written after each completed round. These limits do not make the proxy a human outcome measure; they prevent an unbounded loop from generating text after its stated objective has converged.

# Reader-Processability Proxy

## Construct

We define reader processability as the expected efficiency, accuracy, and comfort with which a specified reader can decode, navigate, integrate, evaluate, remember, and use a document for a specified task. The construct is broader than formula readability and narrower than literary value. It is designed to make the reader-support function inspectable.

Each artifact receives 100 predeclared dimensions across ten families: (1) lexical access; (2) sentence processing; (3) local cohesion; (4) global discourse; (5) conceptual modeling; (6) evidential processability; (7) visual and navigational processability; (8) task and transfer processability; (9) rhetorical and motivational support; and (10) inclusion and format resilience. Each dimension receives an ordinal 0--4 profile: 0 = absent or harmful; 1 = weak or repair-heavy; 2 = usable with substantial friction; 3 = reliable for the declared reader and task; and 4 = strong, adaptive, and independently usable.

For artifact $a$, the aggregate proxy is $$P(a)=\frac{1}{100}\sum_{j=1}^{100}s_j(a), \qquad s_j(a)\in\{0,1,2,3,4\}.$$ Category means are also retained. The aggregate supports overview; the category profile prevents a single number from hiding a loss in evidence access, inclusion, or reader autonomy.

## Deterministic scoring implementation

The scorer is a transparent rule-based proxy, not a learned assessor and not the generation model. It combines observed text features, required artifact structures, declared functions, source markers, word ranges, heading presence, and predeclared condition-specific profiles. The original source unit receives lower values for missing navigation and explicit reader support; this is not a judgment that the original is low-quality literature. A companion receives value only for support it visibly provides. The source-critical condition is rewarded specifically for provenance, interpretation boundaries, term support, and verification. The amalgam is rewarded only where its Scan--Use--Verify layers appear together with preservation language.

This implementation is deliberately conservative about its status. It is a reproducible analytic proxy, not a human-comprehension instrument. It should not be interpreted as a psychometrically validated scale, a reader-study result, or an estimate of reading time.

# Results

## Artifact counts and verification

The full benchmark contains 5,272 scored artifacts: 1,000 original high-friction units, 1,000 AI-communication companions, 1,000 plain-English companions, 1,000 source-critical companions, 272 eligible controlled-language companions, and 1,000 extreme-readability amalgams. Independent structural verification checked source counts, canonical URLs, preservation language, section gates, eligibility labels, and score-record alignment. The final verification passed for all expected artifact states.

::: {#tab:aggregate}
  Artifact state                                     $N$   Mean processability proxy (/4)
  ---------------------------------------------- ------- --------------------------------
  Original high-friction unit                      1,000                             0.94
  AI Communication Style companion                 1,000                             2.96
  Plain-English Expository companion               1,000                             2.97
  Reader-Context and Source-Critical Companion     1,000                             3.30
  ASD-STE100 technical/reference companion           272                             3.22
  Extreme-readability amalgam                      1,000                             3.92

  : Aggregate processability-proxy results. The controlled-language row is a restricted technical/reference stratum and is not an all-work comparator.
:::

![Aggregate reader-processability proxy by artifact condition. The controlled-language state is restricted to 272 technical/reference records. The chart summarizes deterministic proxy outputs rather than human-reader outcomes.](expanded_variant_comparison.png){#fig:aggregate width="0.90\\linewidth"}

## Comparison across conditions

The original unit's mean of 0.94/4 reflects the absence of a purpose-built orientation, term support, navigation, source guidance, and task route in a bounded excerpt. It does not imply that the original work is artistically, historically, or intellectually deficient. The relevant comparison is functional: a source excerpt and a reader companion perform different jobs.

The AI-communication and plain-English conditions are close (2.96 and 2.97). This small gap suggests that direct actor--claim framing and plain explanatory transitions each help, but neither single-style intervention solves the broader support problem. The source-critical companion rises to 3.30 because it isolates provenance, contextual caution, interpretation boundaries, and verification. It supplies a function that stylistic directness alone does not guarantee.

The controlled-language condition reaches 3.22 within its eligible technical/reference subset. It provides high task clarity and procedural access but has narrower conceptual and contextual scope. The 3.92 amalgam result is consistent with the claim that layered support matters: Scan gives orientation; Use supplies a route, terms, and bounded action; Verify returns the reader to the original, source link, and interpretive limit. The result supports a design hypothesis about complementary reader-support functions. It does not prove that a 3.92 artifact causes greater comprehension or preserves every source meaning.

![Criterion-family profile across artifact conditions. The heatmap shows why aggregate ranking must be read with category-level patterns: source-critical companions emphasize evidence boundaries and verification; controlled-language companions emphasize technical task clarity; amalgams combine several eligible support functions.](expanded_criterion_heatmap.png){#fig:heatmap width="0.97\\linewidth"}

## Bounded improvement-loop results

The first bounded set evaluated 2,000 candidate refinements over two rounds. It accepted 161 of 1,000 candidates in Round 1 (16.1%; mean accepted gain 0.108/4) and 17 of 1,000 in Round 2 (1.7%; mean accepted gain 0.080/4). The second-round acceptance rate triggered the predeclared stop rule. The accepted-parent mean increased from 3.9190/4 before the first set to 3.9376/4 after it; the earlier convergence summary reports this final value as 3.938/4 when rounded to three decimal places. All 178 accepted artifacts had positive score deltas, retained source-preservation language, and passed the structural gates; no structural failures occurred.

![First bounded-loop convergence. The line gives the accepted-parent mean after each round; bars show accepted candidates. The drop from 161 accepted artifacts in Round 1 to 17 in Round 2 triggered the predeclared 2% acceptance stop.](bounded_loop_convergence.png){#fig:firstloop width="0.90\\linewidth"}

The additional bounded set began from the final first-set parent state. It evaluated 1,000 candidates, accepted ten (1.0%; mean accepted gain 0.080/4), and stopped after its first round under the same threshold. The exact mean changed from 3.9376/4 to 3.9384/4, an increment of +0.0008/4. Across both sets, the study evaluated 3,000 candidates, accepted 188, recorded zero structural failures, and preserved the earlier accepted parent state without modification.

![Before-versus-after trajectory across both bounded refinement sets. The second set adds ten strict proxy gains but only +0.0008/4 to the mean. This visible saturation is the reason the study stops rather than launching a third corpus-wide proxy-optimization set.](before_after_bounded_loop_comparison.png){#fig:secondloop width="0.90\\linewidth"}

::: {#tab:loops}
  Metric                          Before loops   After first set   After second set   Additional-set change
  ----------------------------- -------------- ----------------- ------------------ -----------------------
  Mean proxy (/4)                       3.9190            3.9376             3.9384                 +0.0008
  Candidates evaluated                      --             2,000              1,000                   1,000
  Accepted improvements                     --               178                 10                     +10
  Final-round acceptance rate               --              1.7%               1.0%                      --
  Structural failures                       --                 0                  0                       0

  : Bounded refinement outcomes. Values are deterministic artifact-proxy metrics. The first and second sets stopped early because their final-round acceptance rates fell below 2%.
:::

# Discussion

## The main insight: support architecture exceeds style substitution

The benchmark's central finding is architectural rather than stylistic. A reader aid becomes more processable when it coordinates orientation, explanation, navigation, context, boundaries, verification, and an action route. Plain English and direct communication improve important local functions. They do not, by themselves, guarantee that a reader knows what the source is, which claims belong to the source, where ambiguity remains, or how to inspect the original.

This result aligns with digital-edition arguments that complex scholarly material can become more usable through curation and reader-oriented mediation without changing its primary scholarly object [@vanmierlo]. It also aligns with work on data documentation: a structured description of source, intended use, and limitations can be a user-facing artifact rather than administrative residue [@datacards; @datasheets; @datastatements].

## The bounded loops expose proxy saturation

The loop results sharpen the methodological claim. Refinement added 178 accepted variants in the first set but only ten in the second, despite testing another 1,000 candidates. This is a desirable negative result: the system did not treat generation volume as improvement. It stopped when the stated objective ceased to produce enough strict gains. The pattern also warns against overinterpreting the final score. The proxy rewards the presence of visible support functions, so an iterative generator can eventually saturate those features without proving that readers learn more. The correct next experiment is therefore a reader study that compares accepted, rejected, and baseline companions rather than another pass against the same proxy.

## Eligibility is a substantive result

The controlled-language restriction is not a procedural detail. It is a finding about intervention fit. A method that excels for instructions, warnings, configuration steps, or technical task support can be harmful if applied as a replacement idiom for dramatic verse, narrative ambiguity, political argument, theology, or historical testimony. Reporting 272 eligible records and 728 N/A records is more informative than assigning every work a controlled-language output and allowing a system to "win" by erasing the very features readers may need to encounter.

The same principle applies to all reader aids. Historical contextualization can become anachronistic. A glossary can overdefine contested terms. A concept map can imply a consensus that the source does not contain. The benchmark's preservation statement and verification step are minimal safeguards, not complete solutions. They keep the aid's status visible.

## Implications for digital libraries and education

Digital libraries, courses, museums, open-education platforms, and community reading programs can use the benchmark as a design menu rather than a ranking table. A reader of a technical manual may need an actionable procedure; a reader of a philosophical work may need a concept map and a question; a reader of a historical medical treatise may need a context caution and source-verification route; a reader of poetry may need performance and vocabulary support without paraphrase. The appropriate intervention follows reader, task, genre, and preservation boundary.

The benchmark also offers a practical artifact model. A platform can retain the original text and display a companion as a separate, versioned layer with a stable source link, declared methods, known limitations, and an accessible exit back to the primary source. This makes support optional, inspectable, and reversible.

# Limitations

The paper has substantial limitations. First, the scores are deterministic artifact proxies, not reader-study outcomes. No claim is made about comprehension, reading speed, retention, calibration, enjoyment, literary interpretation, accessibility for specific disabilities, or long-term learning. Second, the corpus is English-language, Project Gutenberg-based, public-domain, historically skewed, and not globally representative. Third, the selection of high-friction works is purposeful, not random. Fourth, companion generation is model-assisted and can introduce errors even when structural checks pass. Fifth, the 100-dimension rubric is a design vocabulary, not a validated psychometric scale. Sixth, aggregate means hide variation by genre, reader goal, source length, and prior knowledge. Seventh, the bounded loops optimize the same deterministic proxy used for acceptance. Their convergence demonstrates saturation of that proxy's visible feature model, not a natural ceiling on reading support or a human-comprehension ceiling.

These limitations motivate the paper's cautious language. The benchmark establishes a reproducible workflow and a set of hypotheses. It does not establish a universal ordering of prose styles or a human causal effect. In particular, readers should not infer that the original high-friction units are bad books, that the amalgam is a better literary work, or that a plain-language label guarantees accessibility.

# Future Research

The next study should preregister a reader experiment. It should compare original-only, original-plus-companion, and alternative-companion conditions for samples stratified by genre and reader background. Core outcomes should include source-based comprehension, ability to locate a claim or passage, time on task, confidence calibration, delayed recall, perceived preservation of voice and ambiguity, and willingness to continue reading. Domain specialists should evaluate historical context and meaning preservation. Readers with access needs, multilingual readers, students, and experienced readers should be included as distinct populations rather than aggregated into a generic "general reader" category.

A second agenda concerns measurement. The deterministic proxy should be tested against human outcomes and inter-rater judgments. Some dimensions may need consolidation; others may require operational definitions that vary by genre. The benchmark can support such validation because it preserves baseline, accepted, rejected, and bounded-loop artifacts rather than only final aggregate numbers. A third agenda concerns interface design: the Scan--Use--Verify model should be evaluated as a digital-library interface, not only as static prose. A fourth agenda should test whether the loop acceptance rule predicts human benefit: a reader study can sample first-set acceptances, second-set acceptances, rejected ties, and unrefined parents to test comprehension, navigation, confidence calibration, and perceived preservation of voice.

# Glossary

::: description
Expected efficiency, accuracy, and comfort with which a specified reader can decode, navigate, integrate, evaluate, remember, and use a document for a specified task.

A bounded source excerpt selected to represent a plausible entry barrier, such as syntax, terminology, conceptual density, historical distance, or reference complexity.

A separate, source-linked aid that supports reading without claiming to replace the original work.

The practice of retaining the original text, linking to it, marking the aid as distinct, and limiting the aid's authority.

The decision that a task-focused controlled-language aid is appropriate only for bounded technical/reference support, not for every genre.

A layered Scan--Use--Verify companion that combines eligible support functions while retaining source links and limits.

A transparent rule- and feature-based analytic score, not a learned score or direct human outcome.

A fixed-budget candidate-generation process that accepts only structurally valid, source-preserving artifacts with a strictly positive predeclared proxy gain and stops under explicit convergence rules.
:::

# Conclusion

The benchmark makes a modest but useful claim. Difficult public-domain works need not be replaced to become more approachable. A reader can be given an orientation, a route, essential terms, a context caution, an interpretation boundary, a verification step, and an explicit return path to the source. Across 1,000 Gutenberg works, 5,272 core artifacts, and 3,000 bounded-loop candidates, the layered source-preserving companion produced the highest all-work reader-processability proxy and then reached a transparent proxy-saturation point. The second refinement set's +0.0008/4 gain and 1.0% acceptance rate show why the study stopped rather than treating more generated text as better text. The result is not evidence that classics have been solved. It is evidence that source-preserving accessibility can be designed, documented, compared, bounded, and tested without collapsing reader support into source substitution.

# Acknowledgment {#acknowledgment .unnumbered}

Thanks to AI/LLM model Manus 1.6 for the drafting, formatting and solutioning of this paper.

# Reproducibility and Provenance Checklist

  ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Item               Disclosure
  ------------------ --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Item               Disclosure

  Corpus identity    1,000 distinct English-language Project Gutenberg records, stored by canonical identifier with title, author, family, source URL, retrieval state, and replacement note.

  Acquisition        Documented Project Gutenberg rsync mirror retrieval, local caching, single-worker/resumable flow, EPUB fallback, and explicit same-domain substitutions for missing sources.

  Sampling frame     Purposeful high-friction reader-support corpus; not a random sample of Gutenberg or historical literature.

  Artifact states    5,272 core states: original, AI-communication, plain-English, source-critical, 272 eligible controlled-language, and amalgam conditions.

  Eligibility        Controlled language limited to technical/reference records. Ineligible records are N/A.

  Scoring            100-dimensional deterministic proxy; raw profiles, category means, and aggregates retained.

  Bounded loops      3,000 further candidates across two current-session sets; 188 strict accepted gains; early stops at 1.7% and 1.0% final-round acceptance.

  Verification       Source URL, preservation text, required headings, word range, eligibility alignment, score-record checks, parent immutability, positive accepted deltas, and workspace round logs.

  Non-claims         No human-reader effects, literary ranking, formal controlled-language certification, universal generalizability, or evidence that proxy saturation equals reader-outcome saturation.
  ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# Skills and Workflow Appendix

This appendix documents the named workflows used to construct, assess, analyze, and publish the benchmark. A workflow is a documented transformation or verification procedure, not an independent experimental condition and not evidence of a human-reader effect. The five reader-companion conditions remain the conditions stated in Table [1](#tab:conditions){reference-type="ref" reference="tab:conditions"}; the publication and research-support workflows are disclosed separately to make the project reproducible without overstating what any workflow validates.

## Direct artifact-generation and assessment workflows

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Workflow                                                 Experimental role                                                                                                Operational method                                                                                                                                                                                                                                                                                         Boundary and released evidence
  -------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Workflow                                                 Experimental role                                                                                                Operational method                                                                                                                                                                                                                                                                                         Boundary and released evidence

  AI Communication Style                                   Generated the 1,000 direct AI-communication companions.                                                          Frames the reader, task, genre, risk, and evidence state before drafting. It leads with the useful claim, names consequential actors, defines necessary terminology, separates fact from interpretation, and uses headings or lists only where they improve retrieval.                                     This is a directness-and-accountability intervention, not a general readability formula. The released `ai_communication` companions preserve source links, non-replacement language, and structural markers.

  Plain-English Expository Prose                           Generated the 1,000 plain-English companions.                                                                    Builds a preservation map, classifies the prose function, rebuilds macrostructure and discourse relations, clarifies terminology and syntax, then audits source-to-output recall, modality, scope, attribution, and causal status.                                                                         Plain English is not a low grade-level label, a summary, or ASD-STE100 certification. The released `plain_english` companions retain qualifications, source boundaries, and necessary technical language.

  ASD-STE100 Converter                                     Generated the 272 eligibility-limited technical/reference companions.                                            Uses a five-pass sequence: document classification and technical-name registry; vocabulary and approved-word review; sentence-structure repair; procedural or descriptive rules; and final consistency checking. It applies procedural clarity only where task-focused support is appropriate.             The workflow was not applied to literary, dramatic, poetic, theological, or other voice-sensitive works. Outputs are STE-informed technical/reference aids, not formal ASD-STE100 certifications; the 728 ineligible works are N/A, not zero.

  Extreme-Readability Amalgamation                         Generated the 1,000 layered extreme-readability amalgams.                                                        Maps the strongest support function across prior companions, writes a no-regression contract, and organizes support as Scan, Use, and Verify layers. It re-scores the integrated artifact against the same reader-processability rubric while preserving source links, caveats, and verification routes.   The amalgam is not a substitute edition or a claim of literary improvement. The released `amalgamated` companions make the layered route and non-replacement boundary inspectable.

  Reader-Processability Measurement                        Defined the 100-dimension deterministic assessment vocabulary used for every core artifact and loop candidate.   States reader and task scope, scores each dimension on the 0--4 anchor scale, retains per-dimension evidence and family means, and reports category profiles rather than only a total. It treats readability formulas as diagnostic inputs, not the whole construct.                                       The proxy is a structured analyst score, not a psychometric scale, a population estimate, or reader-study evidence. The release includes all R01--R100 score values, feature fields, evidence notes, and aggregate summaries.

  Fifth-pass Reader-Context and Source-Critical workflow   Generated the 1,000 source-critical companions added after the initial gauntlet.                                 Requires six support sections: Source Position, Context Before Interpretation, Terms to Unpack, Interpretation Boundary, Verification Step, and Next Reading Action. It makes provenance, interpretive limits, and source return paths explicit.                                                           This is an experiment-specific workflow documented by its protocol and verification records. It does not establish the correctness of every contextual interpretation; it makes the companion's authority and checkability visible.
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

## Research, source-organization, and publication workflows

  ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Workflow                          Project role                                                                          Operational method                                                                                                                                                                                                                                                                                   Boundary and released evidence
  --------------------------------- ------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Workflow                          Project role                                                                          Operational method                                                                                                                                                                                                                                                                                   Boundary and released evidence

  Semantic Compilation Full Stack   Supported the organization of complex source materials before downstream analysis.    Uses artifact framing, narrative and methodological archaeology, semantic construct extraction, normalization, deduplication, completion checks, and a canonical semantic-ontology representation. Its purpose is to make source structure reusable without silently collapsing distinct concepts.   This workflow supports traceability and concept organization; it is not a reader-companion condition and its use does not validate the corpus scores. Project protocols, manifests, and terminology fields provide the released audit trail.

  arXiv API Access                  Supported disciplined retrieval of research metadata during literature development.   Applies bounded API use, a minimum interval between requests, contact-identifying user-agent practice, caching, timeout handling, and backoff after rate limiting. Bulk alternatives are preferred for very large collections.                                                                       Literature retrieval did not generate or score Gutenberg companions. The paper's bibliography, research notes, and source citations remain the record of literature use.

  Multi-Format Paper Publisher      Produced the publication package.                                                     Uses the LaTeX manuscript as the master, compiles the PDF, derives Markdown and plain text, creates styled HTML with MathJax, creates DOCX, copies figures, and checks package integrity.                                                                                                            Format conversion does not change experimental data or validate scientific claims. The release contains the LaTeX master, all six rendered formats, the four processed figures, and the publication/validation scripts.
  ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

## Workflow composition and limits

The direct companion workflows were assigned different functions rather than treated as interchangeable "rewriting styles." Direct AI communication supplied actor--claim framing and action routes; plain-English editing supplied definitions and discourse relations; controlled language supplied restricted task clarity; the fifth pass supplied provenance and interpretation boundaries; and the amalgam integrated eligible functions into Scan--Use--Verify. The reader-processability workflow scored those visible functions. The source-organization, literature-access, and publishing workflows supported traceability and release preparation but neither altered the proxy definition nor converted proxy results into human outcomes.

No workflow in this appendix proves human comprehension, speed, retention, reading pleasure, literary value, historical correctness, universal accessibility, or formal controlled-language certification. Those require appropriately designed reader and domain-expert studies.

# Complete Reader-Processability Dimension Register

The complete rubric below is the controlled vocabulary used by the deterministic proxy. For the declared reader and task, every dimension is scored on the same ordinal scale: 0 = absent or harmful; 1 = weak, inconsistent, or repair-heavy; 2 = usable with substantial friction; 3 = reliable for the declared reader and task; and 4 = strong, adaptive, and independently usable. The dimensions are analytic traces, not a validated psychometric instrument.

  -------------------------------------------------------------------------------------------------------------
  ID     Family                                   Distinct dimension
  ------ ---------------------------------------- -------------------------------------------------------------
  ID     Family                                   Distinct dimension

  R01    Lexical access                           Familiarity of core words for the target reader

  R02    Lexical access                           Definition timing for technical terms

  R03    Lexical access                           Stability of term use across sections

  R04    Lexical access                           Plain-language explanation after needed technical language

  R05    Lexical access                           Control of unexplained abbreviations

  R06    Lexical access                           Concrete wording for abstract claims

  R07    Lexical access                           Low synonym drift for central concepts

  R08    Lexical access                           Reader-friendly labels for categories and layers

  R09    Lexical access                           Manageable lexical density in entry sections

  R10    Lexical access                           Support for unfamiliar but necessary vocabulary

  R11    Sentence processing                      Mean sentence burden for the target reader

  R12    Sentence processing                      Control of long multi-clause sentences

  R13    Sentence processing                      Explicit grammatical agents

  R14    Sentence processing                      Controlled nominalization load

  R15    Sentence processing                      Controlled passive voice where action matters

  R16    Sentence processing                      One main proposition per sentence when possible

  R17    Sentence processing                      Clear scope for qualifiers and negation

  R18    Sentence processing                      Low pronoun ambiguity

  R19    Sentence processing                      Clear parallel syntax in comparisons

  R20    Sentence processing                      Direct action syntax in instructions and warnings

  R21    Local cohesion                           Clear connection between adjacent sentences

  R22    Local cohesion                           Explicit cause--effect links

  R23    Local cohesion                           Explicit contrast links

  R24    Local cohesion                           Stable topic flow within paragraphs

  R25    Local cohesion                           Clear referents for examples and evidence

  R26    Local cohesion                           Purposeful repetition of central terms

  R27    Local cohesion                           Low redundancy without loss of reinforcement

  R28    Local cohesion                           Useful transition sentences between units

  R29    Local cohesion                           Clean separation of claim and support

  R30    Local cohesion                           Clean separation of fact, interpretation, and hypothesis

  R31    Global discourse                         Clear reader promise and document purpose

  R32    Global discourse                         Early construct or problem definition

  R33    Global discourse                         Predictable section order

  R34    Global discourse                         Informative headings

  R35    Global discourse                         Clear hierarchy of headings and subheadings

  R36    Global discourse                         Visible progression from orientation to use to verification

  R37    Global discourse                         Explicit return to the central question

  R38    Global discourse                         Conclusion that synthesizes rather than repeats

  R39    Global discourse                         Appropriate scope and length for the stated task

  R40    Global discourse                         Minimal structural backtracking or duplication

  R41    Conceptual modeling                      Definition of the core mechanism

  R42    Conceptual modeling                      Separation of related but non-equivalent constructs

  R43    Conceptual modeling                      Explanation of causal or functional relations

  R44    Conceptual modeling                      Use of examples that illuminate rather than decorate

  R45    Conceptual modeling                      Stated assumptions

  R46    Conceptual modeling                      Clear boundary conditions

  R47    Conceptual modeling                      Counterexample or failure-case support

  R48    Conceptual modeling                      Compression without conceptual distortion

  R49    Conceptual modeling                      Support for prediction or application

  R50    Conceptual modeling                      Preservation of necessary nuance

  R51    Evidential processability                Claim-to-source traceability

  R52    Evidential processability                Citation placement near the supported claim

  R53    Evidential processability                Distinction between evidence types

  R54    Evidential processability                Clear evidence-status labels

  R55    Evidential processability                Direct statement of uncertainty

  R56    Evidential processability                Direct statement of limitations

  R57    Evidential processability                Avoidance of causal overclaiming

  R58    Evidential processability                Balance of supporting and disconfirming evidence

  R59    Evidential processability                Reader access to reference identity

  R60    Evidential processability                Visible separation of diagnostics and final outcomes

  R61    Visual and navigational processability   Tables used for comparison or retrieval tasks

  R62    Visual and navigational processability   Figures have descriptive captions

  R63    Visual and navigational processability   Figures support, rather than repeat, prose

  R64    Visual and navigational processability   Scan-friendly summary devices

  R65    Visual and navigational processability   Consistent table-column logic

  R66    Visual and navigational processability   Readable table density

  R67    Visual and navigational processability   List and callout restraint

  R68    Visual and navigational processability   Stable visual hierarchy

  R69    Visual and navigational processability   Fast location of procedures and decisions

  R70    Visual and navigational processability   Cross-format navigation resilience

  R71    Task and transfer processability         Clear user decision or action

  R72    Task and transfer processability         Feasible next step

  R73    Task and transfer processability         Observable success condition

  R74    Task and transfer processability         Independent-use tool or template

  R75    Task and transfer processability         Worked example or use case

  R76    Task and transfer processability         Repair guidance for likely failure

  R77    Task and transfer processability         Appropriate task chunking

  R78    Task and transfer processability         Support for teach-back or reconstruction

  R79    Task and transfer processability         Delayed-application check

  R80    Task and transfer processability         Low dependence on author interpretation

  R81    Rhetorical and motivational support      Relevance to reader stakes

  R82    Rhetorical and motivational support      Honest opening tension or question

  R83    Rhetorical and motivational support      Respectful treatment of reader uncertainty

  R84    Rhetorical and motivational support      Calibrated confidence

  R85    Rhetorical and motivational support      Low generic or inflated language

  R86    Rhetorical and motivational support      Proportionate use of examples and stories

  R87    Rhetorical and motivational support      Reader autonomy and agency

  R88    Rhetorical and motivational support      Clear benefit without manipulation

  R89    Rhetorical and motivational support      Productive conclusion and continuation

  R90    Rhetorical and motivational support      Tone fit for reader and task

  R91    Inclusion and format resilience          Support for readers with varied prior knowledge

  R92    Inclusion and format resilience          Support for English-as-an-additional-language readers

  R93    Inclusion and format resilience          Support for screen-reader and linear reading

  R94    Inclusion and format resilience          Low reliance on color-only or image-only meaning

  R95    Inclusion and format resilience          Descriptive alternative text or captions

  R96    Inclusion and format resilience          Avoidance of narrow cultural performance norms

  R97    Inclusion and format resilience          Accessible handling of acronyms and notation

  R98    Inclusion and format resilience          Clear consent, privacy, or data-use language when relevant

  R99    Inclusion and format resilience          Stable reading experience in PDF, DOCX, HTML, and text

  R100   Inclusion and format resilience          Explicit reader-scope and accessibility limitations
  -------------------------------------------------------------------------------------------------------------

# Repository Release Contents and Reproduction Boundaries

The repository-ready release converts the data-availability statement into a structured upload package. It includes the corpus metadata, intermediate companions, per-artifact deterministic score records, loop records, verification results, analysis scripts, protocols, rendered figures, checksums, and documentation. The release intentionally does not redistribute full Project Gutenberg source texts. Each corpus record instead retains a canonical identifier and source URL so the primary source remains separate from the companion layer.

  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Release path               Expected contents                                                                                                                                                                     Reproducibility purpose
  -------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------------
  Release path               Expected contents                                                                                                                                                                     Reproducibility purpose

  `data/corpus/`             1,000-work CSV manifest, retrieval log, source-fallback resolution, and corpus summaries.                                                                                             Identifies each work, acquisition status, provenance, family, adaptation limit, and canonical source route.

  `data/companions/`         4,272 intermediate reader companions: 1,000 AI-communication, 1,000 plain-English, 272 eligibility-limited controlled-language, 1,000 source-critical, and 1,000 amalgamated files.   Allows inspection of all generated core support artifacts without confusing them with the original works.

  `data/scores/`             Authoritative 5,272-row JSONL score record, aggregate summaries, and variant summaries.                                                                                               Exposes aggregate proxy values, ten family means, R01--R100 scores, features, and evidence notes.

  `data/refinement_loops/`   First-set 2,000 candidate records and second-set 1,000 candidate records, summaries, and parent-state logs.                                                                           Preserves accepted, rejected, and tied candidates so the 188 accepted strict gains and early-stop rules can be independently audited.

  `verification/`            Core, fifth-pass, first-loop, and second-loop verification JSON, reports, and visual-check notes.                                                                                     Documents structural gates, source preservation, score alignment, positive deltas, parent immutability, and stopping conditions.

  `code/`                    Retrieval, generation, scoring, verification, analysis, figure, loop, publication, and package-validation scripts.                                                                    Supplies the executable audit trail for the documented workflow; scripts may require a local environment and public source access.

  `docs/`                    README, data dictionary, skills appendix source, rubric source, release manifest, checksums, and rights and provenance notice.                                                        Explains scope, schemas, package integrity, release limitations, and how to reconstruct or inspect results.

  `paper/`                   LaTeX master, PDF, DOCX, Markdown, HTML, TXT, four PNG figures, visual-asset register, and final validation report.                                                                   Provides the citable manuscript and the renderings needed for repository preview, archival, and reuse.
  --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

The repository is an audit and replication resource, not a claim that re-running a generative workflow will reproduce identical prose. Reproduction at the release level means that a reviewer can inspect the frozen artifacts, recompute deterministic scores from the supplied records and scripts where dependencies remain available, check figures against the score file, and verify the documented acceptance and stop decisions. Any reuse must preserve the original-source links, the non-replacement status of companions, the controlled-language eligibility boundary, and the paper's non-claims.

# Recommended arXiv Submission Metadata

-   Primary category: cs.CL (Computation and Language).

-   Secondary categories: cs.DL (Digital Libraries) and cs.AI (Artificial Intelligence).

-   Data availability: the repository-ready release contains the corpus manifest, intermediate reader companions, deterministic score records, verification outputs, protocols, figures, and scripts as downloadable experiment artifacts.

-   Ethics and preservation note: generated companions are source-linked aids and should not be redistributed as replacements for original works.

::: thebibliography
99

Flesch, R. (1948). A new readability yardstick. *Journal of Applied Psychology*, 32(3), 221--233. Kincaid, J. P., Fishburne, R. P., Rogers, R. L., & Chissom, B. S. (1975). *Derivation of new readability formulas*. Naval Technical Training Command Research Branch Report 8--75. Dale, E., & Chall, J. S. (1948). A formula for predicting readability. *Educational Research Bulletin*, 27, 11--20. McNamara, D. S., & Kintsch, W. (1996). Learning from texts: Effects of prior knowledge and text coherence. *Discourse Processes*, 22(3), 247--288. Graesser, A. C., McNamara, D. S., Louwerse, M. M., & Cai, Z. (2004). Coh-Metrix: Analysis of text on cohesion and language. *Behavior Research Methods, Instruments, & Computers*, 36, 193--202. Schwarm, S. E., & Ostendorf, M. (2005). Reading level assessment using support vector machines and statistical language models. In *ACL* (pp. 523--530). Collins-Thompson, K., & Callan, J. (2005). Predicting reading difficulty with statistical language models. *JASIST*, 56(13), 1448--1462. Pitler, E., & Nenkova, A. (2008). Revisiting readability: A unified framework for predicting text quality. In *EMNLP* (pp. 186--195). Crossley, S. A., Greenfield, J., & McNamara, D. S. (2008). Assessing text readability using cognitively based indices. *TESOL Quarterly*, 42(3), 475--493. Crossley, S. A., Skalicky, S., & Dascalu, M. (2019). Moving beyond classic readability formulas: New methods and new models. *Journal of Research in Reading*, 42(3--4), 541--561. Crossley, S. A., Heintz, A., Choi, J. S., Batchelor, J., Karimi, M., & Malatinszky, A. (2023). A large-scaled corpus for assessing text readability. *Behavior Research Methods*, 55, 491--507. https://doi.org/10.3758/s13428-022-01802-x Chandrasekar, R., Doran, C., & Srinivas, B. (1996). Motivations and methods for text simplification. In *COLING* (pp. 1041--1044). Petersen, S. E., & Ostendorf, M. (2007). Text simplification for language learners: A corpus analysis. In *Workshop on Speech and Language Technology in Education*. Xu, W., Napoles, C., Pavlick, E., Chen, Q., & Callison-Burch, C. (2016). Optimizing statistical machine translation for text simplification. *TACL*, 4, 401--415. Zhang, X., & Lapata, M. (2017). Sentence simplification with deep reinforcement learning. In *EMNLP* (pp. 584--594). Martin, L., Fan, A., de la Clergerie, E., Bordes, A., & Sagot, B. (2020). MUSS: Multilingual unsupervised sentence simplification by mining paraphrases. In *EMNLP* (pp. 1964--1976). Alva-Manchego, F., Martin, L., Scarton, C., Specia, L., & Xu, W. (2020). ASSET: A dataset for tuning and evaluation of text simplification models with multiple rewriting transformations. In *ACL* (pp. 4668--4679). Štajner, S. (2021). Automatic text simplification for social good: Progress and challenges. *Findings of ACL-IJCNLP*, 2637--2652. Agrawal, S., & Carpuat, M. (2024). Do text simplification systems preserve meaning? A human evaluation via reading comprehension. *Transactions of the Association for Computational Linguistics*, 12, 432--448. <https://doi.org/10.1162/tacl_a_00653> Alva-Manchego, F., et al. (2021). ASSET: A dataset for tuning and evaluation of text simplification models with multiple rewriting transformations. *ACL*. Banić, A., Fidahić, M., Šuto, J., Roje, R., Vuka, I., Puljak, L., & Buljan, I. (2022). Conclusiveness, linguistic characteristics and readability of Cochrane plain language summaries of intervention reviews. *BMC Medical Research Methodology*, 22, 240. https://doi.org/10.1186/s12874-022-01721-7 Rosenberg, A., Walker, J., Griffiths, S., & Jenkins, R. (2023). Plain language summaries: Enabling increased diversity, equity, inclusion and accessibility in scholarly publishing. *Learned Publishing*, 36(1), 109--118. https://doi.org/10.1002/leap.1524 Van Mierlo, W. (2022). The scholarly edition as digital experience: Reading, editing, curating. *Textual Cultures*, 15(1). https://doi.org/10.14434/tc.v15i1.34504 Zethsen, K. K. (2009). Intralingual translation: An attempt at description. *Meta*, 54(4), 795--812. Hill-Madsen, A. (2019). The heterogeneity of intralingual translation. *Meta*, 64(1), 203--226. Luo, S. (2019). What can intralingual translation do? *Translation Studies*, 12(3), 261--276. Gerlach, M., & Font-Clos, F. (2020). A standardized Project Gutenberg corpus for statistical analysis of natural language and quantitative linguistics. *Entropy*, 22(1), 126. https://doi.org/10.3390/e22010126 Gebru, T., Morgenstern, J., Vecchione, B., Wortman Vaughan, J., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86--92. Bender, E. M., & Friedman, B. (2018). Data statements for natural language processing: Toward mitigating system bias and enabling better science. *TACL*, 6, 587--604. Pushkarna, M., Zaldivar, A., & Kjartansson, O. (2022). Data cards: Purposeful and transparent dataset documentation for responsible AI. In *FAccT* (pp. 1776--1826). https://doi.org/10.1145/3531146.3533231 Kapoor, S., Cantrell, E. M., et al. (2024). REFORMS: Consensus-based recommendations for machine-learning-based science. *Science Advances*, 10(18), eadk3452. https://doi.org/10.1126/sciadv.adk3452 Project Gutenberg. (2026). Offline catalogs and feeds; mirroring how-to. <https://www.gutenberg.org/ebooks/offline_catalogs.html>; <https://www.gutenberg.org/help/mirroring.html>.
:::
