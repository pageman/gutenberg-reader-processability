# Data Dictionary

## Corpus manifest: `data/corpus/gauntlet_1000_corpus.csv`

| Field | Meaning |
|---|---|
| `corpus_segment` | Corpus-construction segment or provenance label. |
| `family` | High-friction work family used for stratified coverage. |
| `title`, `author`, `gutenberg_id`, `url` | Canonical work identity and source route. |
| `language`, `subjects`, `locc`, `bookshelves` | Catalog metadata. |
| `friction_type`, `rationale` | Declared reader-friction and inclusion rationale. |
| `adaptation_limit` | Boundary for a source-preserving companion. |
| `priority`, `catalog_source`, `availability_status` | Selection, acquisition, and replacement status. |

## Core score record: `data/scores/reader_processability_scores_5272.jsonl`

Each JSONL line represents one scored core artifact. The record includes work identity (`gutenberg_id`, `title`, `family`, `ste_eligible`), `variant`, scoring `method`, aggregate score, ten `family_means`, the complete `scores` map for `R01`--`R100`, extracted `features`, and an `evidence_note`. Valid core variants are `original_excerpt`, `ai_communication`, `plain_english`, `source_critical`, `ste_companion`, and `amalgamated`.

## Companion directories

| Directory | Count | Meaning |
|---|---:|---|
| `data/companions/ai_communication/` | 1,000 | Direct AI-communication reader companions. |
| `data/companions/plain_english/` | 1,000 | Plain-English expository reader companions. |
| `data/companions/source_critical/` | 1,000 | Reader-Context and Source-Critical companions. |
| `data/companions/ste/` | 272 | Eligibility-limited technical/reference controlled-language companions. |
| `data/companions/amalgamated/` | 1,000 | Layered Scan--Use--Verify amalgams. |

## Refinement-loop records

The first set comprises two 1,000-candidate rounds; the second set comprises one 1,000-candidate round. Summaries and independent verification files report final-round acceptance rates, structural failures, accepted artifacts, parent means, and early-stop decisions. A candidate is accepted only if its declared structural conditions hold and its deterministic proxy score is strictly greater than its parent score.
