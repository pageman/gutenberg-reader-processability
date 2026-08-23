#!/usr/bin/env python3
"""Select 900 additional Project Gutenberg reader-processability candidates.

The selector uses only Project Gutenberg's offline catalog metadata. It does not
fetch individual human-facing ebook pages. It selects English-language `Text`
records, excludes the established 100-work corpus, de-duplicates candidates,
and fills 25 broad high-friction families with 36 records each.
"""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_expansion")
CATALOG = ROOT / "raw" / "pg_catalog.csv"
EXISTING = Path("/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus/gutenberg_100_candidates.csv")
OUT = ROOT / "selection"
OUT.mkdir(parents=True, exist_ok=True)

TARGET_PER_FAMILY = 36

FAMILIES: List[Dict[str, object]] = [
    {"name": "Ancient, classical, and mythic literature", "needles": ["Greek", "Roman", "Classical", "Mythology", "Latin literature", "Classical literature"], "friction": "classical allusion and translation distance", "limit": "Keep translation choices, ritual, mythic patterning, and historical distance visible; add a guide rather than a replacement."},
    {"name": "Medieval, chivalric, and early-modern literature", "needles": ["Medieval", "Middle Ages", "Chivalry", "Romances", "Knights", "Old English", "Middle English"], "friction": "archaic form and historical-world reconstruction", "limit": "Clarify social institutions and older vocabulary without flattening ritual, allegory, or oral and courtly form."},
    {"name": "Renaissance, Reformation, and religious controversy", "needles": ["Reformation", "Protestant", "Puritan", "Religious controversies", "Renaissance", "Sermons"], "friction": "doctrinal controversy and polemical reference density", "limit": "Separate historical context from endorsement and retain contested terms, citations, and sectarian positions."},
    {"name": "Political theory, governance, and civic argument", "needles": ["Political science", "Politics", "Government", "Democracy", "Citizenship", "Political ethics"], "friction": "abstract institutional reasoning and long argumentative dependency", "limit": "Map claims, premises, and institutional context without implying that historical arguments are current policy guidance."},
    {"name": "Law, jurisprudence, and constitutional materials", "needles": ["Law", "Jurisprudence", "Courts", "Constitutional", "Legal"], "friction": "technical legal vocabulary and cross-referenced authority", "limit": "Do not substitute for legal advice or controlling law; supply a non-authoritative reading route and source links."},
    {"name": "Economics, finance, commerce, and political economy", "needles": ["Economics", "Economic", "Finance", "Commerce", "Money", "Banks", "Tariff", "Political economy"], "friction": "abstract models, historical terminology, and implicit causal chains", "limit": "Preserve model assumptions, historical context, and disagreement; do not restate historical theory as modern financial advice."},
    {"name": "Social theory, reform, labor, and public welfare", "needles": ["Social", "Labor", "Slavery", "Women", "Poverty", "Social reform", "Working class"], "friction": "normative argument, historical categories, and contested social language", "limit": "Mark historical or offensive language as context without deleting it; distinguish author position from editorial explanation."},
    {"name": "Philosophy, logic, ethics, and metaphysics", "needles": ["Philosophy", "Logic", "Ethics", "Metaphysics", "Epistemology", "Psychology -- Philosophy"], "friction": "conceptual abstraction and recursively defined terms", "limit": "Define terms and argument moves, but preserve productive ambiguity, counterargument, and conceptual precision."},
    {"name": "Theology, biblical interpretation, and devotional thought", "needles": ["Theology", "Bible", "Religion", "Devotional", "Christian life", "Church history"], "friction": "scriptural allusion, doctrinal vocabulary, and interpretive layering", "limit": "Use neutral context framing and retain theological disagreement; do not convert historical doctrine into present instruction."},
    {"name": "Education, pedagogy, and institutional instruction", "needles": ["Education", "Teaching", "Schools", "Teachers", "Pedagogy", "Universities"], "friction": "theory-to-practice transitions and historically specific institutional assumptions", "limit": "Separate historical recommendations from current educational guidance and show the underlying instructional logic."},
    {"name": "Mathematics, physics, astronomy, and mechanics", "needles": ["Mathematics", "Physics", "Astronomy", "Mechanics", "Optics", "Calculus", "Geometry"], "friction": "symbolic compression, prerequisite chains, and technical notation", "limit": "Keep equations and proof structure intact; add prerequisite maps and worked-reading guidance rather than simplified claims."},
    {"name": "Chemistry, materials, and manufacturing knowledge", "needles": ["Chemistry", "Metallurgy", "Manufactures", "Glass", "Dyeing", "Materials", "Chemical"], "friction": "obsolete technical processes, specialized nouns, and procedural sequencing", "limit": "Treat historical procedures as archival material; do not present them as current laboratory or safety instructions."},
    {"name": "Engineering, architecture, transport, and construction", "needles": ["Engineering", "Architecture", "Construction", "Railroads", "Machinery", "Bridges", "Transportation"], "friction": "diagram-dependent procedures and domain-specific component systems", "limit": "Preserve diagrams and specifications; never repurpose historical procedures as current engineering instructions."},
    {"name": "Medicine, surgery, nursing, and health manuals", "needles": ["Medicine", "Surgery", "Nursing", "Diseases", "Medical", "Health"], "friction": "technical terminology, historical diagnosis, and potentially unsafe treatment claims", "limit": "Provide historical context and a safety warning; do not convert historical medical claims into current health advice."},
    {"name": "Agriculture, horticulture, cookery, and domestic science", "needles": ["Agriculture", "Horticulture", "Gardening", "Cookery", "Household", "Domestic", "Farming"], "friction": "procedural detail, historical units, and embedded social assumptions", "limit": "Explain historical units and norms; label any unsafe, obsolete, or exclusionary practice as historical context."},
    {"name": "Natural history, botany, zoology, and environmental observation", "needles": ["Natural history", "Botany", "Zoology", "Birds", "Insects", "Plants", "Animals"], "friction": "taxonomic density, obsolete classification, and specimen-description conventions", "limit": "Retain historical classification but provide current-context notes where names or frameworks have changed."},
    {"name": "Travel, exploration, and geographical description", "needles": ["Travel", "Voyages", "Geography", "Exploration", "Description and travel", "Explorers"], "friction": "place-name change, chronology, colonial perspective, and observational overload", "limit": "Add maps, timeline, and positionality notes; preserve source perspective without endorsing it."},
    {"name": "Maritime, naval, military, and strategic writing", "needles": ["Naval", "Military", "War", "Navy", "Army", "Strategy", "Sea power"], "friction": "specialized operational vocabulary and event-sequence complexity", "limit": "Retain strategic and historical detail; do not present archival methods as current operational or safety instruction."},
    {"name": "Anthropology, ethnography, folklore, and customary life", "needles": ["Folklore", "Ethnology", "Anthropology", "Manners and customs", "Legends", "Customs and practices"], "friction": "cultural distance, collector bias, and unstable historical categories", "limit": "Add positionality and terminology notes; do not normalize colonial or essentializing descriptions."},
    {"name": "Archaeology, antiquarianism, bibliography, and book history", "needles": ["Archaeology", "Antiquities", "Bibliography", "Manuscripts", "Books and reading", "Numismatics"], "friction": "reference architecture, catalog conventions, and scholarly cross-reference density", "limit": "Keep bibliographic and archival links; add a navigation map instead of discarding citation apparatus."},
    {"name": "Reference works, encyclopedias, dictionaries, and almanacs", "needles": ["Encyclopedias", "Dictionaries", "Almanacs", "Handbooks", "Compendiums", "Indexes"], "friction": "nonlinear lookup structure and outdated factual frameworks", "limit": "Preserve original entries and index logic; label historical facts and classifications as period-specific."},
    {"name": "Dense nineteenth-century realism, naturalism, and sensation fiction", "needles": ["English fiction -- 19th century", "American fiction -- 19th century", "Historical fiction", "Domestic fiction", "Realistic fiction"], "friction": "long social networks, period conventions, and syntactically dense narration", "limit": "Do not normalize dialect, voice, or irony; supply character, setting, and plot-navigation aids."},
    {"name": "Psychological, sensation, and form-demanding fiction", "needles": ["Psychological fiction", "Experimental fiction", "Stream of consciousness", "Mystery fiction", "Sensation fiction", "English fiction -- 20th century"], "friction": "nonlinearity, interiority, unstable viewpoint, and formal experimentation", "limit": "Preserve ambiguity and form; use route maps and context cards rather than simplified retellings."},
    {"name": "Drama, verse, and performance-dependent literature", "needles": ["Drama", "Plays", "Poetry", "Verse", "Tragedies", "Comedies"], "friction": "compressed language, performance cues, meter, and allusive form", "limit": "Preserve lineation, rhythm, and dramatic ambiguity; add performance and annotation layers rather than prose replacement."},
    {"name": "Etiquette, self-help, conduct, and practical life manuals", "needles": ["Conduct of life", "Etiquette", "Self-help", "Manners and customs", "Home economics", "Personal finance"], "friction": "prescriptive norms, outdated social categories, and procedural scatter", "limit": "Make historical norms explicit and do not endorse discriminatory or obsolete advice as current practice."},
]


