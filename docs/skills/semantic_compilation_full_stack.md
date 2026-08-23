---
name: semantic-compilation-full-stack
description: >
  Compile any scholarly paper, technical document, policy, legislation, report,
  whitepaper, thesis, specification, or knowledge artifact into a Canonical
  Semantic Ontology (CSO). Performs semantic discovery, narrative archaeology,
  methodological archaeology, ontology construction, normalization,
  deduplication, and ontology completion before downstream reasoning. Functions
  as the semantic front-end compiler of the reasoning ecosystem — analogous to
  an AST generator in a compiler. Use whenever a downstream skill (causal
  inference, legal reasoning, policy analysis, scientific review, knowledge
  graph generation, education, or visualization) will consume a complex artifact,
  whenever semantic completeness matters more than speed, or whenever the same
  document will be reused across multiple downstream analyses. Never use for
  purely conversational queries, simple look-ups, or tasks where summarization
  is explicitly requested instead of semantic compilation.
version: 1.0
category: Knowledge Compilation
priority: Execute before domain-specific reasoning skills (causal-inference-full-stack, legal reasoning, policy reasoning, scientific review).
---

# Semantic Compilation Full Stack

One discipline for converting raw documents into reusable semantic intermediate
representations. The goal is **not** to solve the domain problem. The goal is to
compile semantic meaning into a Canonical Semantic Ontology (CSO) that all
downstream skills consume without re-deriving it.

**83 constructs. 11 stages. Every stage has an exit gate. The order is a
topological sort — a construct is never produced before the constructs it
depends on.**

---

## Off-ramp (read first)

Run the full pipeline when a document will feed a downstream reasoning skill,
when semantic completeness matters (research synthesis, litigation, policy
design, cross-paper comparison), or when the same artifact will be reused
across multiple analyses.

**Partial entry is allowed but must be declared.** If a validated Artifact
Profile already exists from a prior run, enter at Stage 1 and state "Stage 0
taken from prior run dated [date]." If narrative archaeology is complete and
only method extraction remains, enter at Stage 2. **Never skip a stage
silently; a skipped stage is an unstated semantic assumption.**

Skip the full pipeline when:
- The document is a short operational memo with no theoretical claims.
- The user explicitly requests a summary rather than a semantic compilation.
- The downstream task needs only one narrow construct (e.g., extract the
  research hypothesis only).

In those cases, extract the specific construct directly and annotate it with
its explicitness class (explicit / implicit / inferred / extrapolated / hidden).

---

## The 11 stages

```
STAGE 0   ARTIFACT FRAMING          → gate: Artifact Profile complete and locked
STAGE 1   NARRATIVE ARCHAEOLOGY     → gate: all Story Boxes classified; narrative arc closed
STAGE 2   METHODOLOGICAL ARCHAEOLOGY→ gate: all Method Boxes classified; failure modes named
STAGE 3   NARRATIVE GRAPH           → gate: all nodes and edge types rendered; no orphan nodes
STAGE 4   METHOD GRAPH              → gate: pipelines rendered; dependencies traceable
STAGE 5   SEMANTIC CONSTRUCT EXTRACT→ gate: all 9 construct classes populated; explicitness tagged
STAGE 6   ONTOLOGY NORMALIZATION    → gate: canonical names assigned; synonym map produced
STAGE 7   ONTOLOGY DEDUPLICATION    → gate: no duplicate node or relationship; provenance preserved
STAGE 8   ONTOLOGY COMPLETION       → gate: missing branches searched; gap report produced
STAGE 9   CANONICAL SEMANTIC ONTOL. → gate: every CSO object has all 15 required fields
STAGE 10  FORMAL ONTOLOGY PREP      → gate: every construct marked for downstream readiness
```

The stage order encodes hard dependencies. You cannot build a Narrative Graph
(Stage 3) without the Story Boxes (Stage 1). You cannot deduplicate (Stage 7)
what has not been normalized (Stage 6). You cannot declare the CSO complete
(Stage 9) without the Completion Report (Stage 8).

---

## STAGE 0 — Artifact Framing
*Constructs 001–010 · Exit gate: Artifact Profile complete and locked before any content extraction begins*

Framing is not summarization. It is the calibration pass that sets all
downstream parsing decisions. A mis-framed artifact produces systematically
wrong archaeology.

