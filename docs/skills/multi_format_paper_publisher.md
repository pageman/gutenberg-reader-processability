---
name: multi-format-paper-publisher
description: |
  Generate a research paper or technical document simultaneously in ALL of the
  following formats from a single source: HTML (styled, MathJax), Markdown (.md),
  Plain Text (.txt), Word Document (.docx), PDF (via LaTeX/pdflatex), and LaTeX
  (.tex). Use this skill whenever the user asks to "publish a paper in all formats",
  "generate the paper in every format", "produce .tex .pdf .docx .md .txt .html",
  or any variant of "multi-format document generation". ALSO trigger when the user
  says things like "I want to share this paper", "export this to all formats",
  "make this downloadable in all formats", or "turn this into a proper publication".
  The skill handles the full pipeline: content → LaTeX (master) → PDF → Pandoc
  conversions → HTML styling → docx node.js → all files in /mnt/user-data/outputs/.
  ALWAYS use this skill before attempting to write format-specific code from scratch.
  The skill has been validated end-to-end in production (July 2026 session).
---

# Multi-Format Paper Publisher

**Purpose:** Transform any research paper content (from conversation, LaTeX draft,
Markdown prose, or prior Claude output) into six publication-ready formats
simultaneously: `.tex`, `.pdf`, `.md`, `.txt`, `.html`, `.docx`.

**Validation status:** End-to-end verified July 16, 2026 on a 16-page mathematics
paper with LaTeX math, tables, code listings, theorem environments, and bibliography.

---

## PHASE 0 — PRE-FLIGHT (always run first)

```bash
# Check the full toolchain before writing any content
which pdflatex xelatex pandoc node 2>/dev/null
node -e "require('docx'); console.log('docx ok')" 2>/dev/null
kpsewhich tcolorbox.sty booktabs.sty longtable.sty listings.sty \
          xcolor.sty hyperref.sty fancyhdr.sty enumitem.sty \
          caption.sty float.sty mathtools.sty parskip.sty \
          mdframed.sty titlesec.sty setspace.sty abstract.sty 2>/dev/null
```

**Critical packages that may be MISSING even in standard TeX installs:**
- `lmodern` — OFTEN MISSING. Remove `\usepackage{lmodern}` if kpsewhich fails.
- `microtype` with font expansion — use `[protrusion=false,expansion=false]` option.
- `framecolor` in lstlisting — use `rulecolor=\color{...}` instead.

If `pdflatex` is absent, fall back to `pandoc --pdf-engine=xelatex` or
`pandoc --pdf-engine=lualatex`.

If `node`/`docx` is absent for .docx, use `pandoc --to docx` as fallback.

---

## PHASE 1 — CONTENT EXTRACTION

Extract the paper content from wherever it lives in context:

**If the paper is already in the conversation as prose/sections:**
→ Build the `.tex` directly (most reliable path for math-heavy papers).

**If the paper exists as a prior HTML artifact:**
→ Use pandoc to convert: `pandoc prior.html --to latex -o draft.tex` then refine.

**If the paper is a Markdown draft:**
→ Convert: `pandoc draft.md --to latex -o draft.tex` then add LaTeX preamble.

**Key content inventory before writing:**
- [ ] Title, authors, affiliations, date
- [ ] Abstract
- [ ] Sections and subsections (list them)
- [ ] Mathematical notation (which packages needed: amsmath, amssymb, mathtools?)
- [ ] Tables (longtable for multi-page; booktabs for publication quality)
- [ ] Code listings (lstlisting with pythonstyle or textstyle)
- [ ] Theorem environments (tcolorbox-based or amsthm)
- [ ] Bibliography (inline `thebibliography` or `.bib` file)
- [ ] Appendix with code?

---

## PHASE 2 — LATEX SOURCE (the master format)

Write to `/home/claude/paper_build/paper.tex`. This is the authoritative source.
All other formats derive from it. Never write other formats first.

