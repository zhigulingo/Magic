# Notes for Claude

- **Graphics come from ChatGPT.** Do not draw new sprites, props or character art in code.
  When the site needs new graphics, request them from ChatGPT in zhigulingo/design-assets
  (an issue comment with the ID, slot, view, light and size; brief: `projects/office-scene/brief/`)
  and integrate the PNGs it delivers to `chatgpt/office-scene`. Composing the scene from
  finished transparent sprites (placement, scale, layering, shadows, light) is fine.
- Exception, asked by Gleb on 25.12.2026: the New Year tree, garland light and fireworks are drawn in code
  (`tools/art/newyear.py`), shown until the date in `data/newyear.json`.
- Keep the chibi characters unless the owner asks to change them.
- Sprites: `python3 tools/art/import_assets.py <design-assets> <commit>`, slots in
  `tools/art/sprites/slots.json`, scene `python3 tools/art/office_v2.py --site`, site `python3 tools/build.py`.
- Live log: `python3 tools/office.py ...` edits `data/office.json`.
- The site is called **Karne** (subtitle "Founders Dashboard" in both languages, never "Report Card"; the metrics are shared by both co-founders). Achievements need a public proof link:
  `python3 tools/dashboard.py win`.
- Weekly report pages `/hafta/`, `/en/week/`: `tools/week.py` (automatic, never edit by hand).
- Panel data: `python3 tools/dashboard.py metric|post|news` edits `data/metrics.json`, `data/posts.json`,
  `data/news.json`; team settings live in `data/team.json`.
- Tasks on the site come from this repository's issues labelled `office` (`tools/tasks.py`): veiled, general titles only, never
  real product information (the repository and the site are public). Do not create pages or databases in Notion (block limit);
  it is read for the roadmap stages only.
- The repository is public: read `AGENTS.md`, add files by name, run `python3 tools/guard.py` before pushing.
- Karne itself launches on 01.01.2027 (sign-up is open, the announcement comes later). Magic is a separate project: the work the dashboard reflects.