**001 · Document Type.** Classify: empirical paper / theoretical paper / policy
document / legislation / technical specification / whitepaper / dissertation /
report / monograph / other. The type governs which archaeology protocols are
activated.

**002 · Discipline and Domain.** Name the primary discipline (economics,
medicine, law, computer science, etc.) and sub-domain. Multi-disciplinary
documents get a discipline stack, ordered by prominence.

**003 · Intended Audience.** Practitioners / academics / policymakers / general
public / mixed. Audience calibrates the abstraction level of downstream
constructs — policy documents hide methodological assumptions that academic
papers expose.

**004 · Abstraction Level.** Map position on the abstraction ladder:
  - L1 Empirical instance
  - L2 Generalization across instances
  - L3 Mechanism claim
  - L4 Theoretical framework
  - L5 Meta-theoretical or paradigmatic claim

Documents routinely operate at multiple levels simultaneously. Mark all levels
present.

**005 · Research Paradigm.** Positivist / interpretivist / critical realist /
pragmatist / constructivist / mixed. The paradigm determines what counts as
evidence and what counts as a valid explanation in this artifact.

**006 · Epistemology.** How does this artifact claim to know things? Inductive /
deductive / abductive / Bayesian / formal proof / expert consensus / narrative?
State explicitly; do not infer from discipline alone.

**007 · Ontology.** What does this artifact treat as real? Individualist /
structuralist / relational / emergentist / constructivist / realist? Ontological
commitments are usually implicit; surface them.

**008 · Scope.** Temporal scope (historical period, forecasting horizon),
geographic scope, institutional scope, population scope. Scope boundaries are
frequently violated inside the document — note that as a tension at this stage.

**009 · Core Assumptions.** List the foundational assumptions the argument
depends on. Distinguish:
  - stated assumptions (the authors list them)
  - load-bearing unstated assumptions (the argument fails without them, authors
    did not list them)
  - convenience assumptions (simplifications that could be relaxed without
    destroying the main claim)

**010 · Framing Lock.** State the Artifact Profile in a structured block before
proceeding. It is immutable for the remainder of the run unless a later stage
reveals a framing error — in which case, return to Stage 0, revise, and re-run
from Stage 1.

> **Gate:** Artifact Profile produced covering constructs 001–010. Every field
> answered, not left blank. Proceed to Stage 1 only after the profile is
> complete.

---

## STAGE 1 — Narrative Archaeology
*Constructs 011–030 · Exit gate: all Story Boxes classified; narrative arc from world model to future narrative is closed*

Narrative archaeology recovers the story the document tells — including the
story it does not know it is telling.

**011 · World Model.** The implicit picture of how the relevant part of the
world works that the document assumes as background. Often never stated.
Reconstruct it.

**012 · Setting.** The institutional, historical, geographic, and social context
the document presupposes. Missing setting information is a frequent source of
external-validity problems.

**013 · Actors.** All agents — individual, organizational, or systemic — that
appear or are implied. Include absent actors whose absence is itself
consequential.

**014 · Stakeholders.** Distinguish actors from stakeholders: stakeholders are
affected by the claims but may not appear as actors. Surface hidden
stakeholders.

**015 · Protagonist.** The agent or entity whose problem the document is solving
or whose perspective the document adopts. Not always the stated subject.

**016 · Antagonist.** The force, agent, structure, or condition that opposes the
protagonist's interests or creates the problem. Can be a market failure, an
institution, a policy, or inertia.

**017 · Beneficiaries.** Who gains if the document's recommendations or findings
are acted on? Frequently different from the stated target population.

**018 · Motivations, Tensions, and Conflicts.** The driving forces behind actor
behavior. Surface conflicts between stated motivations and revealed motivations.

**019 · Incentives and Constraints.** The reward structures and binding limits
shaping actor behavior. Distinguish material, reputational, legal, and
epistemic incentives.

**020 · Opportunities.** The windows for action the document identifies or
implies.

**021 · Explicit Problems.** Problems the document directly names and frames.

**022 · Implicit Problems.** Problems the document addresses without naming —
visible in the solutions it recommends.

**023 · Hidden Problems.** Problems the document does not address but that are
visible from outside its frame — including problems its own solutions may
create.

**024 · Research Gap.** The specific absence in prior knowledge that the document
claims to fill. Distinguish stated gap from actual gap; they frequently diverge.

**025 · Hypotheses and Thesis.** All testable propositions or central arguments,
numbered. For theoretical papers, the thesis. For empirical papers, the
hypotheses. For policy documents, the central normative claim.

