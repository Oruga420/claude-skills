# Las 7 lentes de diseño

Rúbrica compartida por `/design-it` y `/judge-charly-design`. La destilaron tres agentes Opus 5.5
el 2026-10-19, leyendo completas las 10 skills de `../sources/` (ver `../sources/SOURCES.md`). Cada
chequeo dice cómo se mide y cita su fuente. Lo que no viene de una fuente está marcado "(ours)".
El texto de las lentes va en inglés, como sus fuentes.

## Cómo se usa

- **Cada juez lee solo su lente**, entera: sus chequeos, sus muertes duras (HARD KILLS), sus
  patrones prohibidos y su forma de arreglarse. `/design-it` las recorre todas.
- **El brief gana.** Si el brief fija un look, una fuente o una paleta, se respeta aunque sea un
  patrón prohibido; los vetos solo aplican en lo que el brief dejó libre.
- **Se juzga en el modo de la pantalla.** Una landing o un portafolio piden una dirección con
  carácter. En una pantalla de trabajo o de lectura, la ambición se ve como precisión, y los
  patrones conocidos son lo correcto.
- **Las fuentes se contradicen**, y cada lente lo anota en sus "source conflicts". Un veto exige
  que las fuentes coincidan; una regla de una sola fuente es advertencia, no veto.
- **Si el proyecto tiene estándar de diseño propio, ese estándar le gana a todo lo de aquí.**
- Las rutas de los source maps son relativas a `../sources/`. Cinco archivos de Impeccable que se
  citan (`hooks.md`, `live.md`, `live-setup.md`, `init.md`, `doctor.md`) se borraron de la copia
  por seguridad; lo que tenían de diseño ya está aquí.

## Qué mide `../scripts/render.mjs` por lente

| Lente | Lo mide el medidor | Se revisa a ojo o a mano |
|---|---|---|
| 1 Dirección y gusto | nada directo | las capturas: el idea sentence, el swap de logo, la lista de slop |
| 2 Sistema | valores distintos de espaciado, radios, sombras y colores | grep de literales y de controles duplicados |
| 3 Tipografía y layout | tamaños, familias, pesos e interlineados distintos; encabezados; scroll horizontal | medida de línea, quiebres de títulos, bordes izquierdos |
| 4 Color y temas | fallas de contraste WCAG por tema, texto sobre imagen o degradado | daltonismo, escala de grises, colores forzados |
| 5 Movimiento | animaciones sobre propiedades de layout, movimiento que ignora "reducir movimiento" | duraciones y curvas de interacción, cuadros perdidos bajo carga |
| 6 Accesibilidad | nombres accesibles, alt, objetivos bajo 24 px, recorrido de teclado y foco visible | lector de pantalla, diálogos, zoom al 200% |
| 7 Experiencia | scroll a 390, errores de la página | estados vacío, carga y error; datos del peor caso; formularios |

## Índice

- LENS 1: Direction and taste
- LENS 3: Typography, hierarchy and layout
- LENS 2: System and consistency
- LENS 4: Colour, contrast and theming
- LENS 5: Motion and polish
- LENS 6: Accessibility and web standards
- LENS 7: Experience, states and robustness
- Researcher angles: bold (after lens 3), system-first (after lens 4), reference-driven (after lens 7)

---

# Design jury rubric: Lens 1 (Direction and taste) and Lens 3 (Typography, hierarchy and layout)

**Sources read (all relative to `sources/`):** `01-frontend-design/SKILL.md`; `04-taste-skill/SKILL.md`, `README.md`, `references/{tells,type,layout,critique,colour,copy,research}.md`, `references/app-screens.md` (§0, §2.7, §9, §10, §13, §14); `09-hallmark/SKILL.md`, `references/{anti-patterns,slop-test,typography,layout-and-space,structure,macrostructures,copy}.md`, `references/verbs/audit.md`, `references/genres/modern-minimal.md`; `02-impeccable/SKILL.md`, `reference/{craft-floor,typeset,layout,new-work,bolder,quieter,mode-persuade,mode-operate}.md`, `reference/critique.md` (lines 1-200), `reference/audit.md` (parts).

**Two rules that apply to both lenses:**
- **The brief wins.** If the brief pins a look, era, font or palette, follow it. That holds even when the pinned look is a listed slop pattern, and no kill below applies to it. The kills apply only on axes the brief left free.
- **Judge in the surface's mode.** Persuade and Experience (landing pages, portfolios) get bold, committed work. On Operate and Read surfaces (app screens, docs), ambition shows as precision, and familiar patterns are correct there.

---

## LENS 1: Direction and taste

### 1. Checks

1. **Cover-the-logo swap.**
   - Measure: on the 1440 first-screen screenshot, replace the product name and the headline noun with the nearest real competitor's (in your head, or by editing the DOM text).
   - Pass: the screen no longer makes sense. The judge can name at least one element that only this subject owns.
2. **Idea sentence.**
   - Measure: from the render alone, write "On this page, [something from the subject] becomes [a device]".
   - Pass: both blanks hold nouns from the subject (its name, place, material, ritual, printed artefact or output), not from the category. "Clean and modern" fails.
3. **Category guess.**
   - Measure: before seeing the page, a second judge predicts palette, type class and hero layout from (a) the category alone and (b) the category plus "avoids the usual tells".
   - Pass: the render matches neither prediction on at least 2 of the 3 axes. (The 2-of-3 threshold is ours.)
4. **Default-look clusters.**
   - Measure: read the computed `background-color` of the body and the largest sections, the primary button fill and the display font class. Grep the CSS.
   - Pass, on any axis the brief left free, the page lands in none of these:
     - a cream ground near #F4F1EA with a high-contrast serif and a terracotta accent near #D97757;
     - near-black with one acid-green, vermilion or neon accent, plus glow;
     - hairlines, zero radius, italic display serif and tracked mono labels together;
     - the SaaS card kit;
     - flat saturated ink with black boxes, `4px 4px 0` offset shadows and heavy condensed type, outside a world that actually chose neobrutalism;
     - a violet or indigo gradient.
5. **Default faces.**
   - Measure: the computed `font-family` of `h1` and of body text.
   - Pass: the display face carries a stated reason from the brief if it comes from either default list:
     - Hallmark's list: Inter, Roboto, Open Sans, Poppins, Lato, or a system font as display.
     - Impeccable's list for Persuade surfaces: Fraunces, Playfair Display, Cormorant, Lora, Crimson, Newsreader, Syne, Space Grotesk, Space Mono, IBM Plex, Inter as display, DM Sans, DM Serif, Outfit, Plus Jakarta Sans, Instrument Sans.
   - A subject association ("books want a serif", "tech wants mono") is not a reason.
6. **One focal point.**
   - Measure: glance at the 1440 first screen for one second, look away, and name what you saw. Then blur the screenshot (`filter: blur(8px)`).
   - Pass: exactly one answer (a word, an image or an object), never "a website". The blurred page shows 2 or 3 masses with clear size differences.
7. **One orchestrated move.**
   - Measure: list every effect on the page: load sequence, scroll reveals, hover lifts, gradients, blobs, textures, marquees.
   - Pass: one named signature moment. Fail on an identical fade-up on every section or a hover lift on every card.
8. **Template chrome count.**
   - Measure: count in the DOM:
     - (a) a small label directly above a heading;
     - (b) uppercase text under 14px with `letter-spacing` above 0.05em;
     - (c) monospace outside `pre` and `code`;
     - (d) 01/02/03 or "Step 2" markers;
     - (e) middle-dot meta strings ("A · B · C");
     - (f) labels built as WORD, spaced dash, fragment;
     - (g) an arrow glyph appended to links and buttons;
     - (h) a pill badge above the hero headline.
   - Pass: (a) and (h) are 0. Numbering appears only on a true sequence. Fewer than 3 tracked-caps labels (top-scored sites 6% against weak sites 43% at three or more).
9. **Surface effects.**
   - Measure: grep the CSS for `background-clip: text`, `linear-gradient` and `radial-gradient`, `backdrop-filter`, `box-shadow` on elements at rest, `border-left` or `border-right` over 1px in a colour, and zero-offset coloured blurs.
   - Pass:
     - gradient text: 0;
     - gradients only as a scrim under text on a photo;
     - no decorative glass or glow;
     - no coloured side stripe over 1px on cards, list items or alerts.
10. **Card kit.**
    - Measure: count rows of same-size cards with an icon above the heading, the nesting depth of bordered or shadowed boxes, and the distinct `border-radius` values.
    - Pass:
      - no row of identical icon-topped cards used as page structure;
      - nested cards: 0;
      - radius chosen by hierarchy, not one 12-16px value on everything;
      - no identical soft `rgba(0,0,0,.1)` shadow under every card.
11. **Hero shape.**
    - Measure: classify the first screen.
    - Fail on any of these:
      - centred headline, subtitle and two buttons, with a screenshot or tile grid below;
      - `min-height: 100vh` holding one centred sentence;
      - the hero-metric template (a big number, a small label, supporting stats and a gradient accent) unless it is truly the best option;
      - a giant number with no worded headline.
12. **Structural template.**
    - Measure: list the sections in DOM order and give each a one-word layout label (split, list, full-bleed, grid, statement, index).
    - Pass:
      - not the stock order of hero, logos, features, testimonial, pricing, CTA;
      - no label twice in a row or three times on the page;
      - every section carries a claim.
13. **Idea reach.**
    - Measure: on the full-page screenshot, ask what the idea does in each section, including pricing, FAQ and footer.
    - Pass: no stock block after a distinctive hero (icon cards, a three-up row, a generic accordion, a 4-column link footer).
14. **Substance, not avoidance.**
    - Measure:
      - count the desktop screens that are mostly plain ground;
      - count the real pictures and the subject-specific drawn artefacts;
      - check that every section the brief asked for carries its full content.
    - Pass: at most one deliberate rest screen, and nothing reads as an unfinished wireframe.
    - Calibration from Taste: two or more empty screens cap design at 6.5. Taste's floor of four real pictures is its house rule only.
15. **Proof by demonstration, and mode fit.**
    - Measure on a Persuade surface: find the working primary action, and one live thing built from real subject content that works at 390 and has a no-JS fallback.
    - Measure on an Operate surface: cover the name. Does it read as a working product of its category, with the world limited to type, palette, density and one signature move?
    - Pass: yes for the surface's mode. A working screen dressed as a terminal, a newspaper or a poster fails.

### 2. Hard kills
1. **Category-interchangeable:** check 1 fails on a brief that left the direction free. (Taste caps creativity at 6.)
2. **A named default cluster** from check 4 lands on a free axis, including a violet or indigo gradient hero.
3. **Gradient-filled headline text.** Every source bans it, and Hallmark says no genre allows it.
4. **The full SaaS template fingerprint:** a centred hero with a pill badge and two buttons, a row of three icon cards, and the stock section order. Hallmark's audit flags this as critical even when the visual treatment is fine.
5. **Invented proof used as design:** fabricated metrics, logos, testimonials or "10,000+ teams" filling a stat or logo slot.
6. **Avoidance aesthetic:** the tells are removed and nothing replaces them. Two or more empty desktop screens, or the page reads as a wireframe.