def normalized(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = value.encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"^(the|a|an)\s+", "", value.strip())
    return re.sub(r"[^a-z0-9]+", "", value)


def work_key(title: str, author: str) -> str:
    """Collapse recurring serial labels while retaining work-level identity."""
    cleaned = unicodedata.normalize("NFKD", title or "").encode("ascii", "ignore").decode("ascii").lower()
    cleaned = re.sub(r"\b(18|19|20)\d{2}\b", "", cleaned)
    cleaned = re.sub(r"\b(volume|vol\.?|part|book)\s+[0-9ivxlcdm]+\b", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" -:;,.")
    return normalized(cleaned) + "|" + normalized(author)


def family_matches(row: Dict[str, str], family: Dict[str, object]) -> bool:
    bag = " ".join([row.get("Title", ""), row.get("Subjects", ""), row.get("LoCC", ""), row.get("Bookshelves", "")]).lower()
    return any(str(needle).lower() in bag for needle in family["needles"])


def candidate_score(row: Dict[str, str], family: Dict[str, object]) -> Tuple[int, int, int]:
    # Higher metadata density and lower Gutenberg ID favour substantial, well-described records.
    bag = " ".join([row.get("Subjects", ""), row.get("LoCC", ""), row.get("Bookshelves", "")])
    try:
        ebook_id = int(row.get("Text#", "999999"))
    except ValueError:
        ebook_id = 999999
    hits = sum(str(needle).lower() in bag.lower() for needle in family["needles"])
    return (hits, len(bag), -ebook_id)