### Minimal working preamble (tested and validated):

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
% NOTE: do NOT include \usepackage{lmodern} — often missing
\usepackage[protrusion=false,expansion=false]{microtype}  % safe version
\usepackage[margin=2.5cm]{geometry}
\usepackage{amsmath,amssymb,amsthm,mathtools}
\usepackage{booktabs,longtable,array,float,caption}
\usepackage{enumitem,parskip}
\usepackage{listings,xcolor}
\usepackage{hyperref,fancyhdr,titlesec}
\usepackage{tcolorbox}
\tcbuselibrary{theorems,skins,breakable}
```

### lstlisting color fix (CRITICAL — framecolor doesn't exist):
```latex
% WRONG:  frame=single, framecolor=blue
% RIGHT:  frame=single, rulecolor=\color{blue}
\lstdefinestyle{mycode}{
  frame=single,
  rulecolor=\color{accent!30},  % use rulecolor, NOT framecolor
  ...
}
```

### Theorem environments (tcolorbox-based, publication quality):
```latex
\newtcbtheorem[number within=section]{theorem}{Theorem}{
  colback=theorembg,colframe=accent,fonttitle=\bfseries,
  breakable,sharp corners,boxrule=0.8pt,
  attach boxed title to top left={yshift=-2mm,xshift=4mm},
  boxed title style={colback=accent,sharp corners}
}{thm}
% Repeat for lemma, corollary, definition
```

### LaTeX compilation sequence:
```bash
mkdir -p /home/claude/paper_build
cd /home/claude/paper_build

# First pass (generates .aux, .toc)
pdflatex -interaction=nonstopmode paper.tex > /tmp/latex_run1.log 2>&1

# Check for fatal errors before continuing
grep "^!" /tmp/latex_run1.log | head -5

# Second pass (resolves cross-references)
pdflatex -interaction=nonstopmode paper.tex > /tmp/latex_run2.log 2>&1

# Third pass (finalizes TOC page numbers)
pdflatex -interaction=nonstopmode paper.tex > /dev/null 2>&1

# Verify output
pdfinfo paper.pdf | grep -E "Pages|Title|Author|File size"
```

**If pdflatex fails with font expansion error:**
```bash
sed -i 's/\\usepackage{microtype}/\\usepackage[protrusion=false,expansion=false]{microtype}/' paper.tex
```

**If pdflatex fails with "lmodern not found":**
```bash
sed -i 's/\\usepackage{lmodern}/% lmodern removed — not installed/' paper.tex
```

---

## PHASE 3 — MARKDOWN (.md)

```bash
pandoc /home/claude/paper_build/paper.tex \
  --from latex \
  --to markdown \
  --standalone \
  --wrap=none \
  --output /mnt/user-data/outputs/paper.md

# Verify
wc -l /mnt/user-data/outputs/paper.md
head -20 /mnt/user-data/outputs/paper.md
```

**Expected warnings:** `Could not convert TeX math \begin{aligned}...` — these are
expected for aligned environments; they render as raw LaTeX in the MD, which is
acceptable for GitHub-flavored Markdown with MathJax renderers.

---

## PHASE 4 — PLAIN TEXT (.txt)

```bash
pandoc /mnt/user-data/outputs/paper.md \
  --from markdown \
  --to plain \
  --wrap=auto \
  --columns=80 \
  --output /mnt/user-data/outputs/paper.txt

# Verify readability
head -40 /mnt/user-data/outputs/paper.txt
wc -l /mnt/user-data/outputs/paper.txt
```

Math symbols render as Unicode approximations (∑, ∫, ≠, ℤ) — acceptable for
plain text distribution.

---

## PHASE 5 — HTML (styled, with MathJax)

Two-step process: pandoc generates structure, Python injects CSS + CDN MathJax.

```bash
# Step 5a: pandoc conversion
pandoc /home/claude/paper_build/paper.tex \
  --from latex \
  --to html5 \
  --standalone \
  --mathjax \
  --toc \
  --toc-depth=3 \
  --output /tmp/paper_raw.html
```

```python
# Step 5b: inject styling and fix MathJax to CDN
with open('/tmp/paper_raw.html', 'r') as f:
    html = f.read()

