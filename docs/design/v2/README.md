# Office scene, v2: the call

![Office v2](office.png)

A comic split-screen call. Gleb works from **Dahab** and Sude from **Istanbul**. The two rooms are two comic panels cut by a slanted gutter, and the shared desk with the countdown clock runs across the cut. The clock stands right on the seam.

- **Dahab (left, overcast afternoon):** Gleb's room has its door open onto a big terrace that runs off to the left.
  - Terrace: a white parapet with a lattice band, a concrete floor, a wooden folding table and chairs, a spray bottle, palm fronds.
  - View over the parapet: rain clouds, the red-brown Sinai mountains, the Gulf of Aqaba, white houses, a gold dome and a white minaret, palms.
  - Room: whitewashed walls, an AC unit, a pine wardrobe with the signed hackathon cap and the trophy on top, white marble tiles, a quartz heater glowing on the floor.
  - Shelf: creatine, Creed Royal Water, a ribbed glass bottle, sunglasses.
  - Desk: pale oak in an Apple Store style. On it:
    - a Girişimciler Co. thermos, ribbed tea glasses, AirPods on a pink towel;
    - an iPad on its keyboard and the black MacBook;
    - XR glasses, a charger, a lime Spyderco, a red Samsung SSD, glitter pens, a Girişimciler Co. pin.
  - Floor: the green tactical backpack with the I ♥ SG tag, next to the desk.
- **Istanbul (right, night):** the v1 glass studio. It keeps the city, the Bosphorus bridge, Galata, the night-map screen with red pins, the black and red Dodge Challenger and the yacht model. The desk is dark, with a Lamborghini model, a rubber duck, the hackathon badge and a tea glass.
  - Sude's university corner:
    - a pennant on the wall and bunting across the top of the glass;
    - under the yacht, a low coffee table with a cold-brew bottle and a salep tin;
    - next to it, a pouf with her university sweatshirt.

    The colours are placeholders (navy and white) until we know her university.

Founder details from the first site:
- Sude co-leads content and community. She has a creator setup: an iPad with a stylus and a sketch, and a phone on a stand showing Instagram with 30K+ followers. A note reading "Önce MVP" sits on her laptop.
- Gleb's MacBook has an "ERRRKEEEK!" sticker.
- The desk front carries a red "Partner · Girişimciler Company" plaque.
- Gleb and Sude take turns saying their lines from the first site ("Merhaba kanka!", "Runway uzun, kahve bol.", …).

The Dahab view has puffy clouds lit from below, two mountain ranges with light and shadow, a glinting sea and houses with windows, water tanks and satellite dishes. The terrace furniture casts shadows.

On the site, comic caption boxes show the live local time in each city: `DAHAB 15:55` and `İSTANBUL 16:55`.

Render: `python3 tools/art/office_v2.py` (this file) and `python3 tools/art/office_v2.py --site` (`assets/office-v2.webp` and `.json`).
Characters: `tools/art/chibi.py`. The v1 scene is kept in `docs/design/v1/`.

## Characters (Girco style)

Gleb and Sude are Girco-style busts (`tools/art/girco.py`) in place of the chibi figures: realistic proportions, 5-tone banded volume, warm outline, drawn at 2.5x the scene density and composited after the upscale. Everything drawn after the chairs (desk, laptops, props) is masked back on top, so they sit behind their desks.
