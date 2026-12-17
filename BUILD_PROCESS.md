# BUILD PROCESS — How this revision workspace was produced

**Purpose of this document:** a reusable playbook for turning a history-notes PDF (plus a DESIGN.md spec) into a complete revision workspace: structured .md notes, an image compilation/index, and a self-contained HTML revision page. Written 2026-12-17 from the actual run, so every step below reflects what was done and what actually worked in this environment.

---

## 0 · Inputs and outputs

### Inputs
| Input | Location | Notes |
|---|---|---|
| Handout PDF | attachment upload: `(S)2425_S4 History Major Conflicts and the Quest for Peace in the 20th centu.pdf` (20 MB, 98 pages) | Kept in the upload location; never overwritten |
| `DESIGN.md` | workspace root | **Not created by me** — dropped into the folder by the environment. Treated as an immutable design spec to obey, never as content to rewrite |
| Exam facts | HKEAA subject page (web-checked once) | Paper 1 = 60% / 2 h / all data-based / compulsory; Paper 2 = 40% / 1.5 h / 2 of 7 essays |
| Student goal | user statement | Level 1–2 now → target Level 3–4, one night |

### Outputs (final tree)
```
Harris/
├── README.md                  ← hub file: tree map, weighting logic, honest flags, start-here
├── BUILD_PROCESS.md           ← THIS FILE
├── DESIGN.md                  ← spec (input, untouched)
├── HKDSE_WWII_Revision.html   ← 1.1 MB single-file page, offline-ready
├── 00_plan/        sprint_schedule.md · progress_tracker.csv · session_log.md
├── 01_source_material/
│   ├── images/                ← 111 files, p{pdfpage}_img{n}.jpg
│   ├── contact_sheets/        ← 5 JPEGs, one per topic-range of pages
│   ├── raw/wwii_notes_raw_text.md   ← page-tagged PDF text, 98 pages
│   └── source_index.md        ← 72 curated sources + full page inventory + Paper 1 tactics
├── 02_knowledge/     00_map_of_topic.md + 01–08 topic notes + blanks_answer_key.md + fact_sheet.csv
├── 03_practice/      essay_bank.md (18 Qs) · source_drills.md · model_answers/ · my_work/
├── 04_technique/     paper_structure_and_timing.md · answer_skeletons.md · source_evaluation_frames.md
├── 05_recall/        rapid_recall_drills.md · self_test_questions.md (45 Qs) · quiz_results.md · weak_list.md
└── tools/           quiz.py · log_session.py · _thumbs.json (build artifact: 20 base64 thumbnails)
```

---

## 1 · Environment facts (check these before re-running anywhere)

Verified by probing, not assumed:

- `pdftotext` and `pdfimages` **are installed** (poppler). No Python PDF libraries (no fitz/pypdf/pdfplumber/pikepdf) — use poppler from the shell.
- `python3` + **PIL 13.0.0** available (image thumbnails, decoding checks).
- `node` available → can syntax-check JS (`node --check`).
- **No headless browser** (no chromium/firefox) → the HTML page can only be verified **structurally**, never rendered. Say this honestly in the final report instead of claiming visual verification.

---

## 2 · Stage A — PDF → raw material

### 2.1 Text extraction (page-tagged)
Dump each page separately and re-join with a page-marker convention so every fact in the workspace can be traced to a page:

```bash
# PDF = the uploaded handout, referenced by its filename in the upload folder
: > 01_source_material/raw/wwii_notes_raw_text.md
for p in $(seq 1 98); do
  echo "" >> 01_source_material/raw/wwii_notes_raw_text.md
  echo "<!-- ===== PAGE $p ===== -->" >> 01_source_material/raw/wwii_notes_raw_text.md
  pdftotext -f $p -l $p "$PDF" - >> 01_source_material/raw/wwii_notes_raw_text.md
done
```

The `<!-- ===== PAGE N ===== -->` markers are the convention used throughout this workspace: the raw file has **98 page tags, no inline image refs** (images live in `images/`, named by page — do not embed base64 in the raw text, it bloats it).

