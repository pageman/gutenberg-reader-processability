---
name: asd-ste100-converter
description: |
  Transform any document into ASD-STE100 Simplified Technical English (STE) compliance
  using a 5-pass pipeline: vocabulary enforcement, sentence structure, procedural rules,
  descriptive rules, and global consistency verification. Embeds a Tier 1 high-frequency
  AWL digest for immediate use; loads full AWL.md from references/ for exhaustive
  compliance. Use whenever a user says "convert to STE," "ASD-STE100," "Simplified
  Technical English," "controlled language rewrite," "make this STE-compliant," "reduce
  translation cost," or uploads a technical document and asks for plain, unambiguous
  language. Also trigger when a document must meet aerospace/defence documentation
  standards, when technical writers ask to "simplify" or "clarify" instructions, or when
  the user explicitly invokes this skill by name. Composes naturally with
  semantic-compilation-full-stack (compile first → then STE-convert) and
  multi-format-paper-publisher (STE-convert first → then publish in all formats).
---

# ASD-STE100 Converter

Transform any document into Simplified Technical English. Five sequential passes. Verified output.

---

## Off-ramp (read first)

Do NOT use this skill for:
- Creative writing, fiction, or poetry
- Content that must preserve original voice (legal affidavits, verbatim testimony)
- Mathematical notation, formulas, or code blocks (apply rules only to surrounding prose)
- Documents where paraphrasing would change legal or contractual meaning — flag for human review instead

---

## Composition note

- **With semantic-compilation-full-stack:** Run semantic compilation first to extract the Technical Name Registry and concept map, then feed that registry into Step 0 of this skill.
- **With multi-format-paper-publisher:** Run this skill first to produce an STE-compliant master document, then publish in all formats.
- **With unified-reasoner:** This skill IS a unified-reasoner application. All 5 passes follow frame → plan → execute → verify discipline.

---

## Step 0 — Document Intake and Classification

**Run before any pass.**

### 0.1 — Load companion files

```
view /mnt/skills/user/asd-ste100-converter/references/AWL.md
view /mnt/skills/user/asd-ste100-converter/references/NOT-PERMITTED.md
```

Load both files into working context before proceeding. If the files are unavailable (e.g., skill run outside its installed directory), operate on Tier 1 digest only and note the limitation in the output.

### 0.2 — Build Technical Name Registry

Scan the document and list all domain-specific technical names:
- Proper nouns and capitalized technical terms (e.g., FADEC, ATA Chapter, ISO 9001)
- System names, component names, product names
- Standard/regulation names

For each: tag as `TECHNICAL NAME — PRESERVE` or `COMMON WORD — AWL-REPLACE`.

Format: `{term} → [PRESERVE | REPLACE with {AWL equivalent}]`

### 0.3 — Build Abbreviation Registry

List all abbreviations/acronyms. Record the location of first use. Mark safety sections as NO-ABBREV zones.

### 0.4 — Classify every section

Tag each section as:
- `[PROC]` — procedures, instructions, tasks (applies strict 20-word limit + procedural rules)
- `[DESC]` — descriptive, explanatory, background (applies 25-word limit + descriptive rules)
- `[SAFE]` — safety notices: WARNING, CAUTION, NOTE (applies SA rules)
- `[REF]` — tables, appendices, reference data (AWL + number rules; minimal restructuring)
- `[TITLE]` — headings (AWL compliance; no jargon; concise)

**Detection signals for [PROC]:** numbered steps, imperative sentences, action verbs at sentence start, headings with "How to / Steps / Procedure / Task / Install / Configure."

**Detection signals for [DESC]:** third-person sentences, present-tense explanations, abstract/background/theory sections, citations, passive voice.

---

## TIER 1 — Embedded High-Frequency AWL Digest

*The 80 words that account for ~90% of real AWL violations in technical and academic prose. Check this before loading the full AWL.md for edge cases.*

### Tier 1A — Critical Prohibited Words (replace immediately)

