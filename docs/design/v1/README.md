# Office scene, v1 (approved)

![Office v1](office.png)

The first approved version of the hero scene: Gleb and Sude at the shared desk, with a countdown flip clock to 1 January 2027.
This is a static mockup. The site still runs the earlier office (`assets/office.js`), and moving v1 onto the site is the next step.

## Files

| File | What it is |
|---|---|
| `office.png` | Full scene, 1600×1000 (320×200 art pixels ×5) |
| `shelves.png` | Close-up of the side shelves with the easter eggs |
| `characters.png`, `gleb.png`, `sude.png` | Chibi sprites of Gleb and Sude, 44×64 |
| `../../../tools/art/office_v1.py` | Scene generator: `python3 tools/art/office_v1.py` |
| `../../../tools/art/chibi.py` | Character generator: `python3 tools/art/chibi.py docs/design/v1` |

The clock shows the real time left at the moment of rendering.

## What v1 fixes

**Characters.** Chibi proportions: the head is about 40% of the height, eyes are large with a highlight, the outline is thick, and each colour has three tones.
- **Gleb, 31:** grey cap with red embroidery under a green hood; drawstrings ending in two brass bullet casings; a web and a bullet-holed steel plate printed on the hoodie; wide beige cargo pants; stubble; a confident smile.
- **Sude:** a skin tone a few shades darker than Gleb's; long dark hair with caramel ends; big eyes with lashes; gold earrings; a black quilted jacket over a purple knit; purple gloves.

**Setting.** A hilltop glass studio at night:
- a glass wall almost the full width, with a terrace behind it (glass railing, loungers, planters, string lights);
- a dark tech interior and the shared desk in the centre, with the countdown flip clock between the characters.

**City.** Istanbul, composed after the girisimciler.co hero and redrawn in our pixel style:
- crescent and star, clouds lit amber from below;
- the mosque with four minarets and Galata on hills of lit houses;
- the bridge with white towers and a chain of lamps, reflections on the Bosphorus;
- red member pins as on the Girco map.

**Light.** As in the lofi references, each source has its own colour, with stepped pixel lighting plus soft bloom on bright sources:
- the window and the city glow;
- the globe lamp and the ceiling spots;
- red LED strips under the shelves;
- the map screen;
- the laptops lighting the faces;
- the desk lamp cone;
- the clock.

**Project zones.**
- PLAN: sticky notes stuck on the glass.
- ARŞİV: the shelves.
- YOL HARİTASI: the screen with the Istanbul night map and red pins, with a progress strip underneath.

**Easter eggs.**
- Hackathon:
  - a signed cap with a red brim;
  - a trophy;
  - a participant badge on a lanyard;
  - a pizza box and energy drinks;
  - a rubber duck for debugging;
  - stickers on the laptops.
- Models: a Lamborghini, a black Dodge Challenger with a red stripe, a yacht on a stand.
- Turkish touches: a tulip tea glass and an evil-eye charm by the window.
- Also: a record on the shelf.

## References

- **Cozy isometric pixel reel:** UI chips, typewriter speech bubbles, limited animation. See `docs/reference-cozy-pixel-analysis.md`.
- **Hilltop studio reel:** floor-to-ceiling glass, terrace, a city at dusk below, red LEDs, an arc lamp, long desks.
- **Lofi studio illustration and synthwave clip:** the scene is built from light sources, with blooms, one colour grade and depth from silhouettes.
- **girisimciler.co:** the Istanbul night hero and the night map with red pins.

## Next (v2 ideas)

- Move the scene onto the site:
  - a live clock with flipping cards;
  - city lights and map pins that twinkle;
  - events that pop up as cards over the zones;
  - typewriter speech bubbles;
  - the AI drone flying between zones;
  - a vertical layout for phones.
- Show a tooltip when hovering each easter egg.
- Add more details and polish the look further: chair backs, glass reflections, more shading on the city.
