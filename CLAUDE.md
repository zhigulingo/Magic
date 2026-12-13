# Notes for Claude

- **Graphics come from ChatGPT.** Do not draw new sprites, props or character art in code.
  When the site needs new graphics, request them from ChatGPT in zhigulingo/design-assets
  (an issue comment with the ID, slot, view, light and size; brief: `projects/office-scene/brief/`)
  and integrate the PNGs it delivers to `chatgpt/office-scene`. Composing the scene from
  finished transparent sprites (placement, scale, layering, shadows, light) is fine.
- Keep the chibi characters unless the owner asks to change them.
- Sprites: `python3 tools/art/import_assets.py <design-assets> <commit>`, slots in
  `tools/art/sprites/slots.json`, scene `python3 tools/art/office_v2.py --site`, site `python3 tools/build.py`.
- Live log: `python3 tools/office.py ...` edits `data/office.json`.