**026 · Arguments and Evidence.** For each hypothesis or thesis, the inferential
chain and the evidence it rests on. Mark where the evidence is thin.

**027 · Counterarguments.** Arguments the document anticipates and addresses, and
arguments it ignores that should have been addressed.

**028 · Transitions.** How the document moves between sections — these encode
the implicit logical dependencies between claims.

**029 · Narrative Arc.** The complete story from problem identification through
intervention to resolution, with all tension points and turning points.

**030 · Future Narrative.** What the document projects forward — explicitly or
implicitly — as the expected trajectory if its findings are accepted or rejected.

**Story Box format.** Every recovered narrative element is a Story Box:

```
STORY BOX [ID]
Construct:     [011–030]
Content:       [recovered element]
Explicitness:  [explicit | implicit | inferred | extrapolated | hidden]
Confidence:    [0–100%]
Provenance:    [section, paragraph, or "inferred from structure"]
```

> **Gate:** All 20 construct classes attempted; Story Boxes produced; narrative
> arc complete from world model (011) to future narrative (030); no construct
> left blank without a documented reason.

---

## STAGE 2 — Methodological Archaeology
*Constructs 031–050 · Exit gate: all Method Boxes classified; failure modes explicitly named*

Methodological archaeology recovers the epistemic machinery the document uses,
including machinery the document does not acknowledge.

**031 · Research Paradigm (method layer).** Confirm or revise the paradigm
identified in Stage 0 in light of the actual methods used. Paradigm–method
mismatches are common and analytically important.

**032 · Epistemological Commitments.** What must be true about knowledge for
this method to be valid? State them.

**033 · Ontological Commitments (method layer).** What must exist for this
method to measure what it claims to measure?

**034 · Methodology.** The overall design: experiment / quasi-experiment /
observational study / case study / simulation / literature synthesis / formal
analysis / mixed.

**035 · Reasoning Patterns.** Deductive / inductive / abductive / counterfactual /
analogy / formal proof. A paper may use several; enumerate all.

**036 · Units of Analysis.** What the paper treats as the elementary object
of study. Mismatch between unit of analysis and unit of inference is a common
failure mode.

**037 · Variables.** All named and implied variables: dependent, independent,
control, mediating, moderating, instrumental, latent, excluded.

**038 · Measurement.** How each variable is operationalized. Note proxy
measures, index construction, and measurement assumptions.

**039 · Identification Strategy.** The design feature the paper relies on to
separate the effect of interest from confounding. If none is named, state
"no identification strategy declared."

**040 · Validation Strategy.** Robustness checks, sensitivity analyses,
falsification tests, out-of-sample tests. If absent, state that.

**041 · Abstraction Ladder (method).** At what level does the method operate,
and what levels does it skip? Skipped levels are generalization claims that
are not supported by the method.

**042 · Failure Modes.** The ways the method can produce wrong answers even
when executed correctly. Enumerate: measurement failure, identification failure,
extrapolation failure, model misspecification, sample selection, publication
bias.

**043 · Optimization Targets.** What the method implicitly maximizes or
minimizes — e.g., statistical power, parsimony, interpretability, robustness to
distributional shift.

**044 · Institutional Assumptions.** What the method assumes about how
institutions, markets, or organizations behave. These are usually implicit and
frequently violated in applied work.

**045 · Data Sources.** All data sources used or implied. For each: provenance,
vintage, coverage, known limitations.

**046 · Estimands.** The precise quantities the paper claims to identify or
estimate. Distinguish the quantity of interest from the quantity actually
estimable given the data and design.

**047 · Sample.** The actual population studied; the population the results are
claimed to generalize to; and the gap between them.

**048 · Analytical Pipeline.** The sequence of analytical steps from raw data to
final result. Reconstruct it even when not stated.

**049 · Implicit Comparators.** The counterfactual states the method compares
against, even when unstated (e.g., "no intervention," "pre-period baseline").

**050 · Missing Methods.** Methods that should have been applied given the claims
made but were not. State each and explain why it matters.

**Method Box format:**

```
METHOD BOX [ID]
Construct:     [031–050]
Content:       [recovered element]
Explicitness:  [explicit | implicit | inferred | extrapolated | hidden]
Confidence:    [0–100%]
Provenance:    [section, paragraph, or "inferred from design"]
```

