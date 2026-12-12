# Office scene, v2: the call

![Office v2](office.png)

A comic split-screen call. Gleb works from **Dahab** and Sude from **Istanbul**. The two rooms are two comic panels cut by a slanted gutter, and the shared desk with the countdown clock runs across the cut. The clock stands right on the seam.

- **Dahab (left, overcast afternoon):**
  - Room: whitewashed walls, a pine wardrobe with the signed hackathon cap and the trophy on top, an AC unit, a dark curtain, a wooden folding stool, white marble tiles, a quartz heater glowing on the floor.
  - View: rain clouds, the red-brown Sinai mountains, the Gulf of Aqaba, white houses, a gold dome and a white minaret, palms.
  - Shelf: creatine, Creed Royal Water, a ribbed glass bottle, sunglasses.
  - Desk: pale oak in an Apple Store style. On it:
    - a Girişimciler Co. thermos, ribbed tea glasses, AirPods on a pink towel;
    - an iPad on its keyboard and the black MacBook;
    - XR glasses, a charger, a lime Spyderco, a red Samsung SSD, glitter pens, a Girişimciler Co. pin.
  - Floor: the green tactical backpack with the I ♥ SG tag, next to the desk.
- **Istanbul (right, night):** the v1 glass studio. It keeps the city, the Bosphorus bridge, Galata, the night-map screen with red pins, the black and red Dodge Challenger and the yacht model. The desk is dark, with a Lamborghini model, a rubber duck, the hackathon badge and a tea glass.

On the site, comic caption boxes show the live local time in each city: `DAHAB 15:55` and `İSTANBUL 16:55`.

Render: `python3 tools/art/office_v2.py` (this file) and `python3 tools/art/office_v2.py --site` (`assets/office-v2.webp` and `.json`).
Characters: `tools/art/chibi.py`. The v1 scene is kept in `docs/design/v1/`.
