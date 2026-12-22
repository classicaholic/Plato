# Plato’s Dialogues — Complete Works (TLG 0059)

A corrected TEI P5 XML corpus of all 36 works attributed to Plato (`TLG 0059`), built on the Perseus Digital Library texts (`PerseusDL/canonical-greekLit`, `tlg0059 @ a0ba24d`) and standardized to Perseus canonical filenames. The corpus is enriched with **71,652** John Burnet Oxford Classical Texts (OCT) line milestones, **203** documented core textual corrections across 27 works, and **783** manually audited sections. A companion web edition is available for reading, search, and verification.

- **Corpus & Edition:** [https://www.alexandreia.info/Plato/](https://www.alexandreia.info/Plato/)
- **Editorial Notes:** [https://www.alexandreia.info/Plato/about.html](https://www.alexandreia.info/Plato/about.html) ([한국어](https://www.alexandreia.info/Plato/about_kor.html))
- **Repository:** https://github.com/classicaholic/Plato
- **Publisher:** ALEXANDREIA Press

## Primary Contribution: Textual Corrections & OCT Alignment
- **Textual & TEI XML Corrections:** Applied 203 core textual fixes across 27 works (4 omitted-text restorations, 16 word/spelling errors, 35 diacritical and breathing repairs, 122 proper-noun capitalizations, 3 punctuation fixes, 19 stray character removals, and 4 *Apology* ellipses), together with 511 symbol unifications, 7 missing-space restorations, 9 TEI structural repairs, and 14 XML `<bibl>` citation normalizations. Every modification is logged in each file’s `<revisionDesc>` and documented in `about.html`.
- **Burnet OCT Lineation:** Injected 71,652 `<milestone unit="line" ed="Burnet" n="..."/>` markers across all 36 works (`xml/tlg0059.tlg*.perseus-grc*.xml`) so passages can be cited and verified directly against the standard Oxford edition.
- **Reproducible PDF Audits:** Collated and locked 783 manually verified sections (6,762 lines across 34 works) via contextual anchors in `manual_pdf_overrides.json`, enabling deterministic reproduction with `inject_burnet_lines_to_xml.py`.
- **Canonical Filenames:** Standardized both the corrected XML (`xml/tlg0059.tlg*.perseus-grc*.xml`) and companion HTML (`tlg0059.tlg*.perseus-grc*.html`) files to Perseus canonical identifiers.

## Companion Reading Edition (Secondary)
- **Web Reading Pages:** `index.html`, 36 per-work pages (`tlg0059.tlg*.perseus-grc*.html`), Burnet OCT scan archive (`oct.html`), and bilingual editorial notes (`about.html` / `about_kor.html`).
- **Reading & Analytical Features:** Stephanus/Burnet lineation toggles, critical-apparatus visualization (`<del>`, `<add>`, `<gap>`, `<cit>`, `<l>`), sticky navigation bars for multi-part works, automated page-boundary merging (1,051 merges), and frame-narrative / nested-speech visualization (2,383 nested speeches).
- **Search & Input:** Full-text search across 8,559 Stephanus sections (`search_index.js`), classical citation filtering (178 citations across 39 sources), real-time Greek Beta Code input, and Exact / Lemma search (`/morpheus/lookup` + `diorisis_lemmas.js`, with standalone table fallback on static hosts).
- **Build & Indexing Pipeline:** `inject_burnet_lines_to_xml.py`, `manual_pdf_overrides.json`, `xml_to_html_plato.py`, `build_diorisis_lemmas.py`, `diorisis_lemmas.js`, and `search_index.js` for reproducing the line-numbered XML, HTML pages, and full-text/lemma search indexes.

## Sources & Credits
- **Base Print Edition:** John Burnet (ed.), *Platonis Opera*, Tomi I–V (Oxford: Clarendon Press, 1900–1907); PDF scans via Internet Archive (indexed in `oct.html`).
- **Upstream Digital Source:** Perseus Digital Library (https://www.perseus.tufts.edu/) — [`PerseusDL/canonical-greekLit` (`tlg0059 @ a0ba24d`)](https://github.com/PerseusDL/canonical-greekLit/tree/a0ba24d352ce6fdd1c356ae1e6fdce3bf31221d0/data/tlg0059).

## License & Citation
- **License:** [CC-BY-SA-4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- **Citation:** See [`CITATION.cff`](CITATION.cff) or GitHub’s **Cite this repository** button.

```text
Kim, Byung-hwak. (2026). Plato’s Dialogues - Complete Works: Burnet OCT Line-Numbered TEI P5 XML & Digital Reading Edition (Version 2026.12.22). ALEXANDREIA Press. https://www.alexandreia.info/Plato/