# Gutenberg 1,000-Work Readability Gauntlet Protocol

## Experimental object

The gauntlet evaluates **1,000 Project Gutenberg sources and 1,000 source-linked reader-companion sets**. It does not rewrite, replace, certify, or rank the original works as literature, history, science, law, medicine, or philosophy. Each output is a bounded reading aid with a canonical source link, a historical or genre boundary, and the statement: “This guide does not replace the original text.”

## Fixed reader and task

The target reader is an adult general reader with strong basic literacy but no specialist preparation in the work’s period, domain, or language conventions. The task is to identify the work’s central purpose or story architecture, locate one high-friction passage or concept, understand what type of support is appropriate, and choose a useful next reading step.

## Artifact states

| State | Eligible works | Artifact role |
|---|---:|---|
| Original baseline | 1,000 | A source excerpt and deterministic text-feature profile. |
| AI Communication Style companion | 1,000 | A source-aware orientation emphasizing direct actor–claim framing, evidence status, and reader purpose. |
| Plain-English Expository companion | 1,000 | A source-aware explanation emphasizing definitions, transitions, concept maps, and reader route. |
| ASD-STE100 controlled-language companion | Technical/reference only | A bounded instruction, warning, or process companion. It is not a rewrite or certification of the historical source. |
| Extreme-Readability Amalgam | 1,000 | A layered Scan–Use–Verify guide that combines only the functions appropriate to the work. |

Literary fiction, poetry, drama, philosophy, theology, legal text, historical narrative, and ethnography are not eligible for a source-prose ASD-STE100 treatment. For these works, a controlled language aid would create false equivalence, conceal voice or historical context, or risk presenting archival material as current guidance. Those records will receive `N/A` rather than a controlled-language score.

## Source retrieval policy

The experiment will retrieve sources through Project Gutenberg’s documented **rsync generated-content mirror**, not through human-facing ebook pages. The 100 earlier sources will be copied from the validated local cache. The 900 additions will be fetched in a single-worker, resumable sequence with cached source records, request logging, timeout handling, and no identity spoofing, IP rotation, browser crawling, or access-control bypass. Where a generated mirror record lacks plain text but provides EPUB, the EPUB will be converted locally. Where no readable source exists in the documented mirror, the record will be marked unavailable and transparently replaced only after an official-catalog substitute is recorded.

## Comparable-unit rule

Full source texts are retained for provenance and deterministic feature extraction. Every companion state uses a 500–800-word packet with the same fields: orientation, work or argument map, high-friction pointer, essential terms, next reading step, source URL, and adaptation limit. This compares support artifacts with support artifacts; it does not pretend that a short companion is a substitute for a full original book.

## Scoring and reporting

All source and eligible companion artifacts will receive the established 100-dimension reader-processability proxy. Results will be reported by all-work comparable states, technical/reference eligibility stratum, 35 corpus families, and artifact type. The model-assisted generator must not score its own output. Scores are deterministic, feature- and structure-based proxies, not human-reader data, literary judgments, or psychometric validation.

## Scale safeguards

Each stage must be resumable and write a per-record status. Structural checks must confirm source URL, preservation language, required companion sections, word range, eligibility consistency, and score count. The final archive will contain companion artifacts and all audit data. The larger raw-source cache will be separate.

## References

[1]: https://www.gutenberg.org/help/mirroring.html "Project Gutenberg, Mirroring How-To"
[2]: https://www.gutenberg.org/ebooks/offline_catalogs.html "Project Gutenberg, Offline Catalogs and Feeds"
