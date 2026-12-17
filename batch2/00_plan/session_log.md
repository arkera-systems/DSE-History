# Batch 2 — Session Log

## 2026-12-17 · Stage A→B session

**Inputs:** 5 PDFs (cn1 China I · cn2 China II · hk1 HK socio-economic · hk2 HK political · jp Japan), 397 PDF pages total.

**Done today:**
1. **Stage A** — page-tagged raw text for all 5 PDFs (`raw/`, 73/94/47/71/112 page tags); embedded-image harvest via `pdfimages -j` (553 files initially).
2. **Cleanup passes** — pass 1 removed 104 uniform/blank fragments + 11 redundant duplicates; pass 2 removed 26 near-blank frames (content-score + visual confirmation of every borderline case). **407 images remain.**
3. **Integrity audit** (§2.3) — 407 files: **0 empty, 0 corrupt** (PIL verify on every file).
4. **Contact sheets** (§2.4) — 5 sheets, one per PDF, rebuilt AFTER cleanup so they match the live image set.
5. **`source_index.md`** (§3) — **350 curated entries** (File / Type / View-argument / Use-it-for) + full page inventory (234 image-bearing pages) + 6-rule exploit block. 14 curated rows dropped during assembly because their image was a removed artifact; the header documents this. Final verification: 407/407 files referenced, 0 broken refs, 0 orphans.

**Known honest flags:**
- `jp_*` smask-composited images may have white/black backgrounds — spot-check during indexing.
- Several late-post-war `jp` photos carry generic descriptions ("Post-war Japan — reconstruction") because the notes give no caption; the ⚠️/? marks in the index flag these.
- Elective-specific paper layout not re-verified for Batch 2 (web-checked once: Paper 1 data-based 60% / Paper 2 essays 40% is the standard DSE History structure).

**Next (in BUILD_PROCESS order):** `02_knowledge/` topic notes (00_map first, then per-book files) + blanks answer key + fact sheet → `03_practice/` → `04_technique/` → `05_recall/` → `HKDSE_Batch2_Revision.html` per DESIGN.md → structural verification.

## 2026-12-17 (later) · HTML page built

**`HKDSE_Batch2_Revision.html`** (1.31 MB, single file, offline-ready) — same design system as batch 1, built per DESIGN.md (tokens, EB Garamond/Inter, orbs, bands, cards, all breakpoints + print CSS).

Contents: 7-hour sprint plan with checkpoints · 4 marks habits (Level 2→3) · 3 timelines + 10 topic blocks (content grounded in the 5 raw texts) · 27-image source gallery with view/limits/use · 5 essay skeletons (one per book + comparison) · 12-marking MCQ quiz + 12 flashcards · pre-exam checklist.

Verification (structural only — no headless browser exists here, stated honestly per BUILD_PROCESS §1):
tag balance OK · JS passes node --check · 0 broken anchors · 27/27 images are data URIs · 10 topic blocks · 27 source cards · 12 quiz items all coherent (4 options, correct index in range, no duplicate options) · 12 flashcards · 8 sections.
Fixes applied before shipping: broken Q9 (duplicate 1889 options) repaired; resetQuiz() scrolled to nonexistent #mcq → #quiz; card count corrected 26→27.

Not yet done for batch 2: 02_knowledge/…05_recall/ markdown files (page is the fast path; .md kit can grow on request).