### 2.2 Image harvesting (the naming convention is the whole trick)
```bash
for p in $(seq 1 98); do
  mkdir -p /tmp/pg/$p
  pdfimages -f $p -l $p -j "$PDF" /tmp/pg/$p/img
done
# then map each per-page file to p{PAGE}_img{n}.jpg, e.g. page 34, 2nd image → p34_img2.jpg
```

**Conventions that must be documented in `source_index.md` header:**
- Filenames use the **PDF page number**, not the printed page.
- The printed page number is **one less** than the PDF page (offset introduced by cover/blank front matter). Always state which numbering an index uses — mixing them is the classic way to make every source citation wrong.

### 2.3 Integrity check (run before building anything on top)
```python
# missing/empty audit — catches zero-byte extractions and page gaps
import os, glob
files = sorted(glob.glob("01_source_material/images/*"))
empty = [f for f in files if os.path.getsize(f) < 100]
print("missing/empty:", empty or "[]", "| images:", len(files))   # → [] / 111 / all good
```
Run this at harvest time **and** after any later regeneration. Expected result this run: `missing/empty: [] images: 111`.

### 2.4 Contact sheets
One JPEG per topic-range of pages so a human can browse everything on one screen:
`01_p01-26_totalitarianism.jpg · 02_p27-43_aggression_league.jpg · 03_p44-57_agreements_disarmament.jpg · 04_p58-74_depression_appeasement.jpg · 05_p75-92_war_settlement.jpg`
(Ranges follow the topic-file boundaries in `02_knowledge/` — keep the two in sync.)

---

## 3 · Stage B — Source index (the Paper 1 weapon)

`01_source_material/source_index.md` has three sections — reuse this structure for any new set of images:

1. **Curated list** (exam-relevant only; 72 this run). Table columns, always these five:
   `File | Type | What it is | The view/argument it makes | Use it for`
   - Every **named cartoon** must record: the **symbol** (tiger = sleeping Germany, bed = unholy alliance, balloon = fragility), the **view**, the **year**, and — critically — **what it cannot prove**. Examples that worked: *p34_img2* (“One more lollipop…” = appeasement won’t satisfy Hitler, NOT proof of public opinion); *p65_img1* (Mars = Germany well prepared, NOT “Britain caused the war”).
   - This “cannot prove” column is what separates a source index from a caption list; it feeds the limitation bank directly.
2. **Full page inventory** — every PDF page → its image files, so nothing harvested is ever orphaned.
3. **“How to exploit in Paper 1”** — a 5-rule tactic block per source type (cartoon/map/chart/photo/newspaper).

**Uncertainty policy:** anything not verifiable from the notes gets a ⚠️ flag (11 blanks did this run: Italy’s “received ___ and ___” pair, Corfu 1923 vs 1924, League’s *means*, Kellogg-Briand signature count). Never silently guess; flag it for the student to check against the textbook.

**Handout corrections get logged, not buried:** Vichy is *collaborationist*, not “Free France”; the League was dissolved **1946**, not 1955. These are stated in `README.md` and the topic files.

---

## 4 · Stage C — Knowledge notes (02_knowledge/)

One file per topic (`00_map` + `01–08`), written to these invariants:

- **`00_map_of_topic.md` first.** The causal chain diagram + the 6 long-run factors table + the 2 immediate triggers + both “relative importance” approaches + the safe verdict paragraph. Every other topic file hangs off this chain. Build the map before the details, or the details end up unorganized.
- Each topic file follows the same anatomy:
  1. **Definition — “learn verbatim”** callout (totalitarianism, appeasement, collective security).
  2. **Numbered essay spine** — the list examiners reward (5 totalitarian features, 4 League weaknesses, 5 reasons for appeasement, 4 results…).
  3. **Chronology tables** with the treaty/act *broken* attached (e.g. Rhineland 1936 → Locarno; Sudetenland 1938 → Munich).
  4. **“Concept check” traps** called out explicitly — the Depression explains Germany 1933 and Japan, **NOT Italy 1922**.
  5. **Model sentence/paragraph** the student can say out loud.
  6. **Exam moves** — what the section is worth and which question it answers.