| Prohibited | Replace With |
|-----------|-------------|
| shall | must |
| utilize / utilization | use |
| ensure | make sure |
| verify | check / make sure |
| confirm | check / make sure |
| implement / implementation | do / put in / make |
| facilitate | help |
| leverage (non-mechanical) | use |
| approximately | about |
| adequate | enough |
| sufficient | enough |
| obtain | get |
| procure | get |
| assist / assistance | help |
| identify | find |
| locate | find |
| inspect | check / look at |
| perform | do |
| initiate / commence | start |
| terminate | stop / end |
| proceed | go / continue |
| maintain | keep |
| retain | keep |
| modify | change |
| monitor | check / look at |
| provide | give / supply |
| notify | tell / inform |
| transport | carry / move |
| prior to | before |
| subsequent / subsequently | next / after that |
| however | but |
| furthermore / additionally | also / and |
| therefore / thus / hence | so |
| significant | important / large [be specific] |
| appropriate | correct / right / needed |

### Tier 1B — Critical POS-Locked Words (verify part of speech)

| Word | Approved POS | Approved Meaning | Common POS Violation |
|------|-------------|-----------------|---------------------|
| CHECK | verb only | To examine | Used as noun: "do a check" → restructure |
| CLOSE | verb only | To shut | Used as adj: "a close fit" → restructure |
| COMPLETE | verb only | To finish | Used as adj: "complete system" → "the whole system" |
| FOLLOW | verb only | To go after; to obey | Used as noun: "follow-up" → "next step" |
| USE | verb only | To operate or employ | Used as noun: "the use of" → restructure |
| INSTALL | verb | To put in position for use | — |
| REMOVE | verb | To take away | — |
| CONNECT | verb | To join | — |
| CONTROL | verb or noun | To manage; a device | Both approved — verify intended POS |
| INPUT | noun only | Data entered; something put in | Do not use as verb |
| OUTPUT | noun only | Data produced; result | Do not use as verb |
| NOTE | noun only | Safety information category | Do not use as verb |
| VALUE | noun only | A number or amount | Do not use as verb |
| ACCESS | verb | To reach or open | Do not use as noun — restructure |

### Tier 1C — Critical Modal Rules

| Modal | Meaning | Wrong Equivalents |
|-------|---------|------------------|
| MUST | Requirement | shall, is required to, has to, is obligated to |
| SHOULD | Recommendation | ought to, is advised to |
| CAN | Capability | is able to, is capable of |
| MAY | Permission | is permitted to, is allowed to |

### Tier 1D — Critical Wordy Phrases (compress immediately)

| Wordy Phrase | Compress To |
|-------------|------------|
| in order to | to |
| due to the fact that | because |
| as a result of | because of |
| in the event that | if |
| at this point in time | now |
| with respect to / with regard to | about / for |
| for the purpose of | to |
| a number of / several / various / numerous | [exact number] |
| in spite of the fact that | although |
| provided that | if |

---

## Pass 1 — Vocabulary Compliance (AWL Enforcement)

**Input:** Classified document + Technical Name Registry + Abbreviation Registry
**Output:** AWL-compliant draft with inline annotations
**Scope:** Every content word (noun, verb, adjective, adverb)

### Protocol

**For each content word, in this order:**

1. Is it in the Technical Name Registry → PRESERVE as-is
2. Is it in Tier 1A (prohibited)? → REPLACE immediately per table
3. Is it in Tier 1B (POS-locked)? → CHECK part of speech; fix if wrong
4. Is it in the full AWL.md (loaded in Step 0)? → If yes, confirm POS and meaning; if no, it is Non-AWL → paraphrase using AWL words
5. Is it a function word (article, preposition, approved conjunction)? → SKIP

**For multi-word phrases:**
- Scan for Tier 1D wordy phrases → compress
- Scan for NOT-PERMITTED.md Part 2 structural patterns → flag for Pass 2

**Annotation format (Mode A — annotated output):**
```
[AWL-REPLACE: "utilize" → "use"]
[AWL-POS: "CLOSE" used as adj → restructure]
[PROHIBITED: "shall" → "must"]
[WORDY: "in order to" → "to"]
[PRESERVE: "FADEC" = Technical Name]
[NON-AWL: "optimize" → "make [parameter] as [adj] as possible"]
```

### Pass 1 Acceptance Test

- [ ] Zero Non-AWL words (except Technical Names and first-use abbreviations)
- [ ] Zero words from Tier 1A / NOT-PERMITTED Part 1
- [ ] Zero POS-violations (every AWL word used in its approved part of speech)
- [ ] All Tier 1D wordy phrases compressed
- [ ] All Technical Names preserved exactly
- [ ] All abbreviations: first use spelled out; no abbreviations in [SAFE] sections

---

## Pass 2 — Sentence Structure Rules

