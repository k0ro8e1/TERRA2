# Bundle 1a.1 sourcing brief (shared)

TERRA v2 Stage 1a is a one-region agent-based model of a medieval/early-modern European agrarian economy
(quarterly steps, ~2,000 households, ~6,000 plots, 20 lords), testing whether market dependence emerges from
non-market rules (Brenner). Read the spec first: /home/claude/research/synthesis/terra_stage1a_spec.md
(§1 components, §3 register, §4 patterns).

Your job: find evidenced values ("ev") and defensible prior ranges for the items assigned to you, so they can be
written into the model's parameter register BEFORE any run. For each item:
- a central value and a prior range (min-max, or distribution) in explicit units suited to the model
  (per acre, per household, per quarter/year, per adult-equivalent, etc.);
- the source(s): author, title, year, page/table, or URL; prefer primary or authoritative secondary sources
  (e.g. Campbell, Overton, Allen, Clark, Broadberry et al., Wrigley & Schofield, Laslett, Kosminsky, Postan,
  Hatcher & Bailey, Dyer, Titow, Farmer, Shiel, Rothamsted/Broadbalk, Slicher van Bath, Le Roy Ladurie);
- a confidence tag: A (direct measurement), B (secondary synthesis), C (inferred / analogy);
- whether the plausible range spans more than a factor of 2 (then the model counts it as effectively free);
- English-type vs French-type values where they differ;
- a note on how to map it into the model.
Library books (plain text) are in /home/claude/books/; search them with
  python3 /home/claude/tools/findpage.py <name> "<regex>" [ctx] 2>/dev/null | head -100
(available: brenner_debate, brenner_1986, levine_proletarianization, tilly_coercion, ayres_warr_engine,
gr_entropy_1971, ostrom_uid, wood_origin, others). Use WebSearch/WebFetch for everything else.
No quote over 15 words. Never invent a number: if you cannot find a source, say "NOT FOUND" and propose a
centre with an explicit one-line argument, tagged C (unsourced).
Write a markdown file with one table per group plus a short "flags" section (items not found; disagreements
between sources; anything in the spec that the evidence contradicts). Final reply ≤200 words.