- **Link facts to constituencies**, never bare facts: “hyperinflation → middle-class savers → Nazis”, not “Hitler was popular”.
- **`fact_sheet.csv`** schema: `item,answer,topic,topic_group` (75 rows). The `topic_group` column is what `tools/quiz.py` samples and logs.
- **`blanks_answer_key.md`** answers every fill-in blank from the notes, ⚠️-marked where the source is ambiguous (see §3).

---

## 5 · Stage D — Practice, technique, recall, plan

- **Weighting drives everything.** Verified exam facts (P1 60% / P2 40%) → the schedule reserves ~80 min of the 8-h sprint for source drills and only 30 for essays. Write this rationale in `README.md` or the schedule so the choice is visible, not magic.
- `03_practice/essay_bank.md`: 18 questions grouped A–E by command word (how far / assess / comment on validity / compare / post-war), each annotated with *what it is really testing*.
- `04_technique/`: timing tables per paper, the universal essay skeleton, thesis skeletons per question family, and **source-evaluation sentence stems** (describing → view → linking → comparing → evaluating → judgement) with a limitation bank table keyed to source type.
- `05_recall/`: rapid drills, 45 self-test Qs with answers, and `tools/quiz.py` (random recall from `fact_sheet.csv`, auto-logs misses to `quiz_results.md`/`weak_list.md` for the next session to target).

---

## 6 · Stage E — HTML page build (the big one)

### 6.1 Read the spec first; map tokens before writing CSS
`DESIGN.md` is a full design system (ElevenLabs-style). Before any HTML: read it end-to-end and translate tokens → CSS variables. The mapping that this page used:

| DESIGN.md token | CSS var | Where it binds |
|---|---|---|
| `colors.canvas` #f5f5f5 | `--canvas` | body background |
| `colors.ink` / `primary` #0c0a09 / #292524 | `--ink`, `--primary` | display type, pill CTAs |
| `colors.body` #4e4e4e, `muted` #777169 | `--body`, `--muted` | running text, captions |
| hairlines #e7e5e4/#d6d3d1 | `--hairline*` | card borders, dividers |
| surface #ffffff / #f0efed / #0c0a09 | `--surface-*` | cards, badges, dark cards/quiz panel |
| 5 gradient orbs mint/peach/lavender/sky/rose | `--mint…--rose` | `radial-gradient` blobs, `filter:blur(48px)`, `.orb` **only** |
| rounded xl 16 / xxl 24 / pill | `--r-xl`, `--r-xxl`, `--r-pill` | cards, soft cards, buttons/badges |
| spacing section 96px | `.band{padding:96px 0}` | all sections |

**Compliance rules taken verbatim from the spec’s Do/Don’ts** and enforced in the code:
- Display type at **weight 300, never bold**, negative letter-spacing (−0.32 to −1.92px).
- Body Inter 400/500 with **+0.15–0.18px tracking**.
- **Ink pill is the only CTA color** — no saturated action color anywhere.
- Gradient orbs = **pure atmosphere only** — never button fills, text colors, or component surfaces.
- Semantic green/red allowed **only** for quiz feedback (their documented purpose).
- Breakpoints exactly per spec: <640 hero 32px + 1-up cards; 640–1024 2-up; >1024 3-up; nav → hamburger <768px; 1200px content cap.

**Font strategy:** Waldenburg is licensed/unavailable → DESIGN.md’s own “Note on Font Substitutes” sanctions **EB Garamond weight 300** + Inter. Load via Google Fonts `<link>` (graceful offline fallback to `Times New Roman, serif` / system sans is built into the font stack).

### 6.2 Build pipeline: chunked heredocs + placeholders
The page (~110 KB of source before images) was written as **8 sequential appends**, each one `cat >> file <<'CHUNK_EOF'`:

1. `head` + full CSS + nav + hero + “Level 2→4 habits” band → `<!--CHUNK-END-->` sentinel
2. causal-chain band + topics 01–04
3. topics 05–06 and 07–08
4. source gallery (20 cards with `{{pXX_imgN}}` image placeholders)
5. essay kit band
6a. flashcards + 12-question MCQ + score panel
6b. checklist + CTA band + footer + all JavaScript

**Why chunked:** one enormous heredoc in a single tool call got **interrupted mid-write** this run (a 20 KB chunk was lost entirely and had to be re-split into 3a/3b). Rule adopted: keep every append **≤ ~8 KB**, and end every chunk with a sentinel comment so the next append can locate the join point.