**Input:** Pass 1 output
**Output:** Structurally compliant draft
**Note:** New words introduced during restructuring must be AWL-checked inline

### Protocol

**2.1 — Sentence length enforcement**
Count every word. Apply limits:
- `[PROC]` sections: maximum **20 words** per sentence
- `[DESC]` sections: maximum **25 words** per sentence
- Over limit: split at first conjunction, relative clause, or participial phrase
- After split: AWL-check any new connector words

**2.2 — Active voice enforcement (Rule V7)**
Detect `[be verb] + [past participle]`:
- Agent known and relevant → convert to active: "The technician opens the valve."
- Agent unknown or irrelevant → passive permitted; document exception

**2.3 — Eliminate "It is…" / "There is/are…" openers (Rule S10)**
See NOT-PERMITTED.md Patterns P1 and P2 for restructuring templates.

**2.4 — Eliminate double negatives (Rule S8)**
See NOT-PERMITTED.md Pattern P5.

**2.5 — Eliminate ambiguous pronouns (Rules S12, S13)**
For every pronoun (it, they, this, that, these, those, which): confirm antecedent is unambiguous in the current or immediately preceding sentence. If ambiguous → replace with noun.
"This is important" → always: "This [noun] is important."

**2.6 — Eliminate dangling modifiers (Rule S11)**
Participial phrases at sentence start must modify the subject.
"Having checked the valve, the system is ready." → "After you check the valve, the system is ready."

**2.7 — Parallel structure in lists (Rule S9)**
All list items must use the same grammatical form.
Procedure lists: all imperative verbs. Noun lists: all nouns.

**2.8 — Topic-first restructuring (Rule S4)**
The topic of the sentence must appear at the start. Restructure if an introductory clause buries the topic.

### Pass 2 Acceptance Test

- [ ] All sentences counted; all within word limits
- [ ] All verifiable passives converted to active (or documented exceptions)
- [ ] Zero "It is…" / "There is/are…" openers (or documented exceptions)
- [ ] Zero double negatives
- [ ] Zero ambiguous pronouns
- [ ] Zero dangling modifiers
- [ ] Parallel structure in all lists

---

## Pass 3 — Procedural Writing Rules

**Input:** Pass 2 output — [PROC] sections only
**Output:** Procedure-compliant draft
**Skip this pass if document has no [PROC] sections.**

### Protocol

**3.1 — Imperative mood (Rules PR1, V2)**
Every step must begin with a base-form verb (imperative).
"The technician should open…" → "Open…"
"It is necessary to remove…" → "Remove…"
"You need to check…" → "Check…"

**3.2 — One action per step (Rules S2, PR1)**
Steps joined by "and" → split into two numbered steps.
Exception: genuinely simultaneous inseparable actions ("Press and hold the button").

**3.3 — Condition before action (Rule PR2)**
"Do X if Y" → "If Y, do X."
"Remove panel only when power is off." → "When power is off, remove the panel."

**3.4 — Result statements (Rule PR3)**
After each action: if the result is not obvious, add a result statement.
"Turn the handle clockwise. The valve closes."

**3.5 — Safety notice placement (Rules PR4, PR5, PR6)**
WARNING / CAUTION / NOTE must appear *before* the step they apply to.
If found after → move before.
Correct classification:
- NOTE = information only
- CAUTION = risk of equipment damage
- WARNING = risk of personal injury
WARNING/CAUTION text must NOT contain the procedural step itself.

**3.6 — "Make sure" for verification only (Rule PR7)**
"Make sure" → permitted ONLY for verification steps, not actions.
"Make sure you install the gasket." → "Install the gasket." [action]
"Make sure the gasket is correctly installed." [verification — permitted]

**3.7 — Negative instructions use "Do not" (Rule PR8)**
"Never remove the panel while power is on." → "Do not remove the panel while power is on."
"Avoid contact with…" → "Do not touch…"

### Pass 3 Acceptance Test

- [ ] All steps begin with imperative verb
- [ ] All steps contain exactly one action (unless genuinely inseparable)
- [ ] All conditional steps: condition before action
- [ ] All non-obvious results stated after step
- [ ] All WARNING/CAUTION/NOTE placed before applicable step
- [ ] All safety notices correctly classified
- [ ] "Make sure" reserved for verification steps only
- [ ] "Do not" used for all negative instructions

---

## Pass 4 — Descriptive Writing Rules