> **Gate:** All 20 construct classes attempted; failure modes (042) populated
> with at least one entry; no construct left blank without documentation.

---

## STAGE 3 — Narrative Graph
*Constructs 051–055 · Exit gate: no orphan nodes; all edge types present; temporal ordering consistent*

Convert Story Boxes into a directed graph. The Narrative Graph is the
structural representation of the document's argumentative logic.

**051 · Nodes.** Each distinct actor, problem, event, claim, hypothesis,
intervention, and resolution from Stage 1 becomes a node. Assign a stable ID
and the Story Box construct class.

**052 · Edges and Edge Types.** Directed edges encode:
  - *causes* (X causes Y)
  - *motivates* (X motivates actor A)
  - *enables* (X enables Y)
  - *conflicts_with* (X conflicts with Y)
  - *resolves* (X resolves tension Y)
  - *depends_on* (claim X depends on claim Y)
  - *provides_evidence_for* (E supports claim C)
  - *contradicts* (X contradicts Y)

**053 · Temporal Ordering.** Order nodes and edges along a timeline where
relevant. Distinguish synchronic (same-time) from diachronic (over-time)
relationships.

**054 · Goal, Conflict, and Resolution Chains.** Trace the full arc: what goal
drives the protagonist, what conflict obstructs it, what resolution the document
proposes, and whether the resolution fully closes the conflict.

**055 · Narrative Graph Integrity Check.** Verify: no node is isolated; every
claim node has at least one incoming evidence edge; the protagonist's arc has a
complete path from world model to future narrative.

> **Gate:** Narrative Graph produced; orphan check passed; all edge types
> represented; temporal ordering annotated.

---

## STAGE 4 — Method Graph
*Constructs 056–060 · Exit gate: pipelines rendered; every dependency traceable to a Method Box*

Convert Method Boxes into a directed graph of epistemic dependencies.

**056 · Method Dependency Nodes.** Each data source, analytical step, and
validation check from Stage 2 becomes a node.

**057 · Evidence Pipeline.** Trace the path from raw data sources through
processing, to the final estimand. Every step in the pipeline must be
representable as a node.

**058 · Measurement Pipeline.** Trace how each variable in the theoretical model
connects to its observed operationalization.

**059 · Reasoning Pipeline.** Map the inferential steps — deductive, inductive,
abductive — that connect evidence to conclusions.

**060 · Validation Pipeline.** Trace how each robustness check connects to the
primary conclusion it is meant to validate. A missing validation pipeline for a
primary claim is a vulnerability, not a gap — note it as such.

> **Gate:** Method Graph produced; evidence pipeline covers all primary claims;
> all dependencies traceable to Stage 2 Method Boxes.

---

## STAGE 5 — Semantic Construct Extraction
*Constructs 061–069 · Exit gate: all 9 construct classes populated; every construct has an explicitness tag*

Extract all semantic objects from the document, drawing on both the Narrative
Graph (Stage 3) and Method Graph (Stage 4) as the source inventory.

**061 · Entities.** Named objects — organizations, people, places, programs,
instruments, datasets, technologies.

**062 · Events and Processes.** Occurrences (singular) and sequences
(repeated/ongoing) that are causally or narratively relevant.

**063 · Mechanisms.** The explanatory pathways through which causes produce
effects. A mechanism is not a correlation; it is a process with identifiable
intermediate steps.

**064 · Relationships.** Non-causal associations, co-occurrences, structural
links, definitional dependencies, and classification relationships.

**065 · Institutions and Governance Structures.** Formal and informal rules,
organizations, and enforcement mechanisms. These are frequently the implicit
actors behind aggregate outcomes.

**066 · Theories, Frameworks, and Models.** Named and unnamed theoretical
structures the document draws on or contributes to.

**067 · Normative Claims.** Statements about what should be, what is good, what
is just, what constitutes success. Normative claims are frequently embedded in
apparently empirical language — surface them.

**068 · Causal Claims.** All assertions that X produces Y. Tag each with:
  - stated strength (association / effect / causal mechanism)
  - identification basis (experimental / quasi-experimental / observational /
    theoretical / asserted)
  - directionality confidence

**069 · Measurement Assumptions.** The assumptions required for the chosen
operationalization of each construct to be valid. Frequently implicit.

**Construct entry format:**