def load_existing() -> Tuple[set[str], set[str]]:
    with EXISTING.open(newline="", encoding="utf-8") as fh:
        records = list(csv.DictReader(fh))
    return (
        {row["gutenberg_id"].strip() for row in records},
        {work_key(row.get("title", ""), row.get("author", "")) for row in records},
    )


def main() -> None:
    existing_ids, existing_work_keys = load_existing()
    rows: List[Dict[str, str]] = []
    with CATALOG.open(newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            if row.get("Type") != "Text" or row.get("Language") != "en":
                continue
            eid = row.get("Text#", "").strip()
            title = row.get("Title", "").strip()
            if not eid or not title or eid in existing_ids:
                continue
            rows.append(row)

    selected: List[Dict[str, str]] = []
    selected_ids = set(existing_ids)
    selected_work_keys = set(existing_work_keys)
    family_counts = Counter()
    family_author_counts = Counter()
    candidate_counts = {}

    family_pools: Dict[str, List[Dict[str, str]]] = {}
    for family in FAMILIES:
        name = str(family["name"])
        pool = [row for row in rows if family_matches(row, family)]
        pool.sort(key=lambda row: candidate_score(row, family), reverse=True)
        family_pools[name] = pool
        candidate_counts[name] = len(pool)

    # Fill rarer families first, protecting their quota before broad fiction categories absorb records.
    ordered_families = sorted(FAMILIES, key=lambda family: candidate_counts[str(family["name"])])
    for family in ordered_families:
        name = str(family["name"])
        for row in family_pools[name]:
            if family_counts[name] >= TARGET_PER_FAMILY:
                break
            eid = row["Text#"].strip()
            work_identity = work_key(row.get("Title", ""), row.get("Authors", ""))
            author_key = normalized(row.get("Authors", "")) or "unattributed"
            # Avoid corpus inflation by annual serials and large single-author clusters.
            if eid in selected_ids or work_identity in selected_work_keys:
                continue
            if family_author_counts[(name, author_key)] >= 4:
                continue
            selected_ids.add(eid)
            selected_work_keys.add(work_identity)
            family_counts[name] += 1
            family_author_counts[(name, author_key)] += 1
            subjects = row.get("Subjects", "").strip()
            locc = row.get("LoCC", "").strip()
            rationale = (
                f"The catalog classifies this work under {subjects or locc or 'a dense historical subject field'}. "
                f"Its likely reader friction comes from {family['friction']}; the work benefits from a source-linked orientation, glossary, and reading route."
            )
            priority = "P1" if family_counts[name] <= 20 else "P2"
            selected.append({
                "family": name,
                "title": row.get("Title", "").strip(),
                "author": row.get("Authors", "").strip() or "Unattributed in catalog",
                "gutenberg_id": eid,
                "url": f"https://www.gutenberg.org/ebooks/{eid}",
                "language": row.get("Language", "").strip(),
                "subjects": subjects,
                "locc": locc,
                "bookshelves": row.get("Bookshelves", "").strip(),
                "friction_type": str(family["friction"]),
                "rationale": rationale,
                "adaptation_limit": str(family["limit"]),
                "priority": priority,
                "catalog_source": "Project Gutenberg pg_catalog.csv",
                "availability_status": "Official catalog record Type=Text; individual file retrieval not performed in selection stage",
            })

    missing = {str(family["name"]): TARGET_PER_FAMILY - family_counts[str(family["name"])] for family in FAMILIES if family_counts[str(family["name"])] < TARGET_PER_FAMILY}
    if missing:
        raise RuntimeError(f"Could not satisfy family quotas: {missing}; candidate counts={candidate_counts}")
    if len(selected) != len(FAMILIES) * TARGET_PER_FAMILY:
        raise RuntimeError(f"Expected 900 selections, got {len(selected)}")

    selected.sort(key=lambda row: (row["family"], int(row["gutenberg_id"])))
    fieldnames = list(selected[0])
    with (OUT / "gutenberg_900_additions.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(selected)
    with (OUT / "gutenberg_900_additions.json").open("w", encoding="utf-8") as fh:
        json.dump({"records": selected, "family_counts": family_counts, "candidate_counts": candidate_counts}, fh, indent=2)
    with (OUT / "selection_summary.json").open("w", encoding="utf-8") as fh:
        json.dump({
            "catalog_rows_text_english": len(rows),
            "existing_ids_excluded": len(existing_ids),
            "selected_additions": len(selected),
            "family_counts": dict(sorted(family_counts.items())),
            "candidate_counts": dict(sorted(candidate_counts.items())),
            "duplicate_work_keys_prevented": True,
            "catalog_url": "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv",
        }, fh, indent=2)
    print(json.dumps({"selected": len(selected), "families": len(family_counts), "counts": dict(family_counts)}, indent=2))


if __name__ == "__main__":
    main()