### 3. Slop patterns to ban
- **Colour:**
  - cream with terracotta or clay (near #F4F1EA with #D97757);
  - violet or indigo gradients;
  - near-black with one neon accent and a glow;
  - aurora mesh blobs;
  - floating orbs;
  - a soft glow on dark cards.
- **Type:**
  - gradient headline text;
  - one accented word in a headline (italic, serif, coloured or underlined);
  - all-italic display;
  - oversized italic serif as the shortcut to "premium";
  - Inter, or another system font, on everything.
- **Chrome:**
  - eyebrow or kicker above every heading;
  - pill badge above the hero ("New", "Beta");
  - tiny tracked uppercase labels;
  - monospace as a "technical" costume;
  - 01/02/03 numbering on non-sequential content;
  - middle-dot meta strings;
  - the WORD, spaced dash, fragment label;
  - an arrow on every link and button;
  - agency micro-meta (local time, coordinates, weather, version stamps, "Scroll");
  - a pulsing "Available" status dot.
- **Structure:**
  - the SaaS card kit;
  - three equal icon cards;
  - card-in-card;
  - a side-stripe card;
  - the hero-metric template;
  - a full-viewport centred hero;
  - a centred headline over a screenshot;
  - broadsheet cosplay (hairlines everywhere, zero radius, dense columns);
  - the stock section order;
  - a distinctive hero followed by stock blocks;
  - the AI nav (wordmark, 4-5 links, a button, a hairline under it);
  - the AI footer (4 link columns, a social row, a tiny copyright);
  - Specimen fall-through (numbered left-margin labels, huge serif, asymmetric spans) on a brief that is not editorial.
- **Surface:**
  - decorative glass;
  - hard offset shadows outside a neobrutalist world;
  - a soft shadow on everything;
  - fake dashboards built from grey bars;
  - redrawn browser, phone or IDE chrome;
  - emoji standing in for icons;
  - mixed icon sets;
  - corporate-doodle illustration;
  - many-vertex `clip-path` polygons where an authored asset belongs.
- **Motion:**
  - the same fade-up on every section;
  - `hover:scale-105` on everything;
  - bounce or elastic easing;
  - cursor-follower dots.
- **App screens:**
  - "Welcome back" with a waving hand;
  - four KPI cards with icons in tinted circles;
  - a green "+12.5%" pill on every KPI;
  - a sparkline on every KPI;
  - a gradient area chart with a smoothed spline;
  - a rainbow chart palette;
  - a dark navy sidebar with a coloured active pill;
  - the kit face (Geist or Inter on #f8f8f8 with white 12px cards).
- **Copy:**
  - performative section labels ("Field notes", "Quietly trusted by");
  - "Built for the modern team";
  - "Where X meets Y";
  - "X, reimagined";
  - tricolon headlines;
  - "Unlock", "Seamless", "Supercharge".

### 4. Fix playbook
1. **Category-default hero (centred stack, pill, two buttons).**
   - Delete the badge and keep one primary `<button>`.
   - Recompose on the grid: `.hero{display:grid;grid-template-columns:repeat(12,minmax(0,1fr))} .hero h1{grid-column:1/span 7;text-align:left} .hero figure{grid-column:8/span 5}`.
   - Open with the most characteristic thing in the subject's world, not a stat.
2. **Eyebrows and kickers.**
   - Remove the `.eyebrow` nodes.
   - Fold their words into the heading ("The rooms", "Prices") or into the first sentence.
   - If a label must stay, set it in sentence case at body size: `text-transform:none;letter-spacing:0`.
3. **Gradient text and gradient fills.**
   - Use `h1{color:var(--ink);background:none;-webkit-background-clip:border-box}` and flat `background:var(--surface)`.
   - The only gradient left is a neutral scrim of 30-55% black or ink, over the text area of a photo only.
4. **Card kit.**
   - Replace `.grid-3>.card` with a composed form: a `<dl>`, a split row, a table, or one large item with a list.
   - Drop the resting `box-shadow`.
   - Separate surfaces by a tone step (`background:var(--surface)`, 2-6 lightness points from the ground).
   - Choose button radius once: `0` or `999px`.
5. **Default palette cluster.**
   - Rebuild the tokens from the subject's own materials as 4-6 named hex values.
   - Pick a strategy:
     - Restrained: ground 70-90%, accent under 5% per screen, on the action only.
     - Committed: one saturated colour on 30-60% of the surface.
   - Need warmth? Use a stone ground under about 15% saturation, or a full warm field, never beige plus terracotta.
6. **The idea stops after the hero.**
   - Carry the motif into every section:
     - a menu page sets prices as menu lines (`font-variant-numeric:tabular-nums` with dot leaders);
     - a name-led page closes with the name at full width (`font-size:clamp(4rem,18vw,16rem)`);
     - an object-shaped motif becomes the button and image mask.
7. **Scattered motion.**
   - Remove the per-section `IntersectionObserver` fade-ups.
   - Keep one load sequence: transform and opacity only, ease-out, starting from an already visible state.
   - Add `@media (prefers-reduced-motion:reduce){*{animation:none;transition:none}}`, keeping the content visible.
8. **Ornament standing in for content.**
   - Delete blobs, orbs, fake browser frames and emoji icons.
   - Show a real screenshot in `<figure>`, or an HTML-built working fragment of the product (marked `data-ui`).
   - Use one icon library.
9. **Avoidance emptiness.**
   - Do not add ornament.
   - Make the main element bigger (`--step-display` up), write the full content, and put a picture or a field of flat colour where the void is.
   - Cut sections that carry no claim.
10. **Default display face.**
    - Choose the face as an object from the subject's world and write the reason down.
    - Load only the weights you use, with `font-display:swap` and a fallback stack of the same class.

### 5. Source map
- **Brief wins, mode:** `01-frontend-design/SKILL.md` (L45); `02-impeccable/SKILL.md` (How to design, Modes); `02-impeccable/reference/craft-floor.md` (Refuse preamble).
- **Check 1:** `04-taste-skill/references/critique.md` pass 3 and 14; `02-impeccable/reference/critique.md` (Design Specificity Verdict).
- **Check 2:** `04-taste-skill/SKILL.md` step 4.
- **Check 3:** `02-impeccable/reference/new-work.md` §4 ("category-plus-avoidance").
- **Check 4:**
  - `01-frontend-design/SKILL.md` (L38-43);
  - `02-impeccable/reference/new-work.md` §4 (Calibration);
  - `04-taste-skill/references/tells.md` §1-3;
  - `04-taste-skill/references/colour.md` §9;
  - `09-hallmark/references/anti-patterns.md` (purple-gradient hero).
- **Check 5:** `09-hallmark/references/typography.md` (Banned defaults); `02-impeccable/reference/new-work.md` §4.
- **Check 6:** `04-taste-skill/references/critique.md` pass 1 and 2; `01-frontend-design/SKILL.md` (Restraint).
- **Check 7:**
  - `01-frontend-design/SKILL.md` (motion paragraph);
  - `09-hallmark/references/anti-patterns.md` (Animate-on-scroll);
  - `02-impeccable/reference/craft-floor.md` (Motion);
  - `04-taste-skill/references/tells.md` §7.
- **Check 8:**
  - `01-frontend-design/SKILL.md` (L25-30, L43);
  - `04-taste-skill/SKILL.md` (House rules);
  - `04-taste-skill/references/research.md` §6;
  - `09-hallmark/references/anti-patterns.md` (Eyebrow);
  - `02-impeccable/reference/craft-floor.md` (eyebrow ban).
- **Check 9:**
  - `09-hallmark/references/slop-test.md` gates 2, 5;
  - `02-impeccable/reference/craft-floor.md` (Surface habits);
  - `04-taste-skill/references/tells.md` §1.
- **Check 10:**
  - `01-frontend-design/SKILL.md` trait 4;
  - `09-hallmark/references/anti-patterns.md` (3-column grid, Card-in-card);
  - `02-impeccable/reference/craft-floor.md`;
  - `04-taste-skill/references/research.md` §6 (icon cards 1% top against 28% weak).
- **Check 11:**
  - `01-frontend-design/SKILL.md` (L17);
  - `04-taste-skill/references/research.md` §3 (centred statement 7% top against 24% weak);
  - `09-hallmark/references/slop-test.md` gates 6, 46;
  - `02-impeccable/reference/craft-floor.md`.
- **Check 12:**
  - `04-taste-skill/references/copy.md` §1;
  - `04-taste-skill/references/critique.md` pass 9;
  - `09-hallmark/references/structure.md` (Anti-patterns of structural sameness);
  - `09-hallmark/references/slop-test.md` gate 8.
- **Check 13:** `04-taste-skill/references/layout.md` §6.
- **Check 14:** `04-taste-skill/references/tells.md` §8; `04-taste-skill/references/critique.md` §3 (caps); `04-taste-skill/SKILL.md` (opening warning).
- **Check 15:**
  - `04-taste-skill/SKILL.md` step 4 (live thing);
  - `02-impeccable/reference/new-work.md` §6 (Prove, don't claim);
  - `02-impeccable/reference/mode-persuade.md`;
  - `02-impeccable/reference/mode-operate.md`.
- **Kills:**
  - `09-hallmark/references/verbs/audit.md`;
  - `09-hallmark/references/slop-test.md` gate 46;
  - `04-taste-skill/references/copy.md` §5;
  - `04-taste-skill/references/critique.md` §3.
- **Slop list:**
  - `04-taste-skill/references/tells.md`;
  - `04-taste-skill/references/app-screens.md` §14;
  - `09-hallmark/references/anti-patterns.md`;
  - `09-hallmark/references/copy.md` (Banned opening lines);
  - `04-taste-skill/references/copy.md` §6.
- **Fixes:**
  - `04-taste-skill/references/colour.md` §3-4;
  - `04-taste-skill/references/layout.md` §6;
  - `02-impeccable/reference/new-work.md` §4;
  - `09-hallmark/references/anti-patterns.md`.

**Source conflicts the jury must not average.** A veto needs agreement across sources; treat single-source house rules as warnings. (That resolution is ours; the conflicts below are from the sources.)
- **Taste's own data cuts against three of its bans.** Monospace labels, index numbering and thin rules are more common on the top-scored sites (44% against 24%, 38% against 21%, 61% against 52%). The source calls these bans owner taste (`04-taste-skill/references/research.md` §6).
- **Taste lost most of its own blind tests.** Its builds won 1 of 4, 0 of 3, 1 of 3, 0 of 3 and 2 of 3 rounds against a no-skill baseline. Jurors rewarded the idea, the live thing, full content and one dominant element; they punished quiet, thin pages (`04-taste-skill/references/research.md` §11). Weigh substance above ban compliance.
- **Motion:** Taste requires 8 or more moving elements (`SKILL.md` step 9). Frontend-design, Hallmark and Impeccable all ask for one orchestrated moment.
- **One accented word:** Hallmark allows emphasis by accent colour or a drawn underline (`anti-patterns.md`, Italic headers). Frontend-design and Taste call any styled accent word a tell. All agree the italic emphasis word is a tell.
- **Pure black and white:** Hallmark gate 7 fails #000 and #fff. Frontend-design calls tinted near-black (#0B0B0B, #111) template chrome. Taste's app screens use #000 and #111 grounds.
- **Navigation:** Hallmark's modern-minimal default is a floating pill nav with blur (`genres/modern-minimal.md`). Taste bans both glass and floating pill navs.
- **SaaS section order:** Hallmark recommends a logo wall, feature cards, testimonials and a recommended-tier badge (`macrostructures.md`). Taste and Frontend-design call that sequence the stock template.
- **App screen colour:** Taste finds about 3% coloured pixels with colour on the data. Impeccable says a grey screen with one accent is the category default (`mode-operate.md`).
- **Fonts:**
  - Hallmark's allowlist (Fraunces, Newsreader, Instrument Serif, Space Grotesk, IBM Plex) is largely Impeccable's default list.
  - Hallmark bans Inter, yet its Cobalt theme uses an Inter body.
  - Hallmark's atmospheric genre file describes the Lumen theme as an italic-serif headline with a mono eyebrow, against Hallmark's own italic-header and eyebrow bans.
- **Copy:** Hallmark's modern-minimal voice fixtures ("The platform that scales with you", "Thirty thousand teams build with X") fail Taste's mad-lib rule and Hallmark's own invented-metric gate.

---

## LENS 3: Typography, hierarchy and layout

### 1. Checks
1. **Size count.**
   - Measure: collect the computed `font-size` of every visible text node (kit below) at 1440.
   - Pass:
     - pages: 5 or fewer distinct sizes (Taste and Hallmark); Taste warns over 9;
     - app screens: 4-9 sizes (median 6), with clean scales like 12/14/16/24.
2. **Scale contrast.**
   - Measure: divide the largest headline size by the body size, and list neighbouring sizes.
   - Pass:
     - pages: ratio of 4 or more on desktop (study median 4.3, top sites 4.7);
     - no two sizes within about 2px doing different jobs (that threshold is ours, from Taste's "if two sizes look almost the same, make them the same");
     - app screens: `h1` 18-32px and nothing at 48px or over.
3. **Families, and fonts actually loaded.**
   - Measure: list the distinct rendered families. `[...document.fonts].filter(f=>f.status==='loaded')` must match the CSS.
   - Pass:
     - 2 or fewer families (3 at most, with the outlier in no more than 2 slots); monospace counts when used outside code;
     - no fallback face rendering in place of the declared one.
4. **Weight roles.**
   - Measure: count the distinct `font-weight` values in use.
   - Pass: 3 or fewer per screen (app study median 3), body text at one weight, not everything bold. Adjacent roles must differ on size, weight or tone, not on weight alone by one step.
5. **Body setting.**
   - Measure: the computed body `font-size`, `line-height` and colour contrast.
   - Pass:
     - body 16px or more (Taste 16-20, Impeccable 1rem floor);
     - leading 1.45-1.65;
     - running text in full ink at 4.5:1 or better;
     - no text under 13px on pages or under 11px on app screens;
     - secondary text uses a softer ink, not a lighter weight.
6. **Measure (line length).**
   - Measure: characters per rendered line of each paragraph, or `max-width` in `ch`.
   - Pass: 45-75ch. Impeccable's craft floor says 65-75, Frontend-design says under 80, and Taste warns past about 88.
7. **Headline lines and breaks.**
   - Measure: rendered line count of every `h1`-`h6` and of the first-screen main line, at 1440, 768 and 390.
   - Pass:
     - 2 lines or fewer;
     - no single orphan word on the last line;
     - no break that splits a phrase;
     - hero about 32 characters (Taste), or 7 words and 50 characters or fewer (Hallmark);
     - statement paragraphs at 36px or less on desktop and 24px or less on phone, about 25 words.
8. **Display setting.**
   - Measure: computed `letter-spacing` and `line-height` on text over 40px.
   - Pass:
     - tracking between -0.02 and -0.05em, with a floor of -0.04em per Impeccable;
     - leading 0.85-1.1;
     - all-caps display `line-height` of 1.0 or more;
     - `text-wrap: balance` on headings;
     - no text-shadow, outline stroke or gradient on display type.
9. **First read (squint).**
   - Measure: blur the screenshot at each width.
   - Pass:
     - primary, secondary and major groups readable in order;
     - one dominant element per screen;
     - section headings clearly smaller than the hero;
     - the first screen has one `h1` that says what the thing is (32px or more on desktop), present on the first paint.
10. **Left edges.**
    - Measure: count the distinct x positions of text-block left edges down the 1440 page.
    - Pass: 2 or 3, reused on purpose. Six means the blocks were placed one at a time.
11. **Frame.**
    - Measure: left and right outer margins per section at every width, and the nav inset against the content inset.
    - Pass:
      - equal margins within a few pixels;
      - 16px or more at every width (Taste's tight range is 16-32px);
      - the nav sits on the same margins as the content.
12. **Spacing rhythm.**
    - Measure: computed gaps between and inside sections, and the space above and below each heading.
    - Pass:
      - gaps between sections clearly larger than any gap inside one (Taste: 120-240px desktop, 72-112px phone);
      - space above a heading at least 2x the space below;
      - values on one scale (Hallmark: multiples of 4px);
      - not every gap equal.
13. **Holes.**
    - Measure: on the screenshots, find sections with text in one half and nothing in the other, plain-ground stretches, and the empty share of the first screen.
    - Pass:
      - no half-empty section;
      - no blank stretch taller than half a screen, or more than 40% of a screen of plain ground between sections;
      - no single empty block of 28% or more of the first screen;
      - in a row of pictures, bottoms aligned.
14. **Alignment.**
    - Measure: the share of centred text blocks, centred paragraph lengths, the hero axis, and `text-align: justify`.
    - Pass:
      - centred share under 72%;
      - no centred paragraph over 3 lines;
      - no justified text without hyphenation;
      - eyebrow, title, lede and CTA not all on one centred axis;
      - the head's alignment coheres with its body (no narrow centred head over wide left-flush content).
15. **Viewport integrity and numerals.**
    - Measure: `document.documentElement.scrollWidth > innerWidth` at 320, 375, 414, 768, 1280 and 1440; the line count of every button, nav link and CTA; grep `font-variant-numeric`.
    - Pass:
      - no horizontal scroll from 320 to 1920;
      - no clickable label on 2 lines;
      - nothing covers a headline at any scroll position;
      - `tabular-nums` on prices, tables and figures that update;
      - hero content including the CTA visible at 1280x800.

**Measurement kit (ours), paste into the DevTools console:**
```js
const T=[...document.querySelectorAll('body *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()));
const sizes=[...new Set(T.map(e=>parseFloat(getComputedStyle(e).fontSize)))].sort((a,b)=>a-b);
const lines=el=>{const r=document.createRange();r.selectNodeContents(el);return new Set([...r.getClientRects()].map(x=>Math.round(x.top))).size};
const heads=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(h=>[h.tagName,lines(h),h.textContent.trim().length]);
const cpl=[...document.querySelectorAll('p')].map(p=>Math.round(p.textContent.length/Math.max(1,lines(p))));
const edges=new Set(T.map(e=>Math.round(e.getBoundingClientRect().left))).size;
const overflow=document.documentElement.scrollWidth>innerWidth;
({sizes,heads,cpl,edges,overflow,fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family)});
```

### 2. Hard kills
1. **A headline of 3 or more lines** at 1440, 768 or 390, or a sentence set at display size over 3 lines. (Taste caps overall at 6.5.)
2. **No first read:** no `h1` on the first screen saying what this is, or the squint test shows many similar masses with nothing leading. (Taste caps usability at 6.)
3. **Unreadable running text:** body under 14px, running text in grey under 4.5:1, or the page reads as small grey text. (Hallmark: under 14px is hostile; Taste caps design at 6.5.)
4. **Broken frame:** unequal outer margins, a section huddled on one side with the other half empty, or a blank stretch taller than half a screen. (Taste caps design at 6.5.)
5. **Overflow and collisions:** horizontal scroll at any width from 320 to 1920, content clipped off-screen, or anything lying on a headline. (Hallmark gate 34; Taste caps usability at 5-6.)
6. **Size mush:** more than 9 distinct sizes, or a run of near-equal sizes (16/18/20/24/28/32) with no decisive jump from body to display.

### 3. Slop patterns to ban
- **Scale and type use:**
  - nine near-equal sizes;
  - a timid headline under 4x body;
  - a hero followed by section heads almost as large;
  - everything bold;
  - the display face set as body text;
  - weight changing on hover, which reflows the line.
- **Headlines:**
  - a 100-character headline at display size;
  - one orphan word on line two;
  - all-caps display with `line-height` under 1.0 (cap collision).
- **Labels:**
  - tiny tracked uppercase labels;
  - mono micro-labels;
  - the tag-left, heading-right two-column section head (the hanging-header tell).
- **Alignment:**
  - centred everything;
  - a full-viewport centred hero;
  - a narrow `margin-inline:auto` head floating over wide left-flush content.
- **Spacing:**
  - equal padding on every section and card;
  - every gap 24px;
  - a reflexive centred `max-width:1100-1300px` page container (Taste: the usual frame of pages its study's panel called stock);
  - a `min-height:100vh` footer or a lone heading.
- **Grids and rows:**
  - ragged rows of cards ending at different bottoms;
  - cards stretched to their neighbour's height with a blank band;
  - an equal four-up grid whatever the data;
  - orphan cells.
- **Chrome and navigation:**
  - a nav on a different inset than the content;
  - a nav that eats the hero;
  - a sticky element at `top:0` under a sticky nav;
  - `100vw` widths;
  - `z-index:9999`.
- **Text treatment:**
  - justified text without hyphenation;
  - centred paragraphs over 3 lines;
  - text over a photo with no scrim;
  - proportional figures in numeric columns;
  - straight quotes, `--` and `...`.
- **App screens:**
  - zebra tables under uppercase tracked headers;
  - left-aligned numbers;
  - KPI values at 36-48px bold in the brand colour.

### 4. Fix playbook
1. **Too many sizes.** Map every `font-size` to five tokens and delete everything in between:
   ```css
   :root{--step-small:clamp(.8125rem,.79rem + .1vw,.875rem);--step-body:clamp(1.0625rem,1rem + .25vw,1.1875rem);--step-lead:clamp(1.25rem,1.1rem + .7vw,1.625rem);--step-head:clamp(2rem,1.3rem + 3.2vw,4rem);--step-display:clamp(3rem,1rem + 9vw,9rem)}
   ```
   On app screens use 12/14/16/24.
2. **Weak display contrast.**
   ```css
   .display{font-size:var(--step-display);line-height:.95;letter-spacing:-.035em;text-wrap:balance;max-width:14ch;margin:0}
   ```
   Tighten tracking per step, not once for all headings. For all-caps, use `line-height:1.02` and tracking from `0` to `.03em`. Pull round-edged capitals in optically with `margin-left:-.05em`.
3. **Long or badly broken headline.**
   - Cut it to about 32 characters and move the rest into a supporting line 32-48px below.
   - Author the break (`Stools for<br> small kitchens`) and hide the `<br>` at the breakpoint where it misfires.
   - Never fix length by shrinking alone.
   - Mark a large sentence as `<p class="statement">` at 36px or less.
4. **Line length.** Use `p{max-width:62ch;text-wrap:pretty} .lead{max-width:40ch}`. Constrain the paragraph, not the page.
5. **Body text.** Use `body{font-size:var(--step-body);line-height:1.5;font-kerning:normal}`.
   - Secondary text goes in `color:var(--muted)` checked at 4.5:1, never a lighter weight.
   - Nothing under 13px.
   - Light text on dark gets slightly more leading, `+.01em` tracking, or one weight step down.
6. **Frame and grid.**
   ```css
   :root{--margin:clamp(1rem,2.2vw,2rem);--gutter:clamp(.75rem,1.4vw,1.5rem)} .wrap{padding-inline:var(--margin)} .grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));column-gap:var(--gutter)}
   ```
   - The nav uses the same `.wrap`.
   - Pick 2-3 anchor columns and start every heading on one of them.
7. **Flat or random spacing.** Use a 4px-based token scale with `gap` for siblings.
   - Sections: `padding-block:clamp(4.5rem,8vw,15rem)`.
   - Headings: `h2{margin-block:2em .75em}`, so space above is at least 2x below.
   - Tighten one section and open another so the rhythm is uneven on purpose.
8. **Holes.**
   - A half-empty section becomes `grid-template-columns:minmax(0,5fr) minmax(0,7fr)`, with the section's picture, list or figure in the far column.
   - Remove `min-height:100vh` from short blocks.
   - Image rows get `align-items:end` or one `aspect-ratio`.
   - Content is present on the first paint; entrances never hide it.
9. **Centred everything.**
   - Set `text-align:left` by default and keep one centred moment per page.
   - Put the hero CTA or label off the title's axis.
   - Drop `margin-inline:auto` on narrow heads that sit over left-flush content.
10. **Overflow, wrapping and numerals.**
    ```css
    html,body{overflow-x:clip} .grid>*{min-width:0} h1,h2{overflow-wrap:anywhere;min-width:0} .btn,nav a{white-space:nowrap} .num,td{font-variant-numeric:tabular-nums} td.num{text-align:right} a{text-underline-offset:.18em;text-decoration-thickness:.07em}
    ```
    - Use `minmax(0,1fr)` tracks around images.
    - Shorten labels ("Start free", not "Get started free").
    - Offset secondary stickies to `top:var(--banner-height)`.

### 5. Source map
- **Check 1:**
  - `04-taste-skill/references/type.md` §2;
  - `04-taste-skill/references/tells.md` §5 (warn over 9);
  - `09-hallmark/references/typography.md` (Scale, "no more than five sizes");
  - `04-taste-skill/references/app-screens.md` §9.1.
- **Check 2:**
  - `04-taste-skill/references/type.md` §1-2;
  - `04-taste-skill/references/research.md` §5;
  - `02-impeccable/reference/typeset.md` (Hierarchy);
  - `04-taste-skill/references/app-screens.md` §9.1, §13.
- **Check 3:**
  - `01-frontend-design/SKILL.md` (L19);
  - `04-taste-skill/references/type.md` §5-6;
  - `09-hallmark/references/typography.md` (2+1 rule);
  - `09-hallmark/references/slop-test.md` gates 37-38;
  - `02-impeccable/reference/typeset.md`.
- **Check 4:**
  - `09-hallmark/references/typography.md` (Weights);
  - `04-taste-skill/references/app-screens.md` §9.1;
  - `04-taste-skill/references/type.md` §8.
- **Check 5:**
  - `04-taste-skill/references/type.md` §4;
  - `04-taste-skill/references/copy.md` §7;
  - `09-hallmark/references/typography.md` (Body text rules);
  - `02-impeccable/reference/typeset.md` (Apply);
  - `02-impeccable/reference/craft-floor.md` (Contrast);
  - `04-taste-skill/references/colour.md` §8.
- **Check 6:**
  - `01-frontend-design/SKILL.md` (L23);
  - `04-taste-skill/references/type.md` §4;
  - `09-hallmark/references/slop-test.md` gate 25;
  - `02-impeccable/reference/typeset.md`;
  - `02-impeccable/reference/craft-floor.md`.
- **Check 7:**
  - `04-taste-skill/SKILL.md` (House rules);
  - `04-taste-skill/references/copy.md` §2;
  - `04-taste-skill/references/type.md` §8;
  - `09-hallmark/references/typography.md` (Hero headline sizing);
  - `02-impeccable/reference/typeset.md` (Line breaks).
- **Check 8:**
  - `04-taste-skill/references/type.md` §3;
  - `02-impeccable/reference/craft-floor.md` (Type);
  - `09-hallmark/references/slop-test.md` gates 44, 55.
- **Check 9:**
  - `04-taste-skill/references/critique.md` pass 1, 2, 6;
  - `04-taste-skill/references/layout.md` §5 (title);
  - `02-impeccable/reference/layout.md` (squint test).
- **Check 10:** `04-taste-skill/references/critique.md` pass 4; `04-taste-skill/references/layout.md` §3.
- **Check 11:** `04-taste-skill/references/layout.md` §2, §5.
- **Check 12:**
  - `04-taste-skill/references/layout.md` §4;
  - `04-taste-skill/references/type.md` §7;
  - `09-hallmark/references/layout-and-space.md`;
  - `09-hallmark/references/slop-test.md` gate 24;
  - `02-impeccable/reference/layout.md` (Rhythm);
  - `02-impeccable/reference/craft-floor.md`.
- **Check 13:** `04-taste-skill/references/layout.md` §4-5; `04-taste-skill/references/app-screens.md` §10.
- **Check 14:**
  - `04-taste-skill/references/tells.md` §5;
  - `04-taste-skill/references/copy.md` §7;
  - `09-hallmark/references/slop-test.md` gate 6;
  - `09-hallmark/references/layout-and-space.md` (Alignment coherence).
- **Check 15:**
  - `09-hallmark/references/slop-test.md` gates 34, 44, 49-51, 56;
  - `04-taste-skill/references/critique.md` pass 13;
  - `04-taste-skill/references/type.md` §7.
- **Kills:**
  - `04-taste-skill/references/critique.md` §3;
  - `09-hallmark/references/typography.md` (Bans);
  - `09-hallmark/references/slop-test.md` gate 34.
- **Slop list:**
  - `09-hallmark/references/layout-and-space.md` (Bans);
  - `09-hallmark/references/anti-patterns.md` (Minor);
  - `09-hallmark/references/slop-test.md` gates 54-56;
  - `04-taste-skill/references/layout.md` §1, §10;
  - `04-taste-skill/references/app-screens.md` §14.
- **Fixes:**
  - `04-taste-skill/references/type.md` §2-4, §7;
  - `04-taste-skill/references/layout.md` §2-5;
  - `09-hallmark/references/layout-and-space.md` (Page-edge clipping);
  - `09-hallmark/references/slop-test.md` gates 50, 51, 56;
  - `02-impeccable/reference/layout.md` (Apply).

**Source conflicts the jury must not average** (veto only where sources agree; the resolution is ours):
- **Families:**
  - Frontend-design: 1 or 2.
  - Taste: 1 is normal, 2 is the limit.
  - Hallmark: a pairing is required, single-font pages are banned unless the font is the design, ceiling of 3.
  - Impeccable: the fewest families; a second one only with a role it alone performs.
- **Scale:** Hallmark uses a modular ratio (1.25 by default). Taste uses 2-3 sizes far apart with no graded scale. Both agree on a ceiling of 5.
- **Display size:**
  - Hallmark caps display at 88px (96px on heavy themes, 112px for one word of 12ch or less).
  - Impeccable's craft floor caps it at 6rem.
  - Taste's top sites set their largest type at a median of 8.4vw (about 121px at 1440), and wordmarks at 16-24vw.
- **Weight:** Hallmark wants headings at least 300 weight units from body. Taste found half of studied heroes in regular weight: size, not weight, is the lever.
- **Display leading:** Taste says 0.85-1.05. Hallmark says 1.05-1.2 generally and 1.0-1.1 in gate 44.
- **Uppercase labels:** Hallmark allows them at 0.08-0.14em. Taste bans them; Frontend-design calls them a tell.
- **Dividers:** Taste bans 1px rules on pages. Hallmark's default divider is a hairline, and its gate 9 fails sections separated only by equal whitespace.
- **Page container:** Taste advises against a reflexive 1200px container. Taste's app study shows a centred 1088-1208px column as a valid no-sidebar shell.
- **Justified text:** Taste never allows it. Hallmark allows it with hyphenation, and lists multi-column justified as a Newsprint option.

---

## 7. RESEARCHER ANGLE (bold)
- **Inventory before style.** List 8-12 facts only this subject owns: what its name means, its street and place, its numbers, its one constraint, its materials, its rituals and hours, its printed artefacts. Fill the idea sentence from that list. Then run the competitor test: if the sentence still works with the nearest competitor's name in it, the idea belongs to the category and has to be redone. (`04-taste-skill/SKILL.md` steps 1 and 4)
- **Name the rut, then leave it.** Write down the page this category always ships and its predictable opposite, and keep both off the list. Draw seven candidate worlds from the audience's culture (its printed matter, places, rituals and graphic traditions), spanning at least three material families. Spend at most one candidate on the literal reading of the brief, and on a landing page at most one on the tools the audience uses. (`02-impeccable/reference/new-work.md` §3)
- **Plan as tokens, then self-check against a similar prompt.** Write 4-6 named hex values, the type roles, an ASCII wireframe with an alignment rule, and the principles. If a similar brief would land you on the same plan, revise that part and say what changed and why. Choose the colour strategy (Restrained, Committed, Full palette or Drenched), and choose light or dark from one sentence about where and under what light the page is used. (`01-frontend-design/SKILL.md`; `02-impeccable/reference/new-work.md` §4)
- **Spend boldness in one place, fully.** Treat the first viewport as a thesis: if someone left after one screen, what would they describe an hour later? Commit to one decisive move, keep everything around it quiet, and carry the idea into pricing, FAQ and footer. If every element got louder, the page got flatter. (`01-frontend-design/SKILL.md`; `02-impeccable/reference/new-work.md` §6; `02-impeccable/reference/bolder.md`; `04-taste-skill/references/layout.md` §6)
- **Prove with substance, not ornament.** Ship one live thing built from real content. Use real or carefully drawn pictures of the subject's world, and every requested section at full density. Demo data is allowed if labelled synthetic; claims (prices, customers, benchmarks) are never invented. Refusing a bold direction because its demo data does not exist yet is "the timidity reflex wearing honesty's clothes". In Taste's blind tests, the richer page beat the clean, thin one every time. (`02-impeccable/reference/new-work.md` §3, §6; `04-taste-skill/references/research.md` §11; `04-taste-skill/references/critique.md` §1)


---

# Design jury rubric: Lens 2 (System and consistency) and Lens 4 (Colour, contrast and theming)

Item IDs (L2.C1, L4.K3 and so on) are listed against their sources in section 5. Anything not taken from a source is marked "(ours)".

---

## LENS 2: System and consistency

### 1. CHECKS

- **L2.C1 One source of truth.**
  - How: find every token definition. That means CSS custom properties on `:root` and `[data-theme]`, the Tailwind theme, tokens.json, DESIGN.md frontmatter, `.interface-design/system.md` and `design-system/<slug>/MASTER.md`. Grep each token name for repeat definitions, then compare values.
  - Pass: each token is defined once per theme scope, the documented values equal the code values, and components use semantic role tokens (surface, ink, muted, accent) rather than primitives like `gray-700`.
- **L2.C2 No hardcoded literals in components.**
  - How: outside the token file, grep for `#[0-9a-fA-F]{3,8}`, `rgb(`, `hsl(`, `oklch(`, raw px spacing, and raw palette utilities (`bg-white`, `text-gray-500`, `border-gray-200`).
  - Pass: none in component code, and every surviving one-off has a stated reason.
  - Audit Theming scale: 4 means a full token system, 3 means minor hardcoded values, 1 means mostly hardcoded.
- **L2.C3 Spacing stays on the scale.**
  - How: collect computed margin, padding and gap for every rendered element and histogram the distinct values.
  - Pass: every value is a multiple of the declared base (4 or 8) and appears in the documented scale.
  - Density should match the declared tier. The density dial gives dense 8-32px, standard 16-64px, spacious 24-96px.
- **L2.C4 Padding is symmetric.**
  - How: for each component, compare computed left with right padding and top with bottom.
  - Pass: equal, unless content needs asymmetry and that reason can be named.
- **L2.C5 Radius scale and nesting.**
  - How: list distinct computed `border-radius` values per element type. For each pair of nested rounded elements, compare the parent radius with child radius plus parent padding.
  - Pass:
    - radii come from the scale (small for inputs and buttons, medium for cards, large for modals);
    - an app screen has at most three panel radii;
    - outer radius = inner radius + padding;
    - no parent and child share the same radius.
- **L2.C6 One depth strategy.**
  - How: classify each surface by its computed border, box-shadow and background step.
  - Pass:
    - the whole product uses one strategy: borders-only, subtle shadows, layered shadows, or tone shifts;
    - no resting card has both a border and a shadow;
    - shadows appear only on floating layers (menu, popover, tooltip, dialog);
    - every box-shadow value comes from the elevation scale.
- **L2.C7 Elevation and stacking.**
  - How: in each theme, compare background lightness of page, card and popover. Grep the distinct z-index values.
  - Pass: each overlay sits one level above its parent surface, and all z-index values come from a defined scale (example: 0/10/20/40/100/1000).
- **L2.C8 Use what already exists.**
  - How:
    - grep for `<div[^>]*onClick`, `<span[^>]*onClick`, and `role="button"` on non-buttons;
    - check package.json for headless primitives (Radix, React Aria, Ark, Headless UI);
    - grep for hand-rolled select, dialog, popover or tabs sitting next to them.
  - Pass:
    - no div or span click controls;
    - stateful controls use the installed primitive or a native element;
    - any hand-rolled control has arrow, Enter and Escape keys, focus trap and return, ARIA state, click-outside, and scroll lock.
- **L2.C9 Repeated styling is extracted.**
  - How: count identical or near-identical className strings and style blocks across files.
  - Pass: no long utility string is repeated to style one role.
  - The sources disagree on when to extract: on the second real reuse (interface-design) or at 3+ uses with the same intent (Impeccable extract). Judge against the project's own convention.
- **L2.C10 Same role, same treatment.**
  - How: for each role (primary button, page title, card, table header, nav item, input), collect computed size, weight, padding, radius and colours on every screen and in every state.
  - Pass: identical per role. If one role has two treatments, one of them is wrong.
- **L2.C11 All states exist.**
  - How: grep each interactive component's styles for `:hover`, `:focus-visible`, `:active`, `:disabled` and `[aria-disabled]`, then drive each state in a browser. For data views, check loading, empty and error.
  - Pass: every state is present and built from state tokens, with no new literals inside state rules.
- **L2.C12 The project's design file is followed.**
  - How: if DESIGN.md, system.md or MASTER.md exists, list each normative value and compare it with computed styles. Page override files win over master.
  - Pass: every mismatch is classified (missing token, one-off implementation, conceptual mismatch, local defect) and is either fixed or recorded as a narrow exception.
  - Staleness is decided by comparing contents, never by counting commits.
- **L2.C13 Type roles sit on a scale.**
  - How: count distinct (font-size, weight, line-height) combinations in computed styles.
  - Pass:
    - every combination maps to a named role;
    - steps follow a stated ratio (1.125-1.2 for product UI per Impeccable; 1.2, 1.25 or 1.333 per interface-design), with fixed rem in product UI;
    - there are four text tiers: primary, secondary, tertiary, muted.
- **L2.C14 Icons form one system.**
  - How: read SVG width, height and `stroke-width`, and check the imports.
  - Pass:
    - one icon family;
    - sizes come from tokens;
    - one stroke width per layer;
    - filled or outline is consistent at each hierarchy level;
    - no emoji or unicode glyphs stand in for icons.
- **L2.C15 Extensions add no new system values.**
  - How: diff the sets of distinct computed colours, families, radii, shadows and spacing values before and after the change.
  - Pass:
    - no new values, or each new value is promoted to a token with recorded approval;
    - DESIGN.md is unchanged for an ordinary extension.

### 2. HARD KILLS
- **L2.K1 Concealed redesign.** A refinement or extension replaces the incumbent palette, type family, radius or depth language without the user asking.
- **L2.K2 Duplicate control.** A hand-rolled control duplicates an existing system component or native element and is missing keyboard, focus or ARIA behaviour.
- **L2.K3 No usable token layer.** Either there is no token layer (hardcoded everything, audit Theming 0) or the source of truth is split (one token with two different values).
- **L2.K4 One role, two treatments in the shipped flow.** Example: two different primary buttons at the same action level.
- **L2.K5 Untrustworthy design file.** A DESIGN.md or system file invents tokens or components that do not exist in code, or turns a banned element into a rule.

### 3. SLOP PATTERNS TO BAN
- **L2.S1** The same long className sprayed across every card.
- **L2.S2** A `<div onClick>` "button" next to the real Button; a hand-rolled dropdown next to an installed primitive.
- **L2.S3** Mixed depth strategies; a card with border, large soft shadow and 16-24px radius all at once.
- **L2.S4** Random or inconsistent spacing values.
- **L2.S5** Parent and child with the same radius; large radius on small elements; more than three panel radii.
- **L2.S6** Structural hacks: negative margins undoing parent padding, escape-hatch `calc()`, absolute positioning used to dodge layout flow.
- **L2.S7** Monotone layout; rows of identical icon-topped cards; nested cards or panels.
- **L2.S8** Template token names (`--gray-700`, `--surface-2`).
- **L2.S9** Different component vocabulary across screens; standard affordances reinvented for flavour.
- **L2.S10** Mixed icon sets; filled and outline at one level; arbitrary 20/24/28 sizes; emoji or glyph icons.
- **L2.S11** Random shadow values; unmanaged z-index.
- **L2.S12** Premature abstraction: a token for every value, components too generic to use.
- **L2.S13** Split source of truth; a DESIGN.md with renamed sections, invented tokens, or values duplicated in prose.
- **L2.S14** A canonized defect: a banned element written into DESIGN.md as house style.
- **L2.S15** A concealed redesign inside "polish"; variants that drift away from the identity.
- **L2.S16** The UI kit's own default look: Geist or Inter on #f8f8f8, white 12px cards, no hue on the data.
- **L2.S17** Detector-named drift: `design-system-font-size`, design-system drift.

### 4. FIX PLAYBOOK (token-first)
- **L2.F1 Hardcoded literal.**
  - Find or add the semantic token, swap it in, and delete the literal: `.card{background:var(--surface);border:1px solid var(--border);padding:var(--space-4)}`.
  - In Tailwind, use `bg-card border-border text-muted-foreground`, not `bg-white border-gray-200 text-gray-500`.
  - A reused new value becomes a token at the narrowest correct level. A true one-off stays local, with a reason.
- **L2.F2 Off-scale spacing.** Snap each value to the nearest `--space-*` step. Replace child margins with `gap` on the parent. Make padding symmetric.
- **L2.F3 Mixed depth.**
  - Use the strategy DESIGN.md records. A resting card keeps either `border` or `box-shadow`, not both. Floating layers use `--shadow-overlay`.
  - Light lift: `0 0 0 1px rgba(0,0,0,.06), 0 1px 2px -1px rgba(0,0,0,.06), 0 2px 4px rgba(0,0,0,.04)`. Dark: `0 0 0 1px rgba(255,255,255,.08)`.
- **L2.F4 Radius drift.** Define `--radius-sm/md/lg` (or a tight/soft pair) and map every element to it. For nesting: `border-radius:calc(var(--radius-inner) + var(--pad))`.
- **L2.F5 Fake controls.** Replace `<div onClick>` with `<button type="button">` or the project's `<Button variant="...">`. Replace custom dropdowns with the installed primitive, styled through tokens.
- **L2.F6 Duplicated styling.** Extract a component or a CVA variant, migrate every call site, and delete the old copies. Lookalikes with a different intent stay separate.
- **L2.F7 One role drifting across screens.** Point every instance at the shared component, remove local overrides, and confirm visual parity on each screen.
- **L2.F8 Missing states.** Add `:hover`, `:focus-visible`, `:active` and `:disabled, [aria-disabled="true"]` rules from state tokens. Data views get a loading skeleton, an empty state that explains the screen, and an error state with a recovery path.
- **L2.F9 Undocumented or stale system.**
  - Scan tokens, components and computed styles. Write DESIGN.md with normative frontmatter (`colors`, `typography`, `rounded`, `spacing`, `components`) and the canonical sections in order.
  - Name roles descriptively with values in parens. Include only reused values. List defects as not canonized.
  - Ask before overwriting an existing file.
- **L2.F10 Stacking sprawl.** Use one scale: `--z-dropdown`, `--z-sticky`, `--z-modal`, `--z-toast`. Overlays escape `overflow:hidden` through `<dialog>`, the popover API, `position:fixed` or a portal.

---

## LENS 4: Colour, contrast and theming

### 1. CHECKS
- **L4.C1 Text contrast in every theme.**
  - How: for each visible text node, in each theme (light, dark, every `data-theme`, forced-colors), compute WCAG contrast of the computed colour (after opacity) against the real composited background. Walk up the ancestors and blend alpha layers. For text over images, sample screenshot pixels.
  - Pass: at least 4.5:1 for normal text, placeholders included; at least 3:1 for large text. Large means 24px regular or 18.66px bold (ours, WCAG definition).
- **L4.C2 Every text tier passes on every surface it sits on.**
  - How: build a matrix of text tokens (primary, secondary, tertiary, placeholder, link) against surface tokens, per theme.
  - Pass: every pair actually used reaches 4.5:1, and the tiers read as separate greys.
  - Source example on #000: #b4b4b4 and #949494 read apart; #aaa, #969696 and #bbb read as one grey.
- **L4.C3 Non-text contrast.**
  - How: measure meaningful icons, control boundaries, focus indicators, and chart lines and bars against adjacent colours.
  - Pass: at least 3:1. Data text labels need at least 4.5:1.
- **L4.C4 States hold their contrast.**
  - How: force hover, focus-visible, active, selected, disabled, error and success in each theme, then rerun C1 and C3.
  - Pass: error and success text reach 4.5:1; focus and hover raise contrast, never lower it; states are equally clear in every theme.
- **L4.C5 Theme switching is complete.**
  - How: render each theme (emulate `prefers-color-scheme` and toggle `data-theme`), dump computed color, background and border for every element, and list elements whose colour stays fixed while their background changes. Also grep for literals inside theme-scoped components.
  - Pass: no leaks; every value comes from a remapped semantic token.
- **L4.C6 Dark theme is designed, not inverted.**
  - How: read the dark surface tokens as OKLCH L, grep for `filter: invert`, and check the computed `color-scheme` on `:root`.
  - Pass:
    - surface lightness rises with elevation in small steps (source example: base, +7%, +9%, +12%);
    - no inversion filter;
    - `color-scheme: dark` is set so native controls and scrollbars follow;
    - depth comes from lighter surfaces or rings, not glows;
    - semantic hues are desaturated or lifted.
- **L4.C7 Borders survive every theme.**
  - How: measure each border and divider token against its surface, per theme.
  - Pass: separators stay visible in every theme. Structural lines may be quiet (about 1.1-1.3:1 in the app-screen study). A border that is the only way to identify a control needs 3:1 (see Conflicts).
- **L4.C8 Every colour has a role.**
  - How: collect every distinct computed colour and assign each one a role: canvas, surface, text tier, action, focus, selection, border, success, warning, error, info, or data series.
  - Pass: no unassigned colours, no extra greys between roles, and no more distinct colours than tokens.
- **L4.C9 Accent dosage and placement.**
  - How: measure the accent's pixel share in screenshots at each width, and list the elements using the accent token.
  - Pass: matches the declared colour strategy. With none declared, the sources give about 3% (app screens), under 5% (pages) or about 10% (60/30/10).
  - Placement: the accent sits on the primary action plus at most one recurring thing, with one accent family per screen.
- **L4.C10 Colour is never the only signal.**
  - How: take a grayscale screenshot (`filter: grayscale(1)`) and run protanopia and deuteranopia simulations. Check every status, error, selection and chart series.
  - Pass: each one stays distinguishable by text, icon, shape, pattern or position.
- **L4.C11 Semantic colours stay stable.**
  - How: grep where the status tokens are used, and compare the hue for each meaning across screens and themes.
  - Pass:
    - one token per meaning, everywhere;
    - no status colour on a zero or undefined change;
    - no two greens with different meanings (accent and positive);
    - no full-saturation accent on inactive states.
- **L4.C12 Brand discipline.**
  - How: compare the palette with confirmed brand values (DESIGN.md, brand assets, PRODUCT.md). List brand or accent uses on chrome: nav row tints, tab pills, every button, headings, borders.
  - Pass: brand values are kept exactly, logos are not recoloured, and brand colour goes to action, selection, status or data, not decoration.
- **L4.C13 No grey text on colour.**
  - How: for text on chromatic surfaces (OKLCH chroma above about 0.02, ours), compute the text's hue and chroma.
  - Pass: secondary text is derived from the surface or foreground hue (or uses the field's ink at reduced opacity that still passes C1). Neutral grey text on a coloured surface fails.
- **L4.C14 Translucency and overlays are measured.**
  - How: find text with opacity below 1 or alpha colours, scrims, and text over photos, then compute the blended contrast.
  - Pass: blended results meet C1. Scrims are sized by measurement (source range: 30-55% black or ink, over the text area only). Explicit colours are preferred over chains of alpha layers.
- **L4.C15 Browser surfaces and forced colours.**
  - How: inspect `::selection`, `caret-color`, `accent-color`, `scrollbar-color`, focus ring colour and underline colour. Emulate `forced-colors: active` (Windows high contrast). On native, check for a static fallback when Dynamic Color is used.
  - Pass: browser surfaces use palette values, and focus, boundaries and states stay visible in forced colours.

### 2. HARD KILLS
- **L4.K1** Body text under 4.5:1, or large text under 3:1, in any shipped theme in its default state.
- **L4.K2** A broken shipped theme: values that do not switch, illegible text, invisible borders or focus, or a dark theme made by inversion.
- **L4.K3** Colour is the only carrier of a status, an error or a data series.
- **L4.K4** Confirmed brand colours altered or replaced, or a logo recoloured, without the user asking.
- **L4.K5** A focus indicator that is invisible, or under 3:1, in any theme.

### 3. SLOP PATTERNS TO BAN
- **L4.S1** Cream ground with a terracotta or rust accent (the "assistant palette").
- **L4.S2** Violet or indigo accent. The source itself labels this ban the owner's taste.
- **L4.S3** Near-black with one neon accent and glowing edges.
- **L4.S4** Navy or slate dark theme; dark grounds drifting toward blue-black slate.
- **L4.S5** Gradient text; gradients on grounds, buttons, cards and KPI tiles.
- **L4.S6** Glow shadows; zero-offset coloured halos.
- **L4.S7** Glass or backdrop blur used as decoration.
- **L4.S8** Coloured side stripe over 1px on cards and alerts (`side-tab`); tinted nav row with a left bar.
- **L4.S9** Accent on chrome: coloured tab pills, brand fill on every button, KPI values in the brand colour.
- **L4.S10** Several accent colours; rainbow charts with more than four hues.
- **L4.S11** A different hue for each surface; a dark or saturated sidebar on a light screen.
- **L4.S12** Gray-on-gray; running text in soft grey; grey text on a coloured field.
- **L4.S13** Saturated status chips with white text; a green delta pill on every KPI; status colour on a zero change.
- **L4.S14** Dark mode made by quick inversion.
- **L4.S15** Light or dark chosen by product category instead of by the scene the product is used in.
- **L4.S16** Unthemed browser defaults: selection, caret, scrollbars, focus ring.
- **L4.S17** Pale amber notice tint used as a ground (it reads as cream).
- **L4.S18** "Generic quiet": grey text on white, one sans at one weight, identical cards.
- **L4.S19** Photos washed with the brand colour.
- **L4.S20** A "colourful" treatment where the colours have no roles.

### 4. FIX PLAYBOOK (token-first)
- **L4.F1 Muted text fails contrast.**
  - Change the token, not the instance. Adjust lightness only (OKLCH L) until every pair passes.
  - Source anchors: #6b6b6b is about the lightest grey that holds 4.5:1 on white and on #f9fafb; on dark, use #b4b4b4 and #949494 on #000.
- **L4.F2 Dark theme missing or inverted.**
  - Remap the same semantic names: `:root{--ground:..;--ink:..}` and `[data-theme="dark"]{--ground:..;--ink:..}`, plus a `@media (prefers-color-scheme: dark)` block if the project follows the OS.
  - Set `color-scheme: dark`. Surfaces step up in lightness; depth comes from ring or border; semantic hues are desaturated. Recheck every contrast pair.
- **L4.F3 Theme leak.** Replace the literal with a token. Use `fill="currentColor"` on inline SVG (ours). Confirm the computed value switches.
- **L4.F4 Grey on colour.** Use the field's own ink, or that ink at reduced opacity checked for contrast: `color: color-mix(in oklch, var(--field-ink) 70%, var(--field))` (the syntax is ours; the rule is sourced).
- **L4.F5 Accent sprawl or brand on chrome.** Take the accent off nav tints, tab pills, headings, borders and icons. Keep it on the primary action plus one recurring thing. On app screens the primary button is near-black and the accent goes on data.
- **L4.F6 Meaning carried by colour alone.** Add an icon and a text label to statuses. Add patterns, shapes or direct labels to charts.
- **L4.F7 Saturated status chips.**
  - Use a pale tint with dark same-hue text: #dcfae5/#04250e, #ffedea/#831c1e, #fffbeb/#92400e (border #fde68a).
  - For green status text, darken to #247b50 (5.2:1 on white).
- **L4.F8 Alpha stacks and scrims.** Replace stacked alpha with explicit colours. Use a black or ink scrim at 30-55% over the text area only. Otherwise move text off busy image regions.
- **L4.F9 Default AI palettes (when the brand does not own them).**
  - Re-derive the palette from the product's world.
  - For warmth: a low-chroma stone, bone or putty ground (saturation under about 15%) with a deep green, brown or oxblood ink.
  - For dark: a true neutral or palette-tinted deep tone, not navy, slate or neon glow.
  - A brand-owned exception is kept and recorded.
- **L4.F10 Browser defaults and gradient emphasis.**
  - Browser surfaces: `::selection{background:var(--selection);color:var(--selection-ink)}`, `caret-color:var(--accent)`, `accent-color:var(--accent)`, `scrollbar-color:var(--border) transparent` (syntax ours).
  - Replace gradient text with solid ink and get emphasis from weight or size.

---

## 5. SOURCE MAP

**Legend.** Paths are relative to `sources/` unless marked local.

| Tag | File |
|---|---|
| ID | `08-interface-design/SKILL.md` |
| US | `03-ui-ux-pro-max/SKILL.md` |
| UQ | `03-ui-ux-pro-max/references/quick-reference.md` |
| UP | `03-ui-ux-pro-max/references/pro-rules.md` |
| IS | `02-impeccable/SKILL.md` |
| IC | `02-impeccable/reference/colorize.md` |
| IA | `02-impeccable/reference/audit.md` |
| IAN | `02-impeccable/reference/audit.native.md` |
| IDOC | `02-impeccable/reference/document.md` |
| IX | `02-impeccable/reference/extract.md` |
| IP | `02-impeccable/reference/polish.md` |
| IF | `02-impeccable/reference/craft-floor.md` |
| IO | `02-impeccable/reference/operate.md` |
| IMO | `02-impeccable/reference/mode-operate.md` |
| IN | `02-impeccable/reference/new-work.md` |
| IL | `02-impeccable/reference/layout.md` |
| IT | `02-impeccable/reference/typeset.md` |
| IQ | `02-impeccable/reference/quieter.md` |
| IH | `02-impeccable/reference/hooks.md` |
| IHD | `02-impeccable/reference/harden.md` |
| ILV | `02-impeccable/reference/live.md` |
| IDR | `02-impeccable/reference/doctor.md` |
| IDD | `02-impeccable/reference/degraded/documenter.md` |
| IFR | `02-impeccable/reference/degraded/finish-reviewer.md` |
| IAND | `02-impeccable/reference/android.md` |
| IIOS | `02-impeccable/reference/ios.md` |
| ICR | `02-impeccable/reference/critique.md` |
| TS | `04-taste-skill/SKILL.md` |
| TC | `04-taste-skill/references/colour.md` |
| TA | `04-taste-skill/references/app-screens.md` |
| TF | `library/theme-factory/SKILL.md` de esta skill |

**Lens 2**
- **Checks:**
  - C1: IDOC, ID, TC §2
  - C2: ID, US, UP, TC §2, IA
  - C3: ID, IL, UQ spacing-scale, US density dial, UP, TA §9.4
  - C4: ID
  - C5: ID, TA §9.4
  - C6: ID, TA §9.4 and §13, UQ elevation-consistent, TS
  - C7: ID, UQ z-index-management
  - C8: ID
  - C9: ID, IX
  - C10: IO, IT, UQ consistency and navigation-consistency, ICR heuristic 4, IP
  - C11: ID, IO, IP, IF
  - C12: IP, IDR, ID, US Master+Overrides, IDOC
  - C13: ID, IO, UQ font-scale, IT
  - C14: UP, IF
  - C15: IN, ILV, IS, TS
- **Hard kills:**
  - K1: IS, IP, IN, ILV
  - K2: ID
  - K3: IA, IDOC
  - K4: IO, ICR
  - K5: IDOC, IDD
- **Slop:**
  - S1, S2, S4, S6, S8: ID
  - S3: ID, TA §14
  - S4 also: UP
  - S5: ID, TA §9.4
  - S7: ID, IF, TS, TA
  - S9: IO
  - S10: UP, IF
  - S11: UQ
  - S12: IX
  - S13: IDOC
  - S14: IDD
  - S15: IP, ILV
  - S16: TA §14
  - S17: IH
- **Fixes:**
  - F1: ID, IP, TC
  - F2: IL, ID
  - F3: ID, TA
  - F4: ID, TA
  - F5: ID
  - F6: ID, IX
  - F7: IX, IP, IO
  - F8: ID, IO
  - F9: IDOC, IDD, ID
  - F10: UQ, IO

**Lens 4**
- **Checks:**
  - C1: UQ color-contrast and color-accessible-pairs, IC, IF, TC §8, UP
  - C2: TA §9.2 and §9.3, UP, TC §6, ID
  - C3: IC, UP icon contrast, UQ contrast-data and focus-appearance
  - C4: UQ contrast-feedback, TC §8, UP, IC
  - C5: IA, UP
  - C6: ID, IC, UQ color-dark-mode, TC §6, IAN
  - C7: UP, TA §9.2 and §13, IC
  - C8: IC, TC §2, ID, UQ color-semantic, IAND, IIOS
  - C9: TC §3, TA §9.5, ID, IN §4, IO
  - C10: UQ color-not-only and pattern-texture, IC, ICR
  - C11: IP, IO, TA §9.3 and §13
  - C12: IC, IS, TS, TC §9, UP, TA §13
  - C13: IF, IC, IQ, TC §5
  - C14: TC §7 and §8, IC, UP
  - C15: IF, IHD, IAN
- **Hard kills:**
  - K1: US, UQ, IA
  - K2: IA, UP, IAN, IC
  - K3: UQ, IC, US
  - K4: IC, IS, UP, TC §9
  - K5: UQ, IC
- **Slop:**
  - S1: TC §9, TS, IN §4
  - S2: TC, TA §13
  - S3: IN §4, TA §14
  - S4: TA §13, IFR
  - S5: IF, TS, TA, IH
  - S6: IH, IF
  - S7: IF, TS, TA, UQ blur-purpose
  - S8: IF, IH, TA
  - S9: TA
  - S10: ID, TA
  - S11: ID, TA
  - S12: US, TS, IF, IQ, TC
  - S13: TA
  - S14: IAN, UQ, IC, IAND
  - S15: IF, IN
  - S16: IF
  - S17: TA §11
  - S18: IQ
  - S19: TC §7
  - S20: IC
- **Fixes:**
  - F1: TA §9.2 and §9.3, IC
  - F2: IC, ID, TC §6, UQ
  - F3: IA, UP
  - F4: TC §5, IQ, IF
  - F5: TC §3, TA, ID
  - F6: UQ, IC
  - F7: TA §9.2
  - F8: TC §7, IC, UP
  - F9: ID, TC §9, TA
  - F10: IF, TS

**Coverage notes**
- **No normalize file.** The Impeccable download has no `normalize` reference. The nearest equivalents are polish.md (drift classes) and extract.md.
- **No numeric dials in taste-skill v2.** Its brief-to-system controls are `--keep palette,type`, `--theme light|dark`, `--tone` and each app style's "colour budget". Numeric dials exist only in US: variance, motion and density, where density maps to spacing ranges.
- **theme-factory (TF)** adds only three rules: apply the theme's colours and fonts consistently, ensure proper contrast, and keep the identity across all slides. It gives no thresholds. (Ours: applying a preset theme over a project that already has tokens is a system replacement and falls under L2.K1 unless the user asked for it.)

**Conflicts judges must settle from the project's own DESIGN.md**
- **Accent share.** 3% (TA), under 5% (TC), about 10% (ID), 30-60% for a Committed strategy (IN). Separately, IO sets Restrained as the floor for product UI, while IMO calls grey plus one accent the category default.
- **Shadows.** ID prefers layered shadows for lift; TS bans shadows on resting elements of pages; TA allows faint shadows only on floating layers and never border plus shadow together.
- **Lines.** TS bans 1px boxes on pages; TA allows 1px borders on app screens.
- **Control boundary contrast.** The TA median (#d1d5db on white, about 1.5:1) is below the 3:1 rule in IC and UP. (Ours: apply 3:1 when the border alone identifies the control, per WCAG 1.4.11.)
- **Text weight on dark.** IT says one step more weight; TC says lighter weights.
- **Custom scrollbars.** IF says theme them; IO says do not reinvent them. (Ours: colour them with `scrollbar-color` and never change their behaviour.)
- **Inspector contrast floor.** The 2.6:1 fail line in TC is a tool gate below WCAG. Never use it as a pass.

## 7. RESEARCHER ANGLE (system-first)
- **Extract the identity before proposing anything.** Read DESIGN.md, system.md or MASTER.md (page overrides win), the tokens, and the computed styles of the target and its siblings. Write one "identity lock" sentence with real values: ground and accent, type pairing, topology, surface treatment. A missing DESIGN.md is no excuse. (ILV Phase A, ID execution step 1, IP §1, US.)
- **Default to inheriting the existing system.**
  - An extension adds no new fonts, hues or radii. Departure happens only on the user's explicit request, and when unsure, inherit. (ILV Phase B, IN §3.)
  - With an existing brand, keep palette and type and change only composition. (TS `--keep palette,type`.)
  - For a component or a section, match the surrounding design. (TS.)
  - The surprise lives in one signature move; the world lends only type, palette, density and that one move. (IMO, ID.)
- **Fix at the narrowest correct level.**
  - Classify each drift first: missing token, one-off implementation, conceptual mismatch, or local defect. (IP.)
  - Change semantic token values or theme remaps before touching components, since theme changes normally remap roles. (IC.)
  - Promote a value to a token only on real reuse. (IX, ID.)
- **Work in order of least risk and largest effect.** Type, then colour (one ground, one ink, one accent), then the frame, then states, then replace stock components. Keep the stack, the content and what already works, and do no framework migration. (TS redesign steps 3 and 4.)
- **Prove the change with measurements.**
  - Take before and after measurements at every width and in every theme, and click through everything that worked before. (TS step 5, UP checklist.)
  - Record brand-owned exceptions explicitly. (TS, TC §9.)
  - Update DESIGN.md only for an approved system change, never write defects into it, and report existing drift without repairing it unasked. (IN §5, IDD.)


---

# Design jury rubric: Lenses 5, 6 and 7

**Conventions.** Every rule and threshold below comes from a source unless it is marked (ours). The "measure" steps are our way of testing a sourced rule, except where section 5 credits a source for the method. The Vercel guidelines are paraphrased because the file has no license.

**Source keys** (relative to `sources/`)
- E-DE `05-emil-kowalski/emil-design-eng/SKILL.md`
- E-RA `05-emil-kowalski/review-animations/SKILL.md`
- E-ST `05-emil-kowalski/review-animations/STANDARDS.md`
- E-AP `05-emil-kowalski/animation-performance/SKILL.md`
- E-BU `05-emil-kowalski/break-ui/SKILL.md`
- E-CA `05-emil-kowalski/break-ui/CATALOG.md`
- U-BL `06-ui-skills/baseline-ui/SKILL.md`
- U-FA `06-ui-skills/fixing-accessibility/SKILL.md`
- U-FM `06-ui-skills/fixing-motion-performance/SKILL.md`
- U-IU `06-ui-skills/improve-ui/SKILL.md` (+ `references/plan-template.md`)
- W-SK `10-web-design-reviewer/SKILL.md`
- W-VC `10-web-design-reviewer/references/visual-checklist.md`
- W-FF `10-web-design-reviewer/references/framework-fixes.md`
- VWG `https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md`, fetched 2026-10-19. The guideline's section name is given in parentheses.
- H-IS `09-hallmark/references/interaction-and-states.md`
- H-MI `09-hallmark/references/microinteractions.md` (only its state, form and feedback recipes and its accessibility section)
- H-CO `09-hallmark/references/copy.md` (buttons, errors, empty, loading, microcopy bans)
- H-ST `09-hallmark/references/slop-test.md` (gates 15 to 17, 26, 39 to 41)
- H-AP `09-hallmark/references/anti-patterns.md` (state-related sections)
- H-SK `09-hallmark/SKILL.md` (8-state demo wrapper)
- I-AU `02-impeccable/reference/audit.md`
- I-PO `02-impeccable/reference/polish.md`
- I-AN `02-impeccable/reference/animate.md`
- I-HA `02-impeccable/reference/harden.md`

---

## LENS 5: Motion and polish

### 1. Checks
- **M1.** Every animation has a named job: feedback, state change, spatial continuity, explanation, or preventing a jarring jump.
  - Measure: build an inventory (element, trigger, properties, duration, easing, job) from the CSS and JS plus `document.getAnimations()` while interacting (ours).
  - Pass: no row whose only job is decoration on an element seen tens of times a day.
- **M2.** Keyboard-initiated and 100+/day actions do not animate (shortcuts, command palette toggle, keyboard list navigation).
  - Measure: trigger each by keyboard and record in the DevTools Performance or Animations panel.
  - Pass: 0 ms open and close.
- **M3.** Durations stay within budget.
  - Measure: read the computed `transition-duration` and `animation-duration` per element.
  - Pass: press feedback 100 to 160 ms (baseline-ui caps interaction feedback at 200 ms); tooltips and small popovers 125 to 200 ms; dropdowns 150 to 250 ms; modals and drawers 200 to 500 ms; any other UI motion under 300 ms unless justified. A 500 to 800 ms authored focal entrance is allowed only on persuasive surfaces.
- **M4.** Easing matches intent.
  - Measure: read the computed `transition-timing-function`.
  - Pass: entrances and presses use ease-out or a strong custom ease-out such as `cubic-bezier(0.23, 1, 0.32, 1)`; on-screen moves use ease-in-out; constant motion uses linear. Zero `ease-in` on entrances, presses or dropdowns. No bounce or elastic curve on UI state changes.
- **M5.** Exits are faster than entrances, and deliberate input is slower than the system's response.
  - Measure: open and close every overlay and toast and compare durations. For hold-to-confirm, compare press against release.
  - Pass: exit is no longer than entrance. Release snaps back in about 200 ms ease-out even when the press runs slow (for example 2 s linear).
- **M6.** Only cheap properties animate.
  - Measure: grep for `transition: all`, `transition-all`, and `width|height|top|left|margin|padding|border-width` inside transitions or keyframes. Record the animation and look for Layout and Paint work per frame.
  - Pass: transform and opacity by default; filter and clip-path only if tested across browsers. No layout-property animation on large or meaningful surfaces, and no `transition: all`.
- **M7.** Frames hold while the page is busy.
  - Measure: record each animation during navigation, data fetch or hydration, on a mid-range phone or with CPU throttling. Note that throttling models a slow CPU, not a weak GPU.
  - Pass: no dropped frames. The budget is 16.7 ms per frame at 60 Hz and 8 ms at 120 Hz.
- **M8.** Rapid or reversed input retargets smoothly.
  - Measure: toggle 5 times fast, add 5 toasts in a row, press Escape mid-open, reverse a drag.
  - Pass: motion continues from its current position and never restarts from zero or jumps. Keyframes on rapidly triggered elements fail.
- **M9.** Motion is physically correct.
  - Measure: slow animations 2 to 5x in the Animations panel and watch the origin. Grep for `scale(0)`.
  - Pass: popovers, dropdowns and tooltips grow from their trigger via `transform-origin`, while modals stay centered. No entrance starts from `scale(0)`; start at 0.9 to 0.97 with opacity 0. SVG transforms sit on a `<g>` with `transform-box: fill-box`.
- **M10.** Every pressable control answers the press.
  - Measure: press and hold every button, chip and card link.
  - Pass: an `:active` state exists (scale 0.95 to 0.98, or a 1px translate) within the press-feedback budget.
- **M11.** Reduced motion is designed, not just deleted.
  - Measure: emulate `prefers-reduced-motion: reduce` in DevTools Rendering and replay every interaction.
  - Pass: translate, scale, parallax and scroll-reveal movement is gone. Opacity and color feedback that carries meaning remains. There is no global `0.01ms` kill that erases state feedback, and JS-driven motion reads the same media query.
- **M12.** Hover motion only runs on fine pointers.
  - Measure: emulate a touch device and tap hoverable elements. Grep for `:hover` motion outside `@media (hover: hover) and (pointer: fine)`.
  - Pass: no stuck hover states on touch.
- **M13.** Loops, autoplay and reveals are bounded.
  - Measure: scroll a loop off-screen and switch tabs, then check its animations are paused. Time any autoplay. Reload with JS disabled.
  - Pass: off-screen and hidden loops pause. Autoplay longer than 5 s next to other content has pause, stop or hide controls. Decorative loops stop under reduced motion. Nothing flashes more than 3 times per second. Content stays visible when reveal scripts fail.
- **M14.** Stagger, blur and layer limits hold.
  - Measure: inspect `animation-delay` on staggered groups and click an item mid-stagger. Read animated `filter: blur()` values. Grep for `will-change`.
  - Pass: 30 to 80 ms between items, and interaction is never blocked. Animated blur is at most 8px (ui-skills) and never above 20px (Emil), and never on large surfaces. `will-change` appears only on the animating element, only during animation, and never on `*`.
- **M15.** The finishing details are there.
  - Measure: update a live number from 99 to 100, scan UI strings, hover across a toolbar of tooltips, and check Layout Shift entries during interaction.
  - Pass: changing numbers use `tabular-nums`, so the width does not jitter. Loading labels end with the ellipsis character. After the first tooltip opens, adjacent ones open instantly with no animation. State changes cause 0 layout shifts.

### 2. Hard kills
- Animation on a keyboard-initiated or 100+/day action.
- A `scale(0)` entrance, or `ease-in` on a UI entrance or press.
- `transition: all` or a layout-property animation on a large or meaningful surface when a transform fix exists.
- Spatial motion with no reduced-motion path, or anything flashing more than 3 times per second.
- Motion that blocks focus, reading or task completion: forced choreography, a stagger that blocks clicks, or autoplay over 5 s with no pause.

### 3. Slop patterns to ban
- "It looks cool" motion on frequent elements.
- `transition: all`.
- Pop-in from `scale(0)`.
- `ease-in` on dropdowns and presses.
- Center-origin popovers.
- Keyframed toasts and toggles.
- A generic fade-and-rise, hover lift, parallax or scroll reveal offered as the motion idea.
- Every section re-staggered on scroll.
- Bounce or elastic curves used by reflex.
- Techniques stacked for spectacle.
- `will-change` sprinkled everywhere or left on at rest.
- A global 0.01 ms reduced-motion kill.
- Animated large blur or `backdrop-filter`.
- Animation driven by scroll events.
- Focus rings that fade in.
- Page-load choreography on operational tools.
- Animated `box-shadow`, which repaints every frame.
- An inherited CSS variable on a parent driving a child transform.

### 4. Fix playbook
1. Replace `transition: all 300ms` with `transition: transform 160ms var(--ease-out), opacity 160ms var(--ease-out)` and `--ease-out: cubic-bezier(0.23, 1, 0.32, 1)`.
2. Grow or move with `transform: scale()` or `translate()` instead of `width`, `height`, `top`, `left` or `margin`. A translate percentage is relative to the element itself. For layout-like changes, use FLIP: measure first and last once, then animate the transform back to zero. For height reveals, use a grid or transform technique.
3. Replace an animated `box-shadow` with an animated `filter: drop-shadow()`, or fade the opacity of a pseudo-element's shadow (ours).
4. For entrances, start at `opacity: 0; transform: scale(0.95)` and enter with `@starting-style { opacity: 0; transform: translateY(8px) }`, with a `data-mounted` attribute as fallback. Popovers use `transform-origin: var(--transform-origin)` or the trigger side; modals stay centered.
5. Move rapidly triggered UI off `@keyframes` and onto CSS transitions, which retarget mid-flight. Gesture motion uses springs such as `{ type: "spring", duration: 0.5, bounce: 0.2 }`, with bounce kept between 0.1 and 0.3.
6. Reduced motion: `@media (prefers-reduced-motion: reduce) { .sheet { transform: none; transition: opacity 150ms ease; } }`. In JS, check `matchMedia('(prefers-reduced-motion: reduce)').matches` and swap the distance for a fade.
7. Gate hover motion: `@media (hover: hover) and (pointer: fine) { .card:hover { ... } }`.
8. Fix jank under load:
   - Move predetermined motion to CSS or WAAPI (`el.animate(...)`).
   - In Motion, replace `animate={{ x: 100 }}` with `animate={{ transform: "translateX(100px)" }}`.
   - Replace a per-frame `setState` with `ref.current.style.transform = ...`.
   - Replace a parent `--swipe-amount` variable with a `transform` set directly on the moving element.
9. Pause loops with `IntersectionObserver` plus `visibilitychange`, using `animation-play-state: paused` or `el.getAnimations().forEach(a => a.pause())`. For scroll-linked effects, use `animation-timeline: view()` instead of scroll listeners.
10. Press feedback: `.btn { transition: transform 160ms ease-out } .btn:active { transform: scale(0.97) }`. Add `will-change: transform` only to that element, and only after you see a 1px shift or measure dropped frames.

### 5. Source map
**Checks**
- M1: E-DE, E-RA std 1, I-AN, U-BL
- M2: E-DE, E-ST
- M3: E-ST, U-BL, I-AN
- M4: E-DE, E-ST, I-AN
- M5: E-DE checklist, E-RA std 9, I-AN
- M6: E-AP, U-FM, U-BL, VWG (Animation; anti-patterns), E-RA std 7, I-AU
- M7: E-AP, W-VC (Animation 60fps)
- M8: E-DE, E-RA std 6, VWG (Animation), I-AN (Verify)
- M9: E-ST, E-RA std 5, VWG (Animation: transform-origin, SVG wrapper)
- M10: E-DE, W-VC (Buttons), H-IS (eight states)
- M11: E-DE, E-ST, I-AN, I-AU (motion sensitivity), VWG (Animation), U-FA cat 8
- M12: E-ST, E-RA std 8, H-IS
- M13: U-BL, U-FM cat 4, VWG (Animation: 5 s autoplay, decorative loops), I-AN (offscreen loops, content visible by default), I-AU (flashing), H-MI (3 Hz)
- M14: E-ST (stagger, blur), U-FM cat 7 (8px), U-BL, E-AP (will-change), I-AU (will-change overuse)
- M15: E-CA (live values), VWG (Typography), E-DE (tooltips), H-IS (no layout shift)

**Other sections**
- Hard kills: E-RA (Block criteria), VWG (Animation; anti-patterns), I-AU (motion that blocks), E-ST (stagger never blocks), H-MI (3 Hz)
- Slop patterns: E-RA (escalation triggers), I-AN, I-AU, U-BL, U-FM, E-AP, H-IS and H-AP (focus rings that animate in)
- Fix playbook: E-DE, E-ST, E-AP, U-FM, I-AN; the pseudo-element shadow is ours

**Source conflicts (rulings are ours)**
- Custom curves: Emil requires strong custom curves, but baseline-ui forbids adding custom curves unless asked. Ruling: accept either, as long as easing is tokenized and never ease-in on entrances or presses.
- Exit easing: Emil uses ease-out for both enter and exit, while Hallmark's toast and modal recipes exit with ease-in. Both agree that exits are faster. Ruling: do not fail ease-in on exits.
- Blur ceiling: 8px (U-FM) against under 20px (E-AP). Ruling: flag above 8px; kill above 20px or on a full-screen surface.
- Reduced motion: VWG allows disabling motion outright, while E-DE and I-AN say gentler rather than zero, and I-AU flags a blanket kill. Ruling: zero motion passes only if state feedback stays perceivable.
- Default motion: baseline-ui says never add animation unless asked, while I-AN allows one authored focal moment. Ruling: judge whether the motion earned its place, not whether it exists.

---

## LENS 6: Accessibility and web standards

### 1. Checks
- **A1.** Keyboard reach and order.
  - Measure: from the address bar, Tab through the whole screen and write down the order, then Shift+Tab back. Grep for `tabindex="[1-9]`.
  - Pass: every interactive element is reached, the order follows visual reading order, there is no trap outside modals, and no positive tabindex.
- **A2.** Visible focus.
  - Measure: screenshot every Tab stop. Grep for `outline: none` and `outline-none` and confirm each has a replacement.
  - Pass: a `:focus-visible` indicator on every focusable element, 2 to 3px, offset about 2px, at least 3:1 against both the element and the page. It appears instantly and is never hidden under sticky headers or footers.
- **A3.** Native semantics.
  - Measure: grep for click handlers on `div` or `span`, `role="button"`, and JS navigation without `<a>`. Ctrl or Cmd click and middle-click every link.
  - Pass: actions are `<button>`, navigation is `<a href>`, and links open in new tabs.
- **A4.** Accessible names.
  - Measure: run axe or read the DevTools Accessibility tree, and list controls with an empty or generic name.
  - Pass: zero unnamed controls. Icon-only buttons have `aria-label`. Decorative icons have `aria-hidden="true"`. No "click here" links.
- **A5.** Labeled, well-typed fields.
  - Measure: click each label and confirm focus moves to its field. Inspect `type`, `inputmode`, `autocomplete` and `name`. Try pasting.
  - Pass: every field has a visible label and the placeholder is never the label. The type is correct and autocomplete is set. Paste is never blocked. Spellcheck is off for emails, codes and usernames. A checkbox or radio and its label form one hit area with no dead zone.
- **A6.** Errors reach assistive tech.
  - Measure: submit the form empty with a screen reader running or the Accessibility tree open.
  - Pass:
    - Invalid fields carry `aria-invalid="true"`, and the message is linked by `aria-describedby`.
    - Focus moves to the first error.
    - Critical errors are announced through `aria-live="polite"`.
    - Required fields are announced, never marked by color alone.
    - Errors are never color-only (WCAG 1.4.1).
- **A7.** The dialog contract holds.
  - Measure: open each modal by keyboard, Tab past the last control, press Escape, and note where focus lands.
  - Pass: initial focus lands on the first interactive element inside. Focus is trapped and the background is inert. Escape closes the dialog and focus returns to the trigger. Opening does not scroll the page.
- **A8.** Document structure.
  - Measure: dump the heading outline, press Tab once after load, and inspect lists and tables.
  - Pass: no skipped heading levels. A skip link to the main content appears on the first Tab. Lists use `ul`/`ol` with `li`, and tables use `th` for headers.
- **A9.** Contrast in every state.
  - Measure: compute every rendered text and background pair with axe, Lighthouse or a contrast checker. Include hover, disabled, placeholder, dark sections and text on accent fills.
  - Pass: body text 4.5:1 (APCA Lc 60). Large text (24px+ regular or 18px+ bold per sources), icons, focus rings and input borders 3:1 (APCA Lc 45).
- **A10.** Target size.
  - Measure: at 375px width, read `getBoundingClientRect()` for every touch-reachable control, including any expanded hit area.
  - Pass: 44x44 CSS px per the sources. The WCAG 2.2 AA floor is 24x24 (ours).
- **A11.** Zoom and reflow.
  - Measure: read the viewport meta, zoom to 200%, set the width to 320px, and check `document.documentElement.scrollWidth > clientWidth`.
  - Pass: zoom is never disabled (`user-scalable=no` and `maximum-scale=1` fail). No horizontal scroll or clipped text at 200% or at 320px. Form inputs are at least 16px, so iOS does not zoom on focus.
- **A12.** No hover-only or gesture-only path.
  - Measure: reach every hover-revealed control and tooltip by keyboard and with touch emulation. Run every drag or swipe action with a click and with keys.
  - Pass: each has a focus or tap equivalent. Tooltips appear on focus with 0 ms delay, can be hovered, persist, and close with Escape (WCAG 1.4.13). `autoFocus` is used only on one primary desktop input.
- **A13.** ARIA only where native HTML falls short, and complete where used.
  - Measure: grep for `role=` and for `aria-` on native elements, check the required attributes of each role, and run axe's ARIA rules.
  - Pass: no ARIA that duplicates native semantics. Expandables expose `aria-expanded` and `aria-controls`. Loading exposes `aria-busy` or status text. Live regions are polite unless safety-critical. A toast is never the only carrier of critical information.
- **A14.** Media.
  - Measure: grep for `<img` missing `alt`, `width` or `height`, and operate players by keyboard.
  - Pass: meaningful alt text, or `alt=""` for decoration. Dimensions are set so there is no layout shift. Speech has captions or transcripts. Controls work by keyboard, and nothing autoplays with sound.
- **A15.** Document and platform metadata.
  - Measure: read `<html>` and `<head>`, switch Windows to dark mode, and check locale formatting.
  - Pass: `<html lang>` and a meaningful `<title>` (ours). Dark themes set `color-scheme: dark`, the `theme-color` meta matches the page background, and native `<select>` has an explicit background and color. Dates and numbers use `Intl.*`. Brand names and code tokens carry `translate="no"`.

### 2. Hard kills
- Zoom disabled through the viewport meta.
- A focus indicator removed with no visible replacement.
- A required action that the keyboard cannot operate (div-as-button, hover-only or gesture-only), or a keyboard trap.
- An interactive control or form field with no accessible name or label.
- Primary text below 4.5:1 contrast.
- A modal that does not move, trap and restore focus, or does not close on Escape.

### 3. Slop patterns to ban
- `outline: none` with no replacement.
- `<div onClick>` or span buttons.
- JS navigation without `<a>`.
- Unnamed icon buttons.
- Placeholder used as the label.
- "Click here" links.
- Paste blocking (`onPaste` with `preventDefault`).
- Unjustified `autoFocus`, or any `autoFocus` on mobile.
- Positive tabindex.
- ARIA on elements that are already semantic.
- Color-only error, required or disabled states.
- A toast as the only channel for critical information.
- Disabled controls with no reason given.
- Custom cursors on interactive elements.
- A custom `<select>` that loses native keyboard and screen-reader behavior.
- The same delay for hover and focus tooltips.
- A focus ring the same color as the accent button it sits on.
- Hardcoded `color: white` on an accent fill.
- Images without dimensions.
- Animated GIFs where compressed video would do.
- Hardcoded date and number formats.

### 4. Fix playbook
1. Focus ring: `:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px }`, with no transition on `outline` or `box-shadow`. On inputs, keep `outline: 2px solid transparent` at rest so the ring causes no geometry shift. Use `scroll-margin-top` on anchors (and `scroll-padding-top` sized to the sticky header (ours)) so focus is never hidden.
2. Icon button: `<button type="button" aria-label="Close"><svg aria-hidden="true">...</svg></button>`.
3. `<div onclick="save()">` becomes `<button type="button">`, and router pushes become `<a href>` or `<Link>`.
4. Field markup:
   - Label and input: `<label for="email">Email address</label><input id="email" name="email" type="email" autocomplete="email" spellcheck="false" aria-describedby="email-help">`.
   - On error: set `aria-invalid="true"`, point `aria-describedby` at the error's id, and focus the first invalid field on submit.
   - Announce async messages in an `aria-live="polite"` region.
5. Dialog: use the native `<dialog>` with `showModal()` and set `inert` on the background. Store `document.activeElement` on open and call `.focus()` on it on close. Pin centering with `position: fixed; inset: 0; margin: auto; height: fit-content; max-height: min(80vh, 40rem)`.
6. Hit area without visual change: `.icon-btn { position: relative } .icon-btn::before { content: ""; position: absolute; inset: -12px }`. Wrap each checkbox in its `<label>`.
7. Contrast: any rule that sets `background` also sets `color` in the same rule. Accent fills use a verified accent-ink token, never hardcoded white. The focus color must clear 3:1 against both the element and the page.
8. Viewport and inputs: `<meta name="viewport" content="width=device-width, initial-scale=1">` with no maximum scale, and input `font-size` of at least 16px.
9. Structure: `<a class="skip-link" href="#main">Skip to content</a>`, visible on focus, plus `<main id="main">`. Keep heading levels sequential.
10. Hover menus become a `<button aria-expanded aria-controls>` that opens on click or Enter. Use `:focus-within` for compound controls, the Popover API for light dismiss and Escape, and arrow keys plus Enter and Escape for comboboxes.

### 5. Source map
**Checks**
- A1: U-FA cat 2, W-VC sec 7, I-AU dim 1, I-HA (Accessibility Resilience)
- A2: H-IS (Focus rings; Don't list), VWG (Focus States; Accessibility), U-FA cat 2 and 7, W-VC sec 3 and 5, H-AP and H-ST gate 15
- A3: VWG (Accessibility; Navigation & State; anti-patterns), U-FA cat 2 and 4
- A4: U-FA cat 1, VWG (Accessibility), U-BL, H-CO (link text)
- A5: VWG (Forms), H-IS (Forms), U-FA cat 1 and 5, U-BL (paste)
- A6: U-FA cat 5 and 6, H-IS (Forms; input error state), VWG (Forms; Accessibility), H-MI (WCAG 1.4.1)
- A7: U-FA cat 3, H-IS (Modals)
- A8: U-FA cat 4, VWG (Accessibility), W-VC sec 7, I-AU dim 1
- A9: W-VC sec 3, H-IS (Contrast discipline), H-ST gates 40-41, I-AU dim 1, I-PO (contrast in every state)
- A10: H-IS (Hit targets), W-VC sec 4, I-AU dim 4, VWG (Forms); the 24px floor is ours
- A11: VWG (anti-patterns), E-BU phase 4, E-CA (Environment), I-HA (16px; 200%), I-AU dim 4
- A12: U-FA cat 7, VWG (Touch & Interaction), H-IS (Bans), H-MI (Tooltip: WCAG 1.4.13; focus 0 ms), H-AP
- A13: U-FA cat 6 and 9, H-MI (aria-live polite), H-IS (combobox)
- A14: U-FA cat 8, VWG (Accessibility; Images; Performance)
- A15: VWG (Dark Mode & Theming; Locale & i18n), W-FF (`<html lang>` in its layout example); lang and title as a requirement are ours

**Other sections**
- Hard kills: VWG (anti-patterns), H-IS ("immediate audit failure"), U-FA (critical categories), W-VC (AA), I-AU (P1 = WCAG AA)
- Slop patterns: VWG (anti-patterns), U-FA, H-IS (Bans; contrast discipline), H-AP
- Fix playbook: U-FA (common fixes), H-IS, VWG, W-FF (focus-visible block); `scroll-padding` is ours

**Source conflicts (rulings are ours)**
- Target size: the sources set 44px, while WCAG 2.5.8 sets 24px. Ruling: 44px or more passes; 24 to 43px is a finding; under 24px is a WCAG AA failure.
- Contrast metric: Hallmark prefers APCA; W-VC and I-AU use the WCAG ratio. Ruling: the WCAG 2 ratio decides pass or fail, and APCA is secondary.
- Disabled controls: H-IS removes them from the tab order (`tabindex="-1"`), but U-FA requires disabled submits to explain why. Ruling: when a reason must be readable, use `aria-disabled="true"` and keep the control focusable.

---

## LENS 7: Experience, states and robustness

### 1. Checks
- **X1.** The task completes in the fewest steps with no dead ends.
  - Measure: walk the primary task end to end with mouse, keyboard and touch. Count screens, clicks and fields, and note every point where the next action is unclear.
  - Pass: the path completes. Arrival, empty and recovery paths connect. The primary action and current state are obvious on every screen. Target (ours): no more steps than the best reference product for the same task.
- **X2.** All eight states exist.
  - Measure: render each interactive component with forced states side by side. Use classes such as `.is-hover` and `.is-focus` that mirror the pseudo-classes, plus `data-state` for loading, error and success.
  - Pass: default, hover, focus-visible, active, disabled, loading, error and success each have distinct styling.
- **X3.** Empty states guide the user.
  - Measure: load with zero items, then run a search that has no matches.
  - Pass: one line names what is empty, one line says why it matters, and one button offers the single next action. Never a bare "No results".
- **X4.** Loading is honest and stable.
  - Measure: throttle to Slow 3G, add API latency, and record.
  - Pass:
    - A skeleton that matches the final layout for predictable content.
    - An in-button spinner replaces the label and keeps the button width.
    - The spinner is delayed 150 ms or held at least 300 ms, so it never flashes.
    - "Loading…" text appears after about 2 s; progress and an honest label after about 10 s.
    - Zero layout shift when content arrives, and `aria-busy` or status text is set.
- **X5.** Errors explain and recover.
  - Measure: go offline and force 400, 401, 403, 404, 429 and 500 responses plus timeouts, using request blocking or mocks.
  - Pass:
    - Each failure says what happened, why if known, and what to do.
    - It offers retry and keeps the user's input.
    - It never shows raw exception text.
    - One failing component does not blank the page.
    - No "Oops" and no exclamation marks.
- **X6.** Success feedback is proportional.
  - Measure: perform each action and note how the result is confirmed.
  - Pass: a visible effect needs no toast. Async or hidden effects get a confirmation. Copy actions swap the label to "Copied" for about 2.5 s. Toasts stack in one corner, pause on hover and focus, and never push content.
- **X7.** Undo comes before confirmation.
  - Measure: delete or archive an item, then attempt an irreversible action.
  - Pass: reversible actions run at once with an Undo toast for 5 to 10 s, or as an optimistic update that rolls back on failure. Irreversible actions ask for confirmation, and high-stakes ones require typing the name. Nothing destructive runs with neither.
- **X8.** Worst-case text does not break the layout.
  - Measure: swap fixtures at the data boundary, never by editing markup, to realistic or schema-maximum values. View them at the component's real container width. Use:
    - `Aleksandra Wiśniewska-Kowalczyk`
    - the 64-character `bartholomew.fitzgerald@northwind-industries-holdings.example.com`
    - a 100+ character name
    - `Benachrichtigungseinstellungen`
    - CJK and RTL names
    - an emoji-first name
    - `Jo` and `J`
  - Pass: no overflow; trailing actions stay reachable; avatars are not squished; initials are correct; every truncated value is readable in full somewhere.
- **X9.** Missing and partial data degrade cleanly.
  - Measure: load a fixture with null optional fields, a 404 avatar URL, a record with only an email and no name, empty strings and arrays, and rows filled to different degrees.
  - Pass: no literal `null`, `undefined` or `NaN`. No orphaned dash or blank line where a field is missing. The avatar falls back to initials. Rows stay aligned.
- **X10.** Numbers, counts and time are formatted correctly.
  - Measure: load a fixture with:
    - counts: 0, 1, 1284, 1000000
    - values: -42.5, `0.1 + 0.2`, 142%
    - locale: de-DE
    - times: "now", a future date, a timezone edge
  - Pass: correct plurals ("1 member"); locale-aware separators through `Intl.*`; no raw floating-point artifacts; progress bars clamp; relative time switches to an absolute date after about a week; numbers are never truncated.
- **X11.** The screen holds up at scale.
  - Measure: load 1,000+ rows and record a scroll. Test exactly the page size and page size + 1.
  - Pass: scrolling stays smooth, with virtualization above about 50 items or pagination. "Showing 40 of 1,284" is correct, and there is no empty page 2.
- **X12.** The layout survives phone width and other environments.
  - Measure: at 320, 375, 768, 1280 and 1920px, plus the real container width, check `scrollWidth > clientWidth` for the document and every element. Repeat at 200% zoom, in dark mode, with `dir="rtl"` and with touch emulation.
  - Pass: no horizontal scroll, overlap or clipped text. Mobile navigation works and touch reaches every action. Content width is capped on wide screens. Fixed bars respect `env(safe-area-inset-*)`.
- **X13.** Forms behave under real use.
  - Measure: enter invalid data, blur, correct it, click submit 10 times fast, and navigate away mid-edit.
  - Pass:
    - Validation runs on blur after the first touch, then on change; never on every keystroke from the start.
    - Errors appear inline next to the field.
    - Submit stays enabled until the request starts, then guards against double submit.
    - Input is preserved on error, and leaving with unsaved changes triggers a warning.
    - An appearing error causes no layout shift: the 1px border is constant and the helper line is reserved.
    - Input height equals the adjacent button height.
- **X14.** Copy is clear.
  - Measure: extract every UI string.
  - Pass:
    - Buttons are specific verbs: "Save changes", not OK, Submit or Continue.
    - One term per concept ("Delete" or "Remove", not both).
    - Link text makes sense on its own, in active voice.
    - Errors read as instructions.
    - Placeholders show a format example, not an instruction.
    - Counts use numerals.
- **X15.** Affordances and state persist.
  - Measure: check that clickable things look clickable. Set a filter, tab or page, then reload, use Back, and open the URL in a new tab. Hover disabled controls. Sign in as a read-only user. Interrupt drags with a second finger, a scroll cancel, or a release outside the control.
  - Pass: the URL restores state. Disabled and permission-limited controls say why. The current location and selection are visible. An interrupted drag leaves the control usable without a reload.

### 2. Hard kills
- The primary task cannot be completed, or user data is lost.
- Realistic worst-case data makes content unreadable, puts an action out of reach, or shows wrong data ("Broken" in break-ui terms).
- A failure shows nothing, shows raw exception text, or blanks the whole interface.
- A destructive action executes with neither confirmation nor undo.
- Horizontal scroll, overlap or clipped primary content at 375px.
- A form discards the user's input on a validation or server error.

### 3. Slop patterns to ban
- Design built only on kind demo data ("Jane Doe, jane@acme.com, 12 members"), or Lorem Ipsum placeholders.
- Nonsense stress data such as "aaaa…" in place of plausible worst cases.
- A generic "No results" with no context.
- "Oops!", "Something went wrong", exclamation marks in errors, or humor on frustration paths.
- OK, Submit and Click here labels; "Enter your email below".
- Celebratory success toasts for a visible effect.
- Confirmation dialogs for reversible actions.
- Spinners that flash, and spinners where a skeleton fits.
- Toasts that shift layout.
- Submit disabled while idle, or a field disabled to signal loading.
- Validation on every keystroke from the start.
- Hardcoded plurals ("1 members").
- Raw `NaN`, `undefined` or `0.30000000000000004`.
- An orphaned dash where a field is missing.
- Fixed-width buttons that overflow when translated.
- Border width that changes on focus or error, and a helper line that collapses when empty.
- A 38px input next to a 44px button.
- An ellipsis with no way to read the full value.
- End-truncated file names and emails that differ only at the end.
- A toast as the only error channel.

### 4. Fix playbook
1. Row overflow:
   - `min-width: 0` on the text column (`minmax(0, 1fr)` in grid).
   - `flex-shrink: 0` on avatars, icons and trailing actions.
   - `overflow-wrap: anywhere` on emails and URLs.
   - `white-space: nowrap; flex-shrink: 0` on badges.
   - `align-items: flex-start` once text can wrap.
2. Truncation, chosen per field: wrap identity fields (2 lines); end-truncate secondary metadata and pair it with `title` or a tooltip plus a full detail view; middle-truncate file names, paths and hashes; use `line-clamp: 2` for card previews; never truncate numbers, amounts or dates.
3. Formatting: `Intl.NumberFormat`, `Intl.PluralRules`, `Intl.DateTimeFormat` and `Intl.RelativeTimeFormat` instead of hand-built strings. Add `font-variant-numeric: tabular-nums` and null guards before rendering.
4. Avatars and initials: build initials from grapheme clusters with `Intl.Segmenter`, using the first and last word and a fallback icon. Fall back to initials on image `onError`. Use `object-fit: cover`, and set fixed dimensions or `aspect-ratio`.
5. Empty state: a heading naming what is empty, one sentence of purpose, and one primary button for the next action.
6. Loading:
   - Skeletons shaped like the final layout.
   - Show the spinner only after 150 ms, or keep it at least 300 ms.
   - In-button spinners replace the label at the same width, with `aria-busy="true"`.
   - Use "Loading…" text past 2 s.
7. Errors:
   - Inline what, why and next step, plus a Retry button.
   - Keep form values on failure.
   - Isolate failures per component so one error does not blank the page.
   - Map status codes: 400 shows field errors, 401 goes to login, 403 explains the permission, 404 shows a not-found state, 429 shows a rate-limit message, 500 offers support.
8. Undo: an optimistic update first (`prev = item.done; item.done = !prev; render(); try { await api.update(item) } catch { item.done = prev; render(); toast({ tone: "error", message: "Couldn't save.", action: { label: "Try again", run: retry } }) }`). Destructive actions get a 5 to 10 s Undo toast that does not dismiss while hovered or focused. Irreversible actions require typing the name to confirm.
9. Stable forms:
   - Keep `border: 1px` in every state, with `outline: 2px solid transparent` at rest.
   - Give the helper container `min-height: 1lh`, and let the error replace the helper.
   - Use one base height (44px) for inputs and buttons.
   - Validate on blur, then on input.
   - Disable submit with a spinner only once the request is in flight.
   - Warn on unsaved changes with `beforeunload` or a router guard.
10. Phone width:
    - Fix the overflowing child instead of adding `overflow-x: hidden` to `body`.
    - Grids: `repeat(auto-fit, minmax(250px, 1fr))`.
    - Use `h-dvh` instead of `h-screen`.
    - Respect `env(safe-area-inset-*)` on fixed and full-bleed elements.
    - Use logical properties (`margin-inline-start`) for RTL.
    - Size buttons by content with `min-width`, never a fixed `width`.
    - Clear drag state on `pointercancel`, `lostpointercapture` and `blur`.

### 5. Source map
**Checks**
- X1: I-PO (sec 2, Flow and hierarchy, Verify), I-AU (P0); the step-count target is ours
- X2: H-IS (eight states), H-SK (8-state demo wrapper), I-PO (Interaction and state), W-VC sec 5
- X3: H-IS (Loading and empty states), H-CO (Empty states), U-BL (Design), I-HA (Empty states), E-CA (Collections)
- X4: H-IS, H-AP (Spinners that flash), H-CO (Loading), E-CA (States), VWG (Typography), I-HA (Loading states), U-FA cat 6
- X5: I-HA (Error Handling; Avoid), H-CO (Error messages; microcopy bans), E-CA (States), VWG (Content & Copy)
- X6: H-MI (silent success; Toast; Copy-to-clipboard), H-AP, H-IS (success state)
- X7: H-IS (Undo over confirm), H-AP, H-MI (Optimistic update), VWG (Navigation & State), U-BL (Interaction)
- X8: E-BU, E-CA (People; Emails; Labels), I-HA (Verify: 100+ chars), VWG (Content Handling)
- X9: E-CA (People; Images; States), E-BU (failure signatures), VWG (Content Handling)
- X10: E-CA (Numbers; Time), E-BU, I-HA (i18n), VWG (Locale & i18n)
- X11: E-CA (Collections), VWG (Performance: virtualize over 50), I-HA (Large datasets)
- X12: W-SK sec 2.3, W-VC sec 4, W-FF (overflow scan), E-BU phase 4, E-CA (Environment), I-AU dim 4, U-BL (safe-area), VWG (Safe Areas & Layout)
- X13: H-IS (Forms; Input field states), H-ST gate 39, H-MI (Form validation), VWG (Forms), I-HA (Form validation; concurrent operations), U-BL
- X14: H-CO (Principles; Buttons), VWG (Content & Copy), H-IS (placeholders show format)
- X15: VWG (Navigation & State), W-VC (Links), I-HA (permission states; interrupted gestures), U-FA cat 5, H-IS (Bans)

**Other sections**
- Hard kills: I-PO (triage 1), E-BU (severity Broken), I-HA, E-CA, VWG (Navigation & State), W-VC (priority matrix)
- Slop patterns: E-BU, H-CO, H-IS (Bans), H-AP, H-MI, H-ST gate 39, I-HA (Avoid), U-FA cat 6
- Fix playbook: E-BU, E-CA, I-HA, H-IS, H-MI, H-AP, U-BL, W-FF (grid), VWG

**Source conflicts (rulings are ours)**
- Destructive actions: baseline-ui demands an AlertDialog for anything destructive or irreversible; Hallmark wants undo for reversible actions; Vercel accepts either confirmation or an undo window. Ruling: undo for reversible actions, confirmation for irreversible ones, never neither.
- Submit state: Vercel keeps submit enabled until the request starts, and Hallmark disables only when the form is known-invalid or in flight. Impeccable disables during loading, and ui-skills requires disabled submits to explain why. Ruling: never disabled at idle; disabling in flight is fine.
- Success: Hallmark's state table includes a success confirmation, while its microinteractions file prefers silent success. Ruling: success must be perceivable, with a toast only when the effect is not visible.
- Overflow: W-FF masks it with `overflow-x: hidden`, while E-BU and Vercel fix the overflowing child. Ruling: masking alone fails.
- List size: Vercel virtualizes above 50 items; break-ui and Impeccable test at 1,000+. Ruling: review the code at 50 and test behavior at 1,000.

---

## 7. Researcher angle (reference-driven proposals)
- **Train taste on real products and take them apart.** Pick the best products that do the same task. Reverse-engineer their motion and interactions, play them in slow motion and frame by frame in the DevTools Animations panel, test gestures on a real phone, and look again the next day with fresh eyes. (E-DE Core philosophy and Debugging; E-ST Debugging)
- **Cite the mechanism, not the vibe, and tie it to a named precedent:**
  - Raycast ships no open or close animation on a palette used 100+ times a day.
  - Sonner uses transitions, not keyframes, so rapid toasts retarget, and it pauses timers when the tab is hidden.
  - Vaul's drag lagged past about 20 items until a parent CSS variable was replaced by a direct transform.
  - Vercel's dashboard tab indicator dropped frames during page loads until it moved to CSS.

  (E-DE, E-AP)
- **Prove a reference applies before proposing it.** Borrow improve-ui's proof gate: a contract, a runtime path and one deterministic correction, then try to falsify each candidate. A reference counts only if it solves the same task under the same constraints (frequency of use, device, data shape). Prefer no recommendation over an unsupported one. (U-IU)
- **Study references at their worst, not in their marketing screenshots.** Demo data is chosen to flatter. Check how the reference handles empty, loading and error states, long names, 1,000 rows, 320px and 200% zoom. Report which findings were seen and which were inferred, and on which device and engine. (E-BU, E-AP hard rule 3, I-HA, I-AU dim 4)
- **Port the mechanism into the product's own system.** Polish is refinement, not concealed redesign. Reuse the existing tokens, primitives and terms, match the mental models of neighboring screens, and state what must be preserved. A focal motion idea must come from this product's own concept, never a generic fade-and-rise. (I-PO, U-IU, I-AN)