```
CONSTRUCT [ID]
Class:           [061–069]
Label:           [short canonical name]
Description:     [one to three sentences]
Explicitness:    [explicit | implicit | inferred | extrapolated | hidden]
Evidence Base:   [Stage 1 / Stage 2 / both / none — inferred from structure]
Confidence:      [0–100%]
```

> **Gate:** All 9 construct classes populated; explicitness tag on every entry;
> no construct omitted without documentation.

---

## STAGE 6 — Ontology Normalization
*Constructs 070–074 · Exit gate: canonical names assigned; synonym map produced; no two names for the same concept remain*

The raw construct inventory from Stage 5 contains aliases, disciplinary
synonyms, abstraction-level conflations, and terminological inconsistency.
Normalization produces a single canonical name for every concept.

**070 · Alias Resolution.** Identify terms used interchangeably within the
document and across the constructs extracted. Collapse to one canonical name;
list all aliases.

**071 · Synonym Merging.** Resolve cross-disciplinary synonyms — the same
concept named differently in economics vs. sociology vs. law. Adopt the
canonical name from the document's primary discipline; note alternatives.

**072 · Abstraction-Level Separation.** Distinguish constructs that appear to
be the same but operate at different abstraction levels (e.g., "poverty" at L1
instance vs. L3 mechanism vs. L4 framework). Separate them into distinct nodes;
link with abstraction-level edges.

**073 · Terminological Drift.** Identify terms whose meaning shifts across
sections. Document the drift; assign separate construct IDs to the distinct
usages with a drift note.

**074 · Normalization Registry.** Produce a structured registry:

```
NORMALIZATION ENTRY [ID]
Canonical Name:  [preferred term]
Aliases:         [all variants encountered]
Source:          [Stage 5 construct IDs]
Decision Basis:  [why this canonical name was chosen]
```

> **Gate:** Every construct from Stage 5 has a canonical name; synonym map
> produced; no two different canonical names refer to the same concept; drift
> cases documented.

---

## STAGE 7 — Ontology Deduplication
*Constructs 075–078 · Exit gate: no duplicate node or relationship; provenance chain preserved for every merged entry*

After normalization, residual duplicates arise from different parts of the
document independently generating the same construct, or from extraction
producing near-identical entries. Deduplication merges these while preserving
all provenance.

**075 · Duplicate Node Detection.** Compare all normalized constructs pairwise
on label, definition, and relationship structure. Flag any pair with >80%
overlap for merger review.

**076 · Duplicate Relationship Detection.** Identify relationship entries that
encode the same directed connection between the same two nodes, possibly
with different relationship type labels. Merge to the most precise type; note
the aliases.

**077 · Duplicate Mechanism Detection.** Mechanisms are especially prone to
duplication because they are generated from both narrative archaeology (Stage 1)
and construct extraction (Stage 5). Merge mechanism entries that describe the
same causal pathway.

**078 · Deduplication Log.** For every merge:

```
DEDUPLICATION ENTRY [ID]
Merged From:          [construct IDs merged]
Surviving ID:         [canonical construct ID retained]
Rationale:            [why these were judged identical]
Provenance Preserved: [original source nodes annotated on surviving ID]
```

> **Gate:** Deduplication Log produced; no duplicate node or relationship
> remains; every merged entry has its provenance annotated on the surviving
> node.

---

## STAGE 8 — Ontology Completion
*Constructs 079–083 · Exit gate: gap report produced; every structural gap explicitly classified*

Completion is the reverse of extraction: instead of recovering what is present,
it surfaces what is absent. A CSO with only the constructs in the document is
an incomplete semantic model.

**079 · Missing Parents.** For every construct, ask: what higher-order category
or theoretical parent should this belong to that is not in the current ontology?
Add implied parents with explicitness class "inferred" or "hidden."

**080 · Missing Children.** For every category-level or framework-level
construct, ask: what specific instances, subtypes, or operationalizations are
implied but absent?

**081 · Missing Mediators, Moderators, and Confounders.** For every causal claim
(construct class 068), identify variables that should mediate, moderate, or
confound the relationship but are not in the document's model.

**082 · Missing Latent Variables and Feedback Loops.** Surface latent variables
implied by the mechanisms and constructs present. Identify feedback loops the
document treats as open chains.

**083 · Ontology Gap Report.** Produce a structured gap inventory:

```
GAP ENTRY [ID]
Gap Type:          [missing parent | missing child | missing mediator |
                    missing moderator | missing confounder | missing latent
                    variable | missing feedback loop | missing abstraction
                    level | missing temporal link | missing branch]
Description:       [what is missing and why it matters]
Implied By:        [which Stage 5–7 constructs imply this gap]
Downstream Risk:   [what downstream skill will be misled if this gap is not noted]
Explicitness:      [inferred | hidden]
```

> **Gate:** Gap report produced with at least one entry per gap type (or an
> explicit "none found" for each type); every gap has a Downstream Risk field
> populated.

---

## STAGE 9 — Canonical Semantic Ontology
*Construct 084 · Exit gate: every CSO object has all 15 required fields populated*

Assemble the fully normalized, deduplicated, and completed construct inventory
into the Canonical Semantic Ontology. The CSO is the reusable intermediate
representation consumed by downstream skills.

**084 · CSO Object Schema.** Every construct in the CSO must conform to this
schema:

```
CSO OBJECT [ID]
Preferred Name:          [canonical label from Stage 6]
Aliases:                 [synonym list from Stage 6]
Class:                   [061–069 construct class]
Definition:              [one precise sentence]
Description:             [two to five sentences expanding the definition]
Narrative Source:        [Stage 1 Story Box IDs that generated this construct]
Method Source:           [Stage 2 Method Box IDs that generated this construct]
Evidence:                [what in the document supports this construct's
                          existence and characterization]
Explicitness:            [explicit | implicit | inferred | extrapolated | hidden]
Confidence:              [0–100%]
Abstraction Level:       [L1–L5 from construct 004]
Relationships:           [list of directed relationships to other CSO objects,
                          with relationship type]
Parents:                 [higher-order CSO objects this belongs under]
Children:                [lower-order CSO objects this subsumes]
Formalization Readiness: [low | medium | high — populated after Stage 10]
```

> **Gate:** All 15 fields populated for every CSO object. No partial entries.
> Objects with genuinely unknowable fields carry "not determinable from artifact"
> with a reason, not a blank.

---

## STAGE 10 — Canonical Formal Ontology Preparation
*Constructs 085–093 · Exit gate: every construct marked for downstream readiness; report produced*

Stage 10 annotates each CSO object for consumption by specific downstream
skills. This annotation does not transform the CSO; it marks which objects
are ready for formal treatment and which require further specification before
downstream skills can use them.

**085 · SCM-ready.** Can this construct be represented as a variable in a
Structural Causal Model? Requires: a well-defined domain, at least one implied
causal parent or child, no fundamental measurement ambiguity.

**086 · DAG-ready.** Can this construct serve as a node in a Directed Acyclic
Graph? Requires: SCM-ready plus a plausible temporal ordering relative to other
DAG-ready constructs.

**087 · ADMG-ready.** Does this construct imply a latent common cause structure
requiring bidirected arcs in an Acyclic Directed Mixed Graph?

**088 · Counterfactual-ready.** Can this construct appear in a well-formed
counterfactual query — i.e., does it have a coherent intervention or
manipulation defined?

**089 · Transportability-ready.** Does this construct carry scope metadata
(population, setting, time period) sufficient for a transportability analysis?

**090 · Identification-ready.** Does this construct have a sufficiently specified
causal query and a plausible identification strategy, even if the strategy has
not yet been formally verified?

**091 · Intervention-ready.** Is there a coherent policy lever associated with
this construct — a way to change its value through an action?

**092 · Mediation-ready.** Does this construct sit on a plausible causal pathway
between an exposure and an outcome in a way that supports mediation analysis?

**093 · Sensitivity-ready.** Does this construct have enough specification to
support a sensitivity analysis — i.e., is the direction and plausible magnitude
of unmeasured confounding articulable?

**Readiness annotation format:**

```
READINESS ANNOTATION [CSO Object ID]
SCM-ready:              [yes | partial | no] — [reason if no or partial]
DAG-ready:              [yes | partial | no] — [reason]
ADMG-ready:             [yes | no] — [reason]
Counterfactual-ready:   [yes | partial | no] — [reason]
Transportability-ready: [yes | partial | no] — [reason]
Identification-ready:   [yes | partial | no] — [reason]
Intervention-ready:     [yes | no] — [reason]
Mediation-ready:        [yes | no] — [reason]
Sensitivity-ready:      [yes | partial | no] — [reason]
Recommended downstream skills: [list]
```