# Fix: pandoc may link to local MathJax which doesn't exist in browser
# Replace local MathJax with CDN
html = html.replace(
    # whatever local script tags pandoc generates
    '<script src="/usr/share/javascript/mathjax/MathJax.js"\n  type="text/javascript"></script>',
    '''<script>
  MathJax = {tex: {inlineMath: [['$','$'],['\\\\(','\\\\)']]}, svg:{fontCache:'global'}};
  </script>
  <script id="MathJax-script" async
    src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>'''
)
# Also remove polyfill.io which may be blocked
html = html.replace(
    '<script src="https://polyfill.io/v3/polyfill.min.js?features=es6"></script>\n  ',
    ''
)

# Inject CSS before </head>
CSS = """<style>
  body { font-family: Georgia, serif; max-width: 860px; margin: 0 auto;
         padding: 2rem 2.5rem 4rem; background: #f8f6f1; line-height: 1.7; }
  h1,h2,h3 { font-family: 'Helvetica Neue', Arial, sans-serif; color: #1a3a5c; }
  h1 { font-size: 1.4rem; border-left: 4px solid #1a3a5c; padding-left: 0.7rem; }
  h2 { font-size: 1.15rem; border-left: 2px solid #2a5a8c; padding-left: 0.6rem; }
  #TOC { background: #eef2f7; border: 1px solid #d1cec7; border-radius: 4px;
         padding: 1.2rem 1.5rem; margin: 1.5rem 0 2.5rem; font-size: 0.9rem; }
  code { background: #e8e6e0; padding: 1px 5px; border-radius: 3px; font-size: 0.87em; }
  pre { background: #1e2433; color: #c9d1d9; padding: 1.2rem; border-radius: 6px;
        overflow-x: auto; font-size: 0.8rem; }
  pre code { background: none; color: inherit; }
  table { border-collapse: collapse; width: 100%; font-size: 0.9rem; }
  th { background: #1a3a5c; color: white; padding: 7px 12px; }
  td { padding: 6px 12px; border-bottom: 1px solid #d1cec7; }
  tr:nth-child(even) td { background: #f0ede7; }
</style>"""

html = html.replace('</head>', CSS + '\n</head>', 1)

with open('/mnt/user-data/outputs/paper.html', 'w') as f:
    f.write(html)
```

---

## PHASE 6 — WORD DOCUMENT (.docx)

Two options, in order of preference:

### Option A: docx npm package (node.js) — better for math-heavy papers

See `references/docx_template.js` for the full boilerplate. The key pattern:
```javascript
const { Document, Paragraph, TextRun, HeadingLevel, ... } = require('docx');
// Build sections[] array with Paragraph objects
// Use run(text, {italics: true}) for math (LaTeX won't render in Word)
// Use codePara(text) with Courier New for code blocks
// Use Table + TableRow + TableCell for tables
const doc = new Document({ sections: [{ children: sections }] });
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync('/mnt/user-data/outputs/paper.docx', buf);
});
```

**DOCX gotchas (from skill docx/SKILL.md):**
- Never use `\n` in TextRun — use separate Paragraph elements
- PageBreak must be inside a Paragraph
- Tables need `columnWidths` on table AND `width` on every cell, both DXA
- Table shading: use `ShadingType.CLEAR`, never `SOLID`
- For math: render as italic text or use `math(text)` helper — no LaTeX in Word

### Option B: pandoc fallback (simpler, less control)
```bash
pandoc /home/claude/paper_build/paper.tex \
  --from latex \
  --to docx \
  --output /mnt/user-data/outputs/paper.docx
```

---

## PHASE 7 — COPY TEX AND PDF TO OUTPUTS

```bash
cp /home/claude/paper_build/paper.tex /mnt/user-data/outputs/paper.tex
cp /home/claude/paper_build/paper.pdf /mnt/user-data/outputs/paper.pdf
```

---

## PHASE 8 — VERIFY ALL OUTPUTS

```bash
echo "=== OUTPUT MANIFEST ==="
for f in /mnt/user-data/outputs/paper.*; do
  ext="${f##*.}"
  size=$(wc -c < "$f")
  lines=$(wc -l < "$f")
  printf "  .%-6s %8d bytes  %5d lines\n" "$ext" "$size" "$lines"