**Input:** Pass 2 output — [DESC] sections only
**Output:** Descriptive-compliant draft
**Skip this pass if document has no [DESC] sections.**

### Protocol

**4.1 — Simple present tense (Rule V1)**
All verbs describing states, functions, or general facts → simple present.
"The valve controlled pressure." → "The valve controls pressure."
Exception: verbs describing specific past events, or future events.

**4.2 — Article enforcement (Rules N4, N5, N6)**
Every countable noun must have an article (a/an/the), possessive, or demonstrative.
First mention of a specific item: "a valve." Subsequent: "the valve."
Never omit articles to shorten text.

**4.3 — Noun cluster elimination (Rules N1, N2, N3)**
Noun clusters of 3+ consecutive words → restructure.
"pressure control valve maintenance schedule" → "schedule for maintenance of the pressure control valve."
Exception: registered Technical Names may contain 2–4 noun words — preserve and treat as single unit.

**4.4 — Paragraph structure (Rules P1, P2, P3)**
- One main idea per paragraph. If two ideas: split.
- First sentence = topic sentence. If not: restructure.
- Maximum 6 sentences per paragraph. If more: split.

**4.5 — List usage (Rules P4, P5, P6, P7)**
Three or more parallel items → convert to list.
Introduce with a complete sentence ending in colon.
Maximum 9 items per list; subdivide if more.
All items grammatically parallel.
Numbered for sequential; bulleted for non-sequential.

**4.6 — Tense consistency within paragraphs**
Tense must not shift within a paragraph without a temporal reason. Fix unintentional tense shifts.

### Pass 4 Acceptance Test

- [ ] All general-fact verbs in simple present (with documented exceptions)
- [ ] All countable nouns have articles
- [ ] Zero noun clusters of 3+ words (unless Technical Names)
- [ ] All paragraphs: one idea, topic sentence first, ≤6 sentences
- [ ] All series of ≥3 parallel items in list format
- [ ] Lists introduced with complete sentence ending in colon
- [ ] Tense consistent within paragraphs

---

## Pass 5 — Global Consistency and Compliance Verification

**Input:** All section outputs from Passes 1–4
**Output:** Unified document + Compliance Audit Table

### Protocol

**5.1 — Technical Name consistency**
Using Technical Name Registry: verify identical spelling in every occurrence. Standardize any variants.

**5.2 — Abbreviation consistency**
Using Abbreviation Registry: verify first-use expansion at registered location. Verify no abbreviations in [SAFE] sections.

**5.3 — Cross-reference verification**
If document has internal references ("see Section 3"): verify all references still valid after restructuring.

**5.4 — Safety notice inventory audit**
List all NOTE / CAUTION / WARNING elements. For each:
- Correct classification?
- Placed before its applicable step?
- Contains no abbreviations?
- States the consequence of ignoring it? (Rule SA3)
- Uses consistent terminology across document?

**5.5 — Number formatting (Rules T3, T4, T5)**
- Numbers ≥10: numerals
- Numbers 1–9: words (except measurements)
- All vague quantities replaced with specific quantities
- Measurement units in approved abbreviated form

**5.6 — Final sentence length spot-check**
Randomly sample 10% of sentences. Recount words. Confirm all within limits.

**5.7 — Produce Compliance Audit Table**

| Rule Category | Violations Found | Violations Corrected | Exceptions | Status |
|--------------|-----------------|---------------------|------------|--------|
| AWL Vocabulary (Tier 1+2) | — | — | — | — |
| Prohibited Words | — | — | — | — |
| POS Locking | — | — | — | — |
| Wordy Phrases | — | — | — | — |
| Sentence Length [PROC] | — | — | — | — |
| Sentence Length [DESC] | — | — | — | — |
| Active Voice | — | — | — | — |
| "It is…" / "There is…" Openers | — | — | — | — |
| Double Negatives | — | — | — | — |
| Ambiguous Pronouns | — | — | — | — |
| Dangling Modifiers | — | — | — | — |
| Procedural Imperatives | — | — | — | — |
| One Action per Step | — | — | — | — |
| Condition before Action | — | — | — | — |
| Safety Notice Placement | — | — | — | — |
| Safety Notice Classification | — | — | — | — |
| Article Usage | — | — | — | — |
| Noun Clusters | — | — | — | — |
| Paragraph Structure | — | — | — | — |
| Technical Name Consistency | — | — | — | — |
| Abbreviation Consistency | — | — | — | — |
| Number Formatting | — | — | — | — |
| **OVERALL** | **—** | **—** | **—** | **—** |

### Pass 5 Acceptance Test

- [ ] Compliance Audit Table shows PASS (or documented exception) for all categories
- [ ] Technical Name Registry fully satisfied
- [ ] Abbreviation Registry fully satisfied
- [ ] Safety notice inventory clean
- [ ] Cross-references verified
- [ ] Number formatting consistent

---

## Output Format

### Mode A — Annotated (for review and audit)

Show original sentence, then STE version, then rules applied:
```
ORIGINAL: "The utilization of the system shall be verified by the technician."
STE:      "Make sure the system operates correctly."
RULES:    W-utilize→use, Modal-shall→must, V7-passive→active, S10-restructured
```
Append Compliance Audit Table at end.

### Mode B — Clean (for production)

STE-converted document only, with Compliance Audit Table appended as final section.

**Default:** Mode B unless the user asks for "annotated," "show changes," "with markup," or "audit mode."

---

## Worked Example

**Original (academic prose):**
> "The utilization of simplified language has been shown to significantly reduce cognitive load for readers, particularly in cases where the individuals interfacing with technical documentation have varying degrees of familiarity with the subject matter, and furthermore, the implementation of controlled vocabulary systems shall facilitate the translation process by eliminating ambiguous lexical constructions that would otherwise necessitate extensive disambiguation efforts."

**Pass 1 (Vocabulary):**
- utilize → use | significantly → remove | interfacing → working with | furthermore → and | implementation → use | shall → must | facilitate → help | necessitate → need | disambiguation → clarification | eliminating → removing | lexical constructions → word choices

**Pass 2 (Sentence structure):**
- 93-word sentence → split at "particularly" and "and furthermore"
- Passive "has been shown" → active restructure
- Each resulting sentence ≤25 words

**Pass 4 (Descriptive):**
- Simple present throughout | articles added | noun clusters checked

**STE Output:**
> "The use of simplified language reduces cognitive load for readers. This is important when readers have different levels of knowledge about the subject. A controlled vocabulary also helps translators. It removes word choices that have more than one meaning."

**Compliance check:** 4 sentences | longest = 14 words | all AWL | all active | all simple present | articles present | no prohibited words ✅ PASS

---

## Anti-Patterns

| Anti-Pattern | Correction |
|---|---|
| Paraphrasing into new non-AWL words | AWL-check every word introduced in restructuring |
| Over-splitting simultaneous actions | Preserve genuinely inseparable simultaneous actions |
| Forcing active voice when agent is unknown | Document passive exception; do not fabricate agent |
| Replacing Technical Names with AWL words | Technical Names override AWL — never replace |
| Generic "plain language" without rule citations | Run all 5 passes with explicit rule checks |
| Skipping document classification (Step 0.4) | Always classify before converting — wrong rules applied to wrong section type |
| Treating "Make sure" as a general action verb | "Make sure" = verification steps only |
| Splitting paragraphs without checking topic sentence | After split, verify each new paragraph has a topic sentence |
| Declaring PASS before running spot-check (Pass 5.6) | Spot-check is required — do not skip |
| Using "never" in procedures | "Do not" only — "never" prohibited in procedural steps |

---

## Limitations

- This skill reconstructs ASD-STE100 from Issue 7/8 secondary documentation and Claude's training knowledge. For certification-grade compliance, verify against the official ASD-STE100 PDF (ASD-Europe).
- The AWL.md companion contains ~305 explicitly reconstructed entries plus function words. The full official AWL has ~900 entries; words not in AWL.md should be flagged as `[VERIFY]` rather than assumed non-AWL.
- Domain-specific Technical Names require the user to confirm their Technical Name Registry; Claude cannot independently verify specialized nomenclature.
- Mathematical notation, code, and formulas are out of scope; apply rules only to surrounding prose.
- STE conversion of highly specialized legal or contractual text should be reviewed by a subject-matter expert before use.

---

## File Manifest

```
/mnt/skills/user/asd-ste100-converter/
├── SKILL.md                          ← This file (Tier 1 embedded + pipeline)
└── references/
    ├── AWL.md                        ← Full Tier 2 AWL companion (~305+ entries)
    └── NOT-PERMITTED.md              ← Prohibited words + structural patterns
```