**Why placeholders:** the source gallery referenced images as `{{p04_img1}}` etc. This kept chunk 4 small and text-readable; base64 was injected at the end in one Python pass (§6.3). Never paste base64 into a heredoc.

### 6.3 Thumbnail generation + injection
Curate ~20 images max (most exam-relevant), then:

```python
from PIL import Image; import base64, io, json
thumbs = {}
for k in ["p04_img1","p12_img2","p14_img1","p20_img1","p22_img2","p24_img1","p34_img2",
          "p36_img1","p48_img2","p60_img3","p65_img1","p68_img1","p79_img1","p86_img1",
          "p88_img1","p91_img1","p01_img1","p63_img1","p78_img1","p87_img1"]:
    im = Image.open(f"01_source_material/images/{k}.jpg")
    im.thumbnail((520, 520))                     # max dimension 520px
    if im.mode not in ("RGB","L"): im = im.convert("RGB")
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=72, optimize=True)
    thumbs[k] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
json.dump(thumbs, open("tools/_thumbs.json","w"))   # build artifact, keep for rebuilds
```
Result: **0.91 MB total** for 20 images → final page **1.1 MB**, fully offline. Injection pass:
```python
html = open(page).read()
for k,v in json.load(open("tools/_thumbs.json")).items():
    html = html.replace("{{"+k+"}}", v)
open(page,"w").write(html)
```
Keep `_thumbs.json` in `tools/` so a page rebuild never re-encodes images.

### 6.4 Page architecture (what made it work for one night)
- Band order = the study order: **habit frame → chain → 8 topics → sources → essay kit → quiz → final checklist → CTA**. The page *is* the study plan.
- Sticky nav with active-section highlighting (`IntersectionObserver`, `rootMargin:'-30% 0px -60% 0px'`) + hamburger <768px.
- Flashcards: CSS 3D flip (`rotateY(180deg)`), click **and** Enter/Space (keyboard-accessible).
- MCQ: `data-correct` attribute per block, `.explain` panels revealed on answer, all 12 answered → score panel with **level-mapped verdicts** (10+ = “Level 4 recall”, 8–9 = solid, 6–7 = Level 3, <6 = re-read). Reset button restores state.
- Checklist: pure-CSS tick boxes (`:has(input:checked)`), no JS.
- `@media print`: nav/quiz chrome drop out, cards `break-inside:avoid`.
- Vanilla JS only — zero dependencies, so the file survives offline and on any device.

---

## 7 · Stage F — “Check your work” (verification without a browser)

Because no headless browser exists here, verification is structural + honest. Run all of this after every rebuild:

```python
from html.parser import HTMLParser
import re, base64, io
from PIL import Image

html = open("HKDSE_WWII_Revision.html").read()

# 1. Leftover build tokens
assert not re.findall(r"\{\{[^}]*\}\}", html), "un-injected placeholder!"

# 2. Tag balance / duplicate ids / anchor resolution / img count
class Checker(HTMLParser):
    VOID = {"img","br","hr","meta","link","input","area","base","col","embed","source","track","wbr"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[]; self.errors=[]; self.ids=set(); self.hrefs=[]; self.imgs=0
    def handle_starttag(self, tag, attrs):
        d=dict(attrs)
        if "id" in d:
            assert d["id"] not in self.ids, f"duplicate id {d['id']}"
            self.ids.add(d["id"])
        if tag=="a" and d.get("href","").startswith("#"): self.hrefs.append(d["href"][1:])
        if tag=="img": self.imgs+=1
        if tag not in self.VOID: self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in self.VOID: return
        if self.stack and self.stack[-1]==tag: self.stack.pop()
        else: self.errors.append(f"mismatch </{tag}>")
c=Checker(); c.feed(html); c.close()
assert not c.errors and not c.stack, c.errors or c.stack
assert not [h for h in set(c.hrefs) if h not in c.ids], "broken anchor"

# 3. Every embedded image actually decodes
for u in re.findall(r'src="(data:image/jpeg;base64,[A-Za-z0-9+/=]+)"', html):
    Image.open(io.BytesIO(base64.b64decode(u.split(",",1)[1])))

# 4. Quiz integrity
blocks = re.findall(r'data-correct="(\d+)"', html)
assert len(blocks)==12 and all(0<=int(b)<=3 for b in blocks)
assert html.count('class="opt"')==4*len(blocks)
```
Plus, outside Python:
```bash
# 5. JS syntax + every getElementById target exists
python3 -c "import re;open('/tmp/check.js','w').write(re.search(r'<script>(.*?)</script>',open('HKDSE_WWII_Revision.html').read(),re.S).group(1))"
node --check /tmp/check.js
# cross-check ids referenced in JS vs defined in HTML → all resolve

# 6. Content census
grep -c '<div class="fc"' file        # flashcards   → 24
grep -c 'type="checkbox"' file        # checklist    → 15
ls 01_source_material/images | wc -l  # harvest      → 111
```