> **Gate:** Readiness annotations produced for all CSO objects; every
> "partial" or "no" has a reason; recommended downstream skills populated.

---

## Export Package

A completed run of this skill always produces these 12 deliverables:

```
01  Artifact Profile                    (Stage 0)
02  Story Boxes                         (Stage 1)
03  Method Boxes                        (Stage 2)
04  Narrative Graph                     (Stage 3)
05  Method Graph                        (Stage 4)
06  Semantic Construct Inventory        (Stage 5)
07  Ontology Normalization Registry     (Stage 6)
08  Deduplication Log                   (Stage 7)
09  Ontology Gap Report                 (Stage 8)
10  Canonical Semantic Ontology (CSO)   (Stage 9)
11  Readiness Annotations               (Stage 10)
12  Downstream Integration Memo         (see below)
```

**Downstream Integration Memo.** A one-page structured note naming:
  - which downstream skills are recommended given this artifact's constructs
  - which CSO objects each skill should consume first
  - which gaps (from Stage 8) must be resolved before a specific downstream
    skill can operate reliably
  - any framing warnings (e.g., "this artifact makes Rung 2 causal claims
    using Rung 1 evidence; causal-inference-full-stack should be run before
    accepting the primary claim")

---

## Downstream Integration

Preferred workflow:

```
Raw Artifact
    ↓
unified-reasoner
    ↓
semantic-compilation-full-stack
    ↓
Canonical Semantic Ontology (CSO)
    ↓
causal-inference-full-stack         ← CSO is the preferred input
    ↓
Canonical Formal Causal Ontology
    ↓
[reporting, publication, visualization skills]
```

The CSO is the preferred input to `causal-inference-full-stack`. If
unavailable, that skill may fall back to raw document parsing — but the
fallback trades reproducibility and semantic completeness for speed. Declare
the fallback in any output that uses it.

---

## Construct quick reference (93, topological)

| # | Construct | Stage |
|---|---|---|
| 001 | Document Type | 0 |
| 002 | Discipline and Domain | 0 |
| 003 | Intended Audience | 0 |
| 004 | Abstraction Level | 0 |
| 005 | Research Paradigm | 0 |
| 006 | Epistemology | 0 |
| 007 | Ontology | 0 |
| 008 | Scope | 0 |
| 009 | Core Assumptions | 0 |
| 010 | Framing Lock | 0 |
| 011 | World Model | 1 |
| 012 | Setting | 1 |
| 013 | Actors | 1 |
| 014 | Stakeholders | 1 |
| 015 | Protagonist | 1 |
| 016 | Antagonist | 1 |
| 017 | Beneficiaries | 1 |
| 018 | Motivations, Tensions, Conflicts | 1 |
| 019 | Incentives and Constraints | 1 |
| 020 | Opportunities | 1 |
| 021 | Explicit Problems | 1 |
| 022 | Implicit Problems | 1 |
| 023 | Hidden Problems | 1 |
| 024 | Research Gap | 1 |
| 025 | Hypotheses and Thesis | 1 |
| 026 | Arguments and Evidence | 1 |
| 027 | Counterarguments | 1 |
| 028 | Transitions | 1 |
| 029 | Narrative Arc | 1 |
| 030 | Future Narrative | 1 |
| 031 | Research Paradigm (method layer) | 2 |
| 032 | Epistemological Commitments | 2 |
| 033 | Ontological Commitments (method layer) | 2 |
| 034 | Methodology | 2 |
| 035 | Reasoning Patterns | 2 |
| 036 | Units of Analysis | 2 |
| 037 | Variables | 2 |
| 038 | Measurement | 2 |
| 039 | Identification Strategy | 2 |
| 040 | Validation Strategy | 2 |
| 041 | Abstraction Ladder (method) | 2 |
| 042 | Failure Modes | 2 |
| 043 | Optimization Targets | 2 |
| 044 | Institutional Assumptions | 2 |
| 045 | Data Sources | 2 |
| 046 | Estimands | 2 |
| 047 | Sample | 2 |
| 048 | Analytical Pipeline | 2 |
| 049 | Implicit Comparators | 2 |
| 050 | Missing Methods | 2 |
| 051 | Nodes | 3 |
| 052 | Edges and Edge Types | 3 |
| 053 | Temporal Ordering | 3 |
| 054 | Goal, Conflict, Resolution Chains | 3 |
| 055 | Narrative Graph Integrity Check | 3 |
| 056 | Method Dependency Nodes | 4 |
| 057 | Evidence Pipeline | 4 |
| 058 | Measurement Pipeline | 4 |
| 059 | Reasoning Pipeline | 4 |
| 060 | Validation Pipeline | 4 |
| 061 | Entities | 5 |
| 062 | Events and Processes | 5 |
| 063 | Mechanisms | 5 |
| 064 | Relationships | 5 |
| 065 | Institutions and Governance Structures | 5 |
| 066 | Theories, Frameworks, and Models | 5 |
| 067 | Normative Claims | 5 |
| 068 | Causal Claims | 5 |
| 069 | Measurement Assumptions | 5 |
| 070 | Alias Resolution | 6 |
| 071 | Synonym Merging | 6 |
| 072 | Abstraction-Level Separation | 6 |
| 073 | Terminological Drift | 6 |
| 074 | Normalization Registry | 6 |
| 075 | Duplicate Node Detection | 7 |
| 076 | Duplicate Relationship Detection | 7 |
| 077 | Duplicate Mechanism Detection | 7 |
| 078 | Deduplication Log | 7 |
| 079 | Missing Parents | 8 |
| 080 | Missing Children | 8 |
| 081 | Missing Mediators, Moderators, Confounders | 8 |
| 082 | Missing Latent Variables and Feedback Loops | 8 |
| 083 | Ontology Gap Report | 8 |
| 084 | CSO Object Schema | 9 |
| 085 | SCM-ready | 10 |
| 086 | DAG-ready | 10 |
| 087 | ADMG-ready | 10 |
| 088 | Counterfactual-ready | 10 |
| 089 | Transportability-ready | 10 |
| 090 | Identification-ready | 10 |
| 091 | Intervention-ready | 10 |
| 092 | Mediation-ready | 10 |
| 093 | Sensitivity-ready | 10 |

---

## Anti-patterns

| Anti-pattern | Correction |
|---|---|
| Summarizing instead of compiling | The CSO is not a summary — it is a semantic IR. Recover structure, do not compress it. |
| Skipping Stage 0 and beginning extraction | Framing determines all downstream parsing. Run Stage 0 to lock before Stage 1. |
| Leaving Explicitness untagged | Every construct must carry its explicitness class. Untagged constructs are transmission errors. |
| Conflating implicit with inferred | Implicit: recoverable from the text without outside knowledge. Inferred: requires a reasoning step beyond the text. Extrapolated: requires outside knowledge. Hidden: would be suppressed by the authors if surfaced. These are distinct epistemic classes. |
| Treating normalization as renaming | Normalization is semantic merge. Two names for the same concept must produce one canonical construct ID, not two renamed IDs. |
| Declaring a construct absent without searching | Stage 8 requires an active search for each gap type, not a passive declaration. |
| Populating the CSO object without Method Source | Every CSO object traces to either a Story Box, a Method Box, or both. A CSO object with no provenance is an invention. |
| Delivering the CSO without the Downstream Integration Memo | The memo is mandatory. It is what makes the CSO actionable for the next skill in the pipeline. |
| Running causal-inference-full-stack on a raw document when this skill is available | Always compile first; downstream identification quality degrades without a normalized CSO. |
| Declaring Formalization Readiness "high" without a readiness annotation | Readiness annotations (Stage 10) are the evidence for Formalization Readiness. Do not populate the CSO field before Stage 10 runs. |

---

## Engagement markers

When this skill is running, these are visible in the output: the Artifact
Profile stated before extraction begins; Story Boxes and Method Boxes numbered
and tagged with explicitness; the Narrative Graph described structurally (nodes,
edges, chains); the Method Graph traced to data sources; the Normalization
Registry showing merges; the Deduplication Log showing provenance; the Gap
Report with downstream risk annotations; CSO objects conforming to the 15-field
schema; Readiness Annotations on every construct; and the Downstream Integration
Memo closing the export package. If none of these are visible, the skill is not
engaged — return to Stage 0.

---

## Non-goals

Not a summarizer, not a question-answering system, and not a domain reasoner.
It produces semantic intermediate representations; it does not interpret them
for any specific downstream purpose. It does not certify causal claims, legal
interpretations, or policy recommendations — those are the jobs of the skills
that consume its CSO output. It does not replace reading the source artifact;
it structures what the source artifact contains so that downstream reasoning
is faster, more complete, and more reproducible.