done

# Sanity check PDF
pdfinfo /mnt/user-data/outputs/paper.pdf | grep -E "Pages:|Title:"

# Sanity check HTML has MathJax CDN
grep -c "cdn.jsdelivr.net" /mnt/user-data/outputs/paper.html
```

**Expected output sizes (16-page math paper, approximate):**
```
.tex     ~50-60 KB    ~1200 lines
.pdf    ~350-450 KB   binary
.md      ~40-50 KB    ~600 lines
.txt     ~35-45 KB    ~800 lines
.html    ~70-90 KB   ~1500 lines
.docx    ~30-50 KB   binary
```

---

## FAILURE MODES AND FIXES

| Symptom | Cause | Fix |
|---------|-------|-----|
| `lmodern.sty not found` | Package not installed | Remove `\usepackage{lmodern}` |
| `font expansion: only possible with scalable` | microtype default | Add `[protrusion=false,expansion=false]` |
| `framecolor undefined` | lstlisting key error | Replace `framecolor=X` with `rulecolor=\color{X}` |
| PDF missing, .aux exists | LaTeX error in run 1 | Check `grep "^!" /tmp/latex_run1.log` |
| HTML math not rendering | Local MathJax path | Replace with CDN script (Phase 5 step 5b) |
| docx missing content | `\n` in TextRun | Use separate Paragraph objects |
| MD has `[alg:ref]` artifacts | pandoc label refs | Post-process with `sed 's/\[.*{reference.*}\]//g'` |

---

## THE GENERATION SEQUENCE (internalized)

```
PAPER CONTENT
     │
     ▼
[1] paper.tex  ──────────────────────────────────────────────┐
     │                                                        │
     ├─[pdflatex ×3]──────────────────────► paper.pdf        │
     │                                                        │
     ├─[pandoc --to markdown]─────────────► paper.md         │
     │        │                                               │
     │        └─[pandoc --to plain]──────► paper.txt         │
     │                                                        │
     ├─[pandoc --to html5 --mathjax]──────► paper_raw.html   │
     │        │                                               │
     │        └─[python: inject CSS/CDN]──► paper.html       │
     │                                                        │
     └─[node paper.js (docx npm)]─────────► paper.docx       │
                                                              │
     [copy]──────────────────────────────► paper.tex  ◄──────┘
```

---

## WHEN MATH IS INVOLVED

For papers with substantial LaTeX math:
- **Do NOT** try to render math in `.docx` via Word's equation editor — use
  italic text approximations (e.g., `λ⁴ = 1` as styled text)
- **DO** use MathJax CDN in HTML for full rendering
- **DO** use LaTeX in `.tex` and `.pdf` for professional quality
- **DO** accept that `.txt` will have Unicode approximations (ℤ, ≠, →)
- **DO** verify `.md` math via `grep "\$" paper.md | wc -l` — should be nonzero

---

## REFERENCES

See `references/docx_template.js` for the complete node.js docx template.
See `references/latex_preamble.tex` for the validated LaTeX preamble.
See `references/css_inject.py` for the HTML CSS injection script.

---

## TRIGGERING THIS SKILL

Trigger phrases (use this skill on ANY of these):
- "generate the paper in all formats"
- "produce .tex .pdf .docx .md .txt .html"  
- "multi-format publication"
- "export this paper / document to all formats"
- "I need a downloadable version of this paper"
- "turn this into a proper publication"
- "publish this in every format"
- "[any paper/document request] + 'and also the LaTeX'"
- "add a PDF version"
- "give me the Word doc AND the PDF"

Do NOT trigger for:
- Single-format requests ("just give me a PDF")
- Non-paper content (spreadsheets, slideshows)
- When the user explicitly names only one or two formats