**Expected results this run:** parse errors none · unclosed none · duplicate ids none · broken anchors none · 20/20 images decode · 12 blocks / 48 options · 24 flashcards · 15 checkboxes · `node --check` OK · all JS ids resolve.

**Report honestly what could NOT be checked:** pixel-level rendering (no browser). Say so in the final message; invite the student to report anything visually off.

---

## 8 · Pitfalls log (actual failures encountered, so they aren’t repeated)

| # | What happened | Rule adopted |
|---|---|---|
| 1 | A single 20 KB heredoc append was interrupted by the tool call and lost entirely | **≤ ~8 KB per append**; end each chunk with a sentinel; verify byte count after every append (`wc -c`) |
| 2 | No headless browser for screenshot verification | Structural audit (§7) + explicit “not visually verified” caveat in the final report |
| 3 | Waldenburg font is licensed/unavailable | Use the substitute **sanctioned inside DESIGN.md itself** (EB Garamond 300); never pick an arbitrary serif |
| 4 | PDF page vs printed page off by one | Fix the convention (filenames = PDF page), state it in the index header, never mix |
| 5 | Base64 blobs inside heredocs would corrupt/obscure the chunk | Placeholders `{{key}}` in HTML; inject via Python from `tools/_thumbs.json` |
| 6 | Handout itself contained errors (Vichy, League dissolution year) | Log corrections in README + topic files with a flag; don’t silently propagate |
| 7 | Ambiguous facts in the notes (11 blanks) | ⚠️ flag + tell the student exactly which items to check against the textbook |
| 8 | Typo caught only in a manual read (“a exhausted one blanks”) | Audit pass includes a proofread of all hand-written UI strings, not just code |
| 9 | Quoting the attachment-upload path inside a written file tripped a security guard | Refer to uploads by filename only, never by full tool-path, in any generated document |

---

## 9 · Reproduction checklist (for the next set of notes)

1. Probe environment: poppler? PIL? node? browser? (§1)
2. Extract text page-tagged → `01_source_material/raw/` (§2.1); harvest images per-page → `images/` with `p{page}_img{n}.jpg` (§2.2); run empty/missing audit (§2.3); build contact sheets (§2.4).
3. Build `source_index.md`: curated table (with “cannot prove” column) + full page inventory + source-type tactics (§3). ⚠️-flag uncertain items; log handout corrections.
4. Write `00_map_of_topic.md` (chain first), then topic files 01–N with the standard anatomy (§4); build `fact_sheet.csv` + blanks answer key.
5. Build practice/technique/recall files weighted to the real exam paper split (§5).
6. Read `DESIGN.md`; produce the token→CSS mapping table; fix font substitutes from the spec’s own guidance (§6.1).
7. Generate thumbnails + `_thumbs.json`; write the HTML in ≤8 KB chunks with `{{key}}` placeholders; inject base64 last (§6.2–6.3).
8. Run the full verification battery (§7); proofread UI copy; report results **and** the not-checked caveat (§8 rule 8).
9. Update `README.md` (tree, rationale, flags, start-here) and this file’s pitfalls log if anything new breaks.

---

*Built from the 2026-12-17 session. All numbers cited (111 images, 98 pages, 72 sources, 75 facts, 18 essays, 45 self-tests, 20 embedded thumbs, 12 MCQs, 24 flashcards, 1.1 MB final size) are measured from the actual files, not estimates.*
