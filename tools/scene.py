"""Authored vector studio scene for the Yaratıcı Ekip hero.

One drawing vocabulary, two directed compositions (desktop, mobile).
Everything is plain SVG: no filters on large areas, no foreignObject,
so it renders the same in Safari, Chrome and Firefox.

Coordinates: Room.P(u, v, d) maps room space to the canvas.
  u: -1 (left wall) .. 1 (right wall)
  v:  0 (floor) .. 1 (ceiling)
  d:  0 (front cut) .. 1 (back wall)
"""
import math
import random

OUT = "#140f26"        # colored outline
RED = "#E30A17"        # brand red
GOLD = "#FFD76A"
PEACH = "#FF9566"
PINK = "#F16B9A"
LAV = "#9864DF"
VIOLET = "#5835A6"
MID = "#19152D"


def lerp(a, b, t):
    return a + (b - a) * t


def f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


def pts(points):
    return " ".join(f"{f(x)},{f(y)}" for x, y in points)


def poly(points, fill, stroke=None, sw=2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<polygon points="{pts(points)}" fill="{fill}"{s} {extra}/>'


def path(d, fill="none", stroke=None, sw=2, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


class Room:
    def __init__(self, sid, w, h, front, back):
        self.sid = sid
        self.w, self.h = w, h
        self.front, self.back = front, back   # (x0, y0, x1, y1)
        self._n = 0

    def uid(self, name):
        self._n += 1
        return f"{self.sid}-{name}{self._n}"

    def P(self, u, v, d):
        fx0, fy0, fx1, fy1 = self.front
        bx0, by0, bx1, by1 = self.back
        x0, x1 = lerp(fx0, bx0, d), lerp(fx1, bx1, d)
        yf, yc = lerp(fy1, by1, d), lerp(fy0, by0, d)
        return (lerp(x0, x1, (u + 1) / 2), lerp(yf, yc, v))

    def scale(self, d):
        """pixels per room unit-of-height at depth d"""
        return self.P(0, 0, d)[1] - self.P(0, 1, d)[1]

    # quads on the five planes --------------------------------------------
    def back_quad(self, u0, u1, v0, v1, d=1.0):
        P = self.P
        return [P(u0, v0, d), P(u1, v0, d), P(u1, v1, d), P(u0, v1, d)]

    def left_quad(self, d0, d1, v0, v1, u=-1.0):
        P = self.P
        return [P(u, v0, d0), P(u, v0, d1), P(u, v1, d1), P(u, v1, d0)]

    def right_quad(self, d0, d1, v0, v1, u=1.0):
        P = self.P
        return [P(u, v0, d0), P(u, v0, d1), P(u, v1, d1), P(u, v1, d0)]

    def floor_quad(self, u0, u1, d0, d1, v=0.0):
        P = self.P
        return [P(u0, v, d0), P(u1, v, d0), P(u1, v, d1), P(u0, v, d1)]

    def box(self, u0, u1, v0, v1, d0, d1, front, top, side, stroke=OUT, sw=2.2):
        """Solid box; draws the faces visible from the camera."""
        P = self.P
        out = []
        ucenter = (u0 + u1) / 2
        if ucenter < 0:   # right side face visible
            out.append(poly([P(u1, v0, d0), P(u1, v0, d1), P(u1, v1, d1), P(u1, v1, d0)], side, stroke, sw))
        elif u0 > 0:
            out.append(poly([P(u0, v0, d0), P(u0, v0, d1), P(u0, v1, d1), P(u0, v1, d0)], side, stroke, sw))
        out.append(poly([P(u0, v1, d0), P(u1, v1, d0), P(u1, v1, d1), P(u0, v1, d1)], top, stroke, sw))
        out.append(poly([P(u0, v0, d0), P(u1, v0, d0), P(u1, v1, d0), P(u0, v1, d0)], front, stroke, sw))
        return "".join(out)


# ---------------------------------------------------------------------------
# helpers for characters
def cel(room, d, base, shade, dx, dy, sw=3.2, stroke=OUT):
    """Cel shading: shadow crescent where the base shape is shifted away."""
    cid = room.uid("c")
    return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
            f'<path d="{d}" fill="{shade}"/>'
            f'<path d="{d}" fill="{base}" transform="translate({dx} {dy})" clip-path="url(#{cid})"/>'
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')


def limb(points, w, color, shade=None, stroke=OUT):
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in points)
    s = (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w + 6}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    if shade:
        s += f'<path d="{d}" fill="none" stroke="{shade}" stroke-width="{w * 0.32}" stroke-linecap="round" stroke-linejoin="round" transform="translate({-w * 0.28} {w * 0.22})" opacity=".9"/>'
    return s


SKIN = "#f4c8a6"
SKIN_SH = "#d99a7e"
SKIN_DK = "#b8746a"


def gleb_body(room):
    """Gleb, seated, 3/4 view facing right: green hoodie with the hood up over a
    washed grey cap, light-brown hair, wide grin and a wink."""
    G, Gs, Gl, Gd = "#6f8a45", "#4b5f2e", "#8fab5f", "#3a4a24"
    CAP, CAPs, CAPl = "#4d4c55", "#35343c", "#6b6a74"
    HAIR = "#9a7452"
    s = []
    # oversized hoodie torso
    torso = "M -124 30 C -132 -40 -128 -104 -102 -136 C -82 -160 -44 -170 0 -170 C 46 -170 86 -162 106 -138 C 130 -108 134 -40 128 30 Z"
    s.append(cel(room, torso, G, Gs, 16, -4, 3.6))
    for d_ in ["M -102 -134 C -110 -100 -114 -60 -112 -20", "M 106 -136 C 116 -100 118 -64 118 -24",
               "M -62 -96 C -54 -70 -60 -40 -68 -10", "M 58 -112 C 70 -84 64 -50 70 -16",
               "M -20 -60 C -6 -52 10 -52 24 -62"]:
        s.append(path(d_, stroke=Gd, sw=2.4))
    s.append(path("M -96 -126 C -100 -96 -104 -60 -104 -30", stroke=Gl, sw=3, extra='opacity=".55"'))
    # hood up: back mass framing the head, falling onto the shoulders
    hood = ("M -64 -236 C -74 -312 -28 -352 16 -350 C 64 -350 100 -310 94 -250 "
            "C 92 -214 86 -184 76 -156 C 40 -146 -40 -146 -76 -154 C -70 -184 -64 -210 -64 -236 Z")
    s.append(cel(room, hood, G, Gs, 12, -2, 3.4))
    s.append(path("M -40 -160 C -20 -150 22 -150 44 -160 C 24 -170 -20 -170 -40 -160 Z", fill=Gd))
    # neck
    s.append(path("M -14 -196 L -13 -160 C -4 -152 10 -152 19 -160 L 20 -196 Z", fill=SKIN_SH, stroke=OUT, sw=2.6))
    # drawstrings
    s.append(path("M -12 -156 C -16 -136 -12 -120 -15 -98", stroke="#e8d29a", sw=4))
    s.append(path("M 16 -156 C 20 -136 16 -122 19 -96", stroke="#e8d29a", sw=4))
    s.append('<rect x="-19" y="-100" width="8" height="12" rx="2" fill="#c9b27a" stroke="#140f26" stroke-width="1.6"/>')
    s.append('<rect x="15" y="-98" width="8" height="12" rx="2" fill="#c9b27a" stroke="#140f26" stroke-width="1.6"/>')
    # face (slimmer jaw, defined nose)
    face = ("M -30 -258 C -32 -292 -4 -306 22 -304 C 52 -302 70 -282 68 -252 C 67 -234 64 -220 57 -208 "
            "C 47 -192 31 -184 14 -184 C -6 -184 -22 -196 -28 -216 C -32 -230 -31 -244 -30 -258 Z")
    s.append(cel(room, face, SKIN, SKIN_SH, 12, -2, 3.2))
    # light-brown hair peeking under the cap
    s.append(path("M -26 -262 C -20 -274 -6 -276 4 -270 C 10 -280 26 -280 34 -270 L 36 -262 C 24 -266 8 -262 -4 -258 C -12 -262 -20 -262 -26 -256 Z",
                  fill=HAIR, stroke=OUT, sw=2.4))
    # washed grey cap, brim to the front-right
    crown = "M -34 -268 C -36 -314 0 -334 28 -332 C 58 -330 78 -306 76 -272 C 50 -278 -6 -278 -34 -268 Z"
    s.append(cel(room, crown, CAP, CAPs, 8, 4, 3.2))
    for d_ in ["M -14 -320 C -10 -300 -10 -286 -12 -276", "M 30 -330 C 32 -310 32 -292 30 -278",
               "M -26 -296 C -10 -300 6 -302 20 -300"]:
        s.append(path(d_, stroke=CAPl, sw=2, extra='opacity=".7"'))
    s.append(path("M 34 -300 C 40 -304 46 -298 52 -302 C 58 -306 62 -300 68 -302", stroke=RED, sw=3.2))  # embroidery, unreadable
    s.append(f'<circle cx="22" cy="-333" r="4" fill="{CAPs}" stroke="{OUT}" stroke-width="1.6"/>')
    brim = "M 40 -278 C 70 -284 104 -280 118 -268 C 106 -256 72 -258 42 -262 Z"
    s.append(cel(room, brim, CAPs, "#25242b", 0, 4, 3))
    s.append(path("M 48 -272 C 76 -276 100 -272 110 -266", stroke=CAPl, sw=1.8, extra='opacity=".7"'))
    # hood rim over the cap
    s.append(path("M -58 -226 C -70 -300 -24 -344 18 -342 C 56 -342 84 -318 90 -288", stroke=OUT, sw=17))
    s.append(path("M -58 -226 C -70 -300 -24 -344 18 -342 C 56 -342 84 -318 90 -288", stroke=Gl, sw=11))
    s.append(path("M -50 -240 C -58 -290 -24 -330 16 -332", stroke=G, sw=4, extra='opacity=".8"'))
    # face: wide grin, winking at Sude
    s.append(path("M 8 -258 C 14 -264 24 -264 31 -259", stroke="#5a4030", sw=3.6))
    s.append(path("M 42 -260 C 48 -264 55 -263 60 -258", stroke="#5a4030", sw=3.4))
    s.append(path("M 13 -244 Q 21 -251 29 -244", stroke="#1d1520", sw=3.2))           # wink
    s.append(path("M 14 -241 L 11 -238 M 28 -241 L 31 -238", stroke="#1d1520", sw=1.8))
    s.append('<ellipse cx="51" cy="-245" rx="3.8" ry="5.2" fill="#3b2a22"/><circle cx="52.4" cy="-247" r="1.3" fill="#fff"/>')
    s.append(path("M 55 -242 C 63 -230 62 -222 53 -219", stroke=SKIN_DK, sw=2.6))
    s.append(path("M 22 -212 C 28 -194 50 -192 58 -210 C 46 -206 34 -206 22 -212 Z", fill="#7a2a33", stroke=OUT, sw=2.4))
    s.append(path("M 25 -211 C 35 -207 47 -207 56 -210 L 54 -204 C 45 -202 34 -202 27 -206 Z", fill="#fff"))
    s.append(path("M 18 -214 C 16 -218 17 -222 20 -224 M 60 -212 C 63 -216 62 -220 60 -222", stroke=SKIN_DK, sw=2))
    s.append('<ellipse cx="12" cy="-224" rx="9" ry="4.5" fill="#e88a80" opacity=".45"/>')
    s.append('<ellipse cx="60" cy="-226" rx="5" ry="3" fill="#e88a80" opacity=".35"/>')
    # cool rim light from the laptop screen
    return "".join(s)


def gleb_arms(room):
    G, Gs = "#6f8a45", "#4b5f2e"
    s = []
    s.append(limb([(-108, -120), (-130, -60), (-112, -8), (-30, 6)], 44, G, Gs))
    s.append(limb([(100, -128), (130, -64), (132, -20), (196, -12)], 44, G, Gs))
    s.append(path("M -40 -14 L -34 26", stroke=Gs, sw=4))
    s.append(path("M 186 -36 L 190 6", stroke=Gs, sw=4))
    s.append(f'<ellipse cx="-14" cy="8" rx="17" ry="12" fill="{SKIN}" stroke="{OUT}" stroke-width="2.8"/>')
    s.append(f'<ellipse cx="210" cy="-8" rx="17" ry="12" fill="{SKIN}" stroke="{OUT}" stroke-width="2.8"/>')
    s.append(path("M 202 -16 L 214 -16 M 204 -9 L 218 -9", stroke=SKIN_SH, sw=2))
    return "".join(s)


def sude_body(room):
    """Sude, standing behind the desk, 3/4 view facing left: long dark hair with a
    caramel ombre and middle part, nose ring, black coat over a purple knit,
    winking and making a finger heart."""
    COAT, COATs, COATl = "#2d2836", "#1a1620", "#4a4258"
    KNIT, KNITs = "#6b3a9c", "#4c2873"
    gid = room.uid("hair")
    s = [f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#33201c"/><stop offset=".5" stop-color="#3d241d"/>'
         f'<stop offset=".8" stop-color="#8a4f30"/><stop offset="1" stop-color="#b9794a"/></linearGradient></defs>']
    HAIR, HAIRs = f"url(#{gid})", "#1e120f"
    # long hair, back mass (ombre ends)
    back = ("M -76 -290 C -92 -350 -40 -392 8 -390 C 62 -390 98 -350 90 -292 C 88 -230 100 -150 84 -60 "
            "C 56 -48 24 -54 4 -62 L -46 -62 C -70 -58 -86 -74 -84 -116 C -82 -170 -72 -232 -76 -290 Z")
    s.append(cel(room, back, HAIR, HAIRs, -10, 0, 3.2))
    # open black coat
    torso = "M -102 30 C -108 -50 -104 -134 -88 -176 C -76 -204 -44 -214 0 -214 C 44 -214 78 -204 90 -178 C 106 -138 110 -50 104 30 Z"
    s.append(cel(room, torso, COAT, COATs, -16, -4, 3.6))
    # purple knit V-neck under the coat
    s.append(path("M -40 -210 L 40 -210 L 28 30 L -28 30 Z", fill=KNIT, stroke=OUT, sw=2.6))
    for x in (-24, -8, 8, 24):
        s.append(path(f"M {x} -150 L {x * 1.1:.0f} 20", stroke=KNITs, sw=2, extra='opacity=".7"'))
    s.append(path("M -16 -250 L -15 -206 C -6 -198 8 -198 16 -206 L 17 -250 Z", fill=SKIN_SH, stroke=OUT, sw=2.6))
    s.append(path("M -26 -212 L 0 -160 L 26 -212 Z", fill=SKIN, stroke=OUT, sw=2.4))
    s.append(path("M -26 -212 L 0 -160 L 26 -212", stroke=KNITs, sw=5))
    # coat lapels, rim light
    s.append(path("M -44 -210 L -16 -120 L -20 -40 L -70 -160 Z", fill=COATl, stroke=OUT, sw=2.6))
    s.append(path("M 44 -210 L 16 -120 L 20 -40 L 70 -160 Z", fill=COATs, stroke=OUT, sw=2.6))
    s.append(path("M -90 -168 C -98 -120 -100 -60 -98 0", stroke="#8a7ab8", sw=3, extra='opacity=".55"'))
    # head
    face = ("M 32 -306 C 34 -342 8 -360 -18 -358 C -48 -356 -66 -334 -64 -304 C -63 -286 -58 -272 -50 -262 "
            "C -40 -248 -26 -242 -10 -242 C 8 -242 24 -252 30 -270 C 34 -282 33 -294 32 -306 Z")
    s.append(cel(room, face, SKIN, SKIN_SH, -12, -2, 3.2))
    # middle part: two curtains
    left = ("M -12 -378 C -50 -376 -78 -346 -74 -302 C -72 -286 -70 -270 -66 -256 "
            "C -62 -288 -50 -320 -22 -342 C -18 -354 -15 -366 -12 -378 Z")
    right = ("M -12 -378 C 26 -380 50 -346 46 -300 C 44 -258 50 -196 60 -124 "
             "C 72 -166 72 -232 64 -272 C 58 -304 40 -334 -6 -346 Z")
    s.append(cel(room, right, HAIR, HAIRs, -8, 4, 3))
    s.append(cel(room, left, HAIR, HAIRs, 6, 4, 3))
    s.append(path("M -70 -280 C -82 -236 -82 -186 -72 -132 C -62 -150 -60 -214 -62 -262 Z", fill=HAIR, stroke=OUT, sw=2.6))
    s.append(path("M -12 -376 C 10 -372 30 -356 38 -330 M -16 -372 C -40 -366 -60 -344 -64 -316", stroke="#6a4232", sw=2.2))
    s.append(f'<circle cx="31" cy="-258" r="5" fill="none" stroke="#d8d8e4" stroke-width="2.4"/>')
    # face: wink and a small smile
    s.append(path("M -22 -306 C -14 -311 -5 -310 2 -305", stroke=HAIRs, sw=4))
    s.append(path("M -54 -304 C -49 -308 -43 -308 -38 -304", stroke=HAIRs, sw=3.6))
    s.append(path("M -18 -291 Q -10 -297 -2 -291", stroke="#1d1520", sw=3.2))        # wink
    s.append(path("M -18 -289 L -21 -286 M -2 -289 L 1 -286", stroke="#1d1520", sw=1.8))
    s.append('<ellipse cx="-43" cy="-291" rx="3.8" ry="5.2" fill="#2a1a16"/><circle cx="-44.4" cy="-293" r="1.3" fill="#fff"/>')
    s.append(path("M -46 -297 L -52 -300", stroke="#1d1520", sw=2))
    s.append(path("M -48 -286 C -56 -276 -55 -270 -47 -268", stroke=SKIN_DK, sw=2.6))
    s.append(f'<circle cx="-50" cy="-268" r="3.2" fill="none" stroke="#e6e6ee" stroke-width="1.8"/>')   # nose ring
    s.append(path("M -20 -257 C -28 -251 -38 -252 -42 -258", stroke="#a8404e", sw=3))
    s.append(path("M -18 -260 C -16 -257 -16 -254 -18 -252", stroke=SKIN_DK, sw=2))
    s.append('<ellipse cx="-4" cy="-270" rx="9" ry="4.5" fill="#e88a80" opacity=".42"/>')
    # warm rim light from the desk lamp
    # far arm resting down towards the desk
    s.append(limb([(84, -176), (96, -96), (70, -20)], 38, COAT, COATs))
    s.append(f'<ellipse cx="70" cy="-14" rx="14" ry="11" fill="{SKIN}" stroke="{OUT}" stroke-width="2.8"/>')
    # near arm: finger heart at chest height
    s.append(limb([(-86, -178), (-106, -100), (-58, -138)], 38, COAT, COATs))
    s.append(f'<path d="M -58 -126 C -72 -128 -74 -146 -62 -152 C -52 -158 -40 -152 -40 -140 C -40 -128 -48 -124 -58 -126 Z" fill="{SKIN}" stroke="{OUT}" stroke-width="2.8"/>')
    s.append(f'<path d="M -54 -150 L -46 -172 M -44 -152 L -54 -170" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>'
             f'<path d="M -54 -150 L -46 -172 M -44 -152 L -54 -170" stroke="{SKIN}" stroke-width="4.4" stroke-linecap="round"/>')
    s.append(f'<path class="heart" d="M -50 -186 C -58 -194 -68 -188 -64 -180 L -50 -168 L -36 -180 C -32 -188 -42 -194 -50 -186 Z" fill="{RED}" stroke="{OUT}" stroke-width="2.2"/>')
    return "".join(s)


# ---------------------------------------------------------------------------
def skyline(room, quad, seed=3):
    """Night view through the window: sky, Istanbul-like silhouette, bridge."""
    # quad from back_quad: [bl, br, tr, tl]
    bl, br, tr, tl = quad
    x0, x1 = tl[0], tr[0]
    yt, yb = tl[1], bl[1]
    w, h = x1 - x0, yb - yt
    rnd = random.Random(seed)
    gid = room.uid("sky")
    cid = room.uid("win")
    s = [f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="#1b1640"/><stop offset=".55" stop-color="#3b2a86"/>'
         f'<stop offset=".85" stop-color="#7a4cc0"/><stop offset="1" stop-color="#c56aa8"/></linearGradient>'
         f'<clipPath id="{cid}"><rect x="{f(x0)}" y="{f(yt)}" width="{f(w)}" height="{f(h)}"/></clipPath></defs>']
    s.append(f'<g clip-path="url(#{cid})">')
    s.append(f'<rect x="{f(x0)}" y="{f(yt)}" width="{f(w)}" height="{f(h)}" fill="url(#{gid})"/>')
    for _ in range(int(w * h / 1400)):
        sx, sy = x0 + rnd.random() * w, yt + rnd.random() * h * 0.55
        r = rnd.choice([0.9, 1.1, 1.4, 2])
        s.append(f'<circle cx="{f(sx)}" cy="{f(sy)}" r="{r}" fill="{GOLD if r > 1.5 else "#f6eaff"}" opacity="{rnd.choice([.5, .7, .9])}"/>')
    # far hills / water
    base = yt + h * 0.78
    s.append(path(f"M {f(x0)} {f(base)} " + " ".join(
        f"L {f(x0 + w * i / 12)} {f(base - h * (0.04 + 0.03 * math.sin(i * 1.7)))}" for i in range(13)) +
        f" L {f(x1)} {f(yb)} L {f(x0)} {f(yb)} Z", fill="#2a1f55"))
    # skyline with domes and minarets (generic, not a specific landmark)
    sil = []
    x = x0
    while x < x1:
        bw = w * rnd.uniform(0.035, 0.08)
        bh = h * rnd.uniform(0.06, 0.2)
        sil.append((x, bw, bh))
        x += bw * rnd.uniform(0.75, 1.0)
    s.append(f'<g fill="#1a1436">')
    for (bx, bw, bh) in sil:
        s.append(f'<rect x="{f(bx)}" y="{f(base - bh + h * .04)}" width="{f(bw)}" height="{f(bh + h)}"/>')
    domes = [0.22, 0.63]
    for dx in domes:
        cx = x0 + w * dx
        r = w * 0.06
        s.append(f'<path d="M {f(cx - r)} {f(base - h * .1)} A {f(r)} {f(r * .9)} 0 0 1 {f(cx + r)} {f(base - h * .1)} Z"/>')
        s.append(f'<rect x="{f(cx - r)}" y="{f(base - h * .1)}" width="{f(2 * r)}" height="{f(h * .2)}"/>')
        for mx in (cx - r * 1.5, cx + r * 1.5):
            s.append(f'<rect x="{f(mx - 2.5)}" y="{f(base - h * .32)}" width="5" height="{f(h * .4)}"/>'
                     f'<path d="M {f(mx - 3.5)} {f(base - h * .32)} L {f(mx)} {f(base - h * .38)} L {f(mx + 3.5)} {f(base - h * .32)} Z"/>')
    s.append("</g>")
    # lit windows
    for (bx, bw, bh) in sil:
        for _ in range(rnd.randint(0, 3)):
            wx = bx + rnd.uniform(.15, .75) * bw
            wy = base - bh + h * .04 + rnd.uniform(.15, .8) * bh
            s.append(f'<rect x="{f(wx)}" y="{f(wy)}" width="3" height="3.4" fill="{rnd.choice([GOLD, PEACH, "#ffe9b0"])}" opacity=".9"/>')
    # suspension bridge with lights
    by = base + h * .08
    s.append(path(f"M {f(x0)} {f(by)} L {f(x1)} {f(by)}", stroke="#120d28", sw=4))
    t1, t2 = x0 + w * .3, x0 + w * .78
    for tx in (t1, t2):
        s.append(f'<rect x="{f(tx - 3)}" y="{f(by - h * .2)}" width="6" height="{f(h * .2)}" fill="#120d28"/>')
    s.append(path(f"M {f(x0)} {f(by - h * .1)} Q {f((x0 + t1) / 2)} {f(by - 2)} {f(t1)} {f(by - h * .19)} "
                  f"Q {f((t1 + t2) / 2)} {f(by - 4)} {f(t2)} {f(by - h * .19)} Q {f((t2 + x1) / 2)} {f(by - 2)} {f(x1)} {f(by - h * .1)}",
                  stroke=PINK, sw=1.6, extra='opacity=".85"'))
    for i in range(26):
        lx = x0 + w * (i + .5) / 26
        s.append(f'<circle cx="{f(lx)}" cy="{f(by - 1)}" r="1.5" fill="{GOLD}"/>')
    # water reflection
    s.append(f'<rect x="{f(x0)}" y="{f(by + 3)}" width="{f(w)}" height="{f(yb - by)}" fill="#160f30"/>')
    for i in range(14):
        ry = by + 8 + rnd.random() * (yb - by - 10)
        rx = x0 + rnd.random() * w
        s.append(f'<rect x="{f(rx)}" y="{f(ry)}" width="{f(rnd.uniform(8, 26))}" height="1.6" fill="{rnd.choice([PINK, GOLD, LAV])}" opacity=".5"/>')
    s.append("</g>")
    # frame + mullions + sill
    s.append(poly(quad, "none", OUT, 6))
    s.append(poly(quad, "none", "#3b3160", 2.5))
    mx = (x0 + x1) / 2
    s.append(path(f"M {f(mx)} {f(yt)} L {f(mx)} {f(yb)}", stroke="#2a2346", sw=7))
    s.append(path(f"M {f(x0)} {f(yt + h * .38)} L {f(x1)} {f(yt + h * .38)}", stroke="#2a2346", sw=5))
    s.append(f'<rect x="{f(x0 - 10)}" y="{f(yb)}" width="{f(w + 20)}" height="10" rx="2" fill="#3a2f5e" stroke="{OUT}" stroke-width="2.4"/>')
    # reflection streaks on the glass
    s.append(path(f"M {f(x0 + w * .08)} {f(yt + h * .7)} L {f(x0 + w * .2)} {f(yt + h * .1)}", stroke="#fff", sw=5, extra='opacity=".06"'))
    s.append(path(f"M {f(x0 + w * .58)} {f(yt + h * .9)} L {f(x0 + w * .7)} {f(yt + h * .45)}", stroke="#fff", sw=8, extra='opacity=".05"'))
    return "".join(s)


def shelf_unit(room, u0, u1, v0, v1, d=1.0, seed=7):
    """Back-wall shelving with books, vinyl, a camera, plants and framed work."""
    P = room.P
    rnd = random.Random(seed)
    s = []
    rows = 3
    s.append(poly(room.back_quad(u0, u1, v0, v1, d), "#2c2448", OUT, 2.6))
    for r in range(rows + 1):
        vv = lerp(v0, v1, r / rows)
        a, b = P(u0, vv, d), P(u1, vv, d)
        s.append(f'<rect x="{f(a[0] - 4)}" y="{f(a[1] - 5)}" width="{f(b[0] - a[0] + 8)}" height="9" rx="2" fill="#6b4a3a" stroke="{OUT}" stroke-width="2.2"/>')
    for r in range(rows):
        vb, vt = lerp(v0, v1, r / rows), lerp(v0, v1, (r + 1) / rows)
        yb, yt = P(u0, vb, d)[1] - 5, P(u0, vt, d)[1] + 4
        x, xe = P(u0, vb, d)[0] + 6, P(u1, vb, d)[0] - 6
        kind = ["books", "mixed", "books"][r]
        while x < xe - 10:
            choice = rnd.random()
            if kind == "mixed" and choice < .25 and xe - x > 50:
                # small plant
                pw = 34
                s.append(f'<rect x="{f(x + 4)}" y="{f(yb - 22)}" width="{pw - 8}" height="22" rx="3" fill="#b8653f" stroke="{OUT}" stroke-width="2"/>')
                for k in range(5):
                    ang = -150 + k * 30
                    lx = x + pw / 2 + math.cos(math.radians(ang)) * 20
                    ly = yb - 22 + math.sin(math.radians(ang)) * 22
                    s.append(path(f"M {f(x + pw / 2)} {f(yb - 20)} Q {f((x + pw / 2 + lx) / 2)} {f(ly + 4)} {f(lx)} {f(ly)}", stroke="#5fa35a", sw=5))
                x += pw + 4
            elif kind == "mixed" and choice < .5 and xe - x > 46:
                # framed picture leaning
                fh = (yb - yt) * .8
                s.append(f'<rect x="{f(x)}" y="{f(yb - fh)}" width="{f(fh * .8)}" height="{f(fh)}" fill="#f3e3c8" stroke="{OUT}" stroke-width="2.2"/>')
                s.append(f'<rect x="{f(x + 5)}" y="{f(yb - fh + 5)}" width="{f(fh * .8 - 10)}" height="{f(fh - 10)}" fill="{rnd.choice([VIOLET, "#2b4d6e", "#7a2a3a"])}"/>')
                s.append(f'<circle cx="{f(x + fh * .4)}" cy="{f(yb - fh * .55)}" r="{f(fh * .18)}" fill="{rnd.choice([GOLD, PEACH, PINK])}"/>')
                x += fh * .8 + 6
            elif kind == "mixed" and choice < .7 and xe - x > 50:
                # vinyl sleeves
                vh = (yb - yt) * .85
                for k in range(3):
                    s.append(f'<rect x="{f(x + k * 5)}" y="{f(yb - vh)}" width="{f(vh)}" height="{f(vh)}" fill="{rnd.choice([RED, "#f3e3c8", "#2b4d6e", PEACH])}" stroke="{OUT}" stroke-width="2"/>')
                s.append(f'<circle cx="{f(x + 10 + vh / 2)}" cy="{f(yb - vh / 2)}" r="{f(vh * .3)}" fill="#151020" stroke="{OUT}" stroke-width="1.5"/>')
                x += vh + 18
            else:
                bw = rnd.uniform(9, 16)
                bh = (yb - yt) * rnd.uniform(.6, .95)
                lean = rnd.random() < .12
                col = rnd.choice(["#7a2a3a", "#2b4d6e", "#c98a3c", "#4b5f2e", "#5d4a86", "#d9c7a4", RED, "#3a6a6a"])
                tr = f' transform="rotate(10 {f(x)} {f(yb)})"' if lean else ""
                s.append(f'<rect x="{f(x)}" y="{f(yb - bh)}" width="{f(bw)}" height="{f(bh)}" fill="{col}" stroke="{OUT}" stroke-width="1.8"{tr}/>')
                s.append(f'<rect x="{f(x + 2)}" y="{f(yb - bh * .8)}" width="{f(bw - 4)}" height="2.4" fill="#fff" opacity=".35"{tr}/>')
                x += bw + (6 if lean else 0.5)
    return "".join(s)


def storyboard(room, d0, d1, v0, v1, seed=11):
    """Content-plan board on the left wall: colored columns of cards, no text."""
    P = room.P
    rnd = random.Random(seed)
    s = [poly(room.left_quad(d0, d1, v0, v1), "#efe4cf", OUT, 3)]
    s.append(poly(room.left_quad(d0, d1, v1 - .045, v1), "#d9cdb5"))
    cols = 4
    colors = ["#5fa35a", "#4a8fd8", "#e2a03a", RED]
    for c in range(cols):
        da, db = lerp(d0, d1, (c + .08) / cols), lerp(d0, d1, (c + .92) / cols)
        s.append(poly(room.left_quad(da, db, v1 - .07, v1 - .03, -0.995), colors[c]))
        n = rnd.randint(2, 4)
        for k in range(n):
            vt = v1 - .1 - k * .085
            vb = vt - .065
            if vb < v0 + .02:
                break
            q = room.left_quad(da + .004, db - .004, vb, vt, -0.99)
            s.append(poly(q, rnd.choice(["#fff7e6", "#ffe9a8", "#ffd6dc", "#d8ecff"]), OUT, 1.4))
            # scribble lines (no readable text)
            for ln in range(2):
                vv = vt - .02 - ln * .018
                a = P(-0.99, vv, da + .01)
                b = P(-0.99, vv, lerp(da + .01, db - .01, rnd.uniform(.4, .9)))
                s.append(path(f"M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}", stroke="#8a7f9c", sw=1.6))
    # pins and a red string linking two cards
    a = P(-0.99, v1 - .14, lerp(d0, d1, .15))
    b = P(-0.99, v1 - .23, lerp(d0, d1, .62))
    s.append(path(f"M {f(a[0])} {f(a[1])} Q {f((a[0] + b[0]) / 2)} {f(max(a[1], b[1]) + 14)} {f(b[0])} {f(b[1])}", stroke=RED, sw=1.8))
    for p_ in (a, b):
        s.append(f'<circle cx="{f(p_[0])}" cy="{f(p_[1])}" r="3.2" fill="{RED}" stroke="{OUT}" stroke-width="1.2"/>')
    return "".join(s)


def ring_light(room, u, d, v_top, scale=1.0):
    P = room.P
    base = P(u, 0, d)
    top = P(u, v_top, d)
    k = room.scale(d) / 900 * scale
    s = []
    for dx in (-40, 0, 40):
        s.append(path(f"M {f(base[0] + dx * k)} {f(base[1] + (6 if dx else 0) * k)} L {f(base[0])} {f(base[1] - 60 * k)}", stroke="#1e1a2c", sw=4 * k + 1))
    s.append(path(f"M {f(base[0])} {f(base[1] - 60 * k)} L {f(top[0])} {f(top[1])}", stroke="#1e1a2c", sw=5 * k + 1))
    r = 46 * k
    s.append(f'<circle cx="{f(top[0])}" cy="{f(top[1] - r)}" r="{f(r)}" fill="none" stroke="{OUT}" stroke-width="{f(18 * k + 3)}"/>')
    s.append(f'<circle cx="{f(top[0])}" cy="{f(top[1] - r)}" r="{f(r)}" fill="none" stroke="#fff4e6" stroke-width="{f(13 * k)}"/>')
    s.append(f'<circle cx="{f(top[0])}" cy="{f(top[1] - r)}" r="{f(r)}" fill="none" stroke="#fff" stroke-width="{f(30 * k)}" opacity=".12"/>')
    s.append(f'<rect x="{f(top[0] - 9 * k)}" y="{f(top[1] - r - 16 * k)}" width="{f(18 * k)}" height="{f(30 * k)}" rx="{f(3 * k)}" fill="#26213a" stroke="{OUT}" stroke-width="2"/>')
    return "".join(s)


def monstera(room, u, d, size=1.0, seed=5):
    P = room.P
    rnd = random.Random(seed)
    x, y = P(u, 0, d)
    k = room.scale(d) / 900 * size
    s = [f'<path d="M {f(x - 40 * k)} {f(y - 90 * k)} L {f(x + 40 * k)} {f(y - 90 * k)} L {f(x + 32 * k)} {f(y)} L {f(x - 32 * k)} {f(y)} Z" fill="#c0603a" stroke="{OUT}" stroke-width="2.6"/>',
         f'<rect x="{f(x - 44 * k)}" y="{f(y - 100 * k)}" width="{f(88 * k)}" height="{f(16 * k)}" rx="{f(4 * k)}" fill="#d8774c" stroke="{OUT}" stroke-width="2.4"/>']
    leaves = []
    for i in range(8):
        ang = math.radians(-160 + i * 20 + rnd.uniform(-6, 6))
        L = rnd.uniform(150, 230) * k
        lx, ly = x + math.cos(ang) * L * .8, y - 100 * k + math.sin(ang) * L
        leaves.append((ang, lx, ly, rnd.uniform(34, 46) * k))
    for ang, lx, ly, r in sorted(leaves, key=lambda t: -t[2]):
        s.append(path(f"M {f(x)} {f(y - 96 * k)} Q {f((x + lx) / 2)} {f(ly + 30 * k)} {f(lx)} {f(ly)}", stroke="#2f6a3a", sw=3.4 * k + 1))
        rot = math.degrees(ang) + 90
        s.append(f'<g transform="translate({f(lx)} {f(ly)}) rotate({f(rot)})">'
                 f'<path d="M 0 {f(r)} C {f(-r * 1.1)} {f(r * .6)} {f(-r * 1.0)} {f(-r * .9)} 0 {f(-r * 1.1)} C {f(r * 1.0)} {f(-r * .9)} {f(r * 1.1)} {f(r * .6)} 0 {f(r)} Z" fill="#3f8f4c" stroke="{OUT}" stroke-width="2.4"/>'
                 f'<path d="M 0 {f(r)} L 0 {f(-r * .9)}" stroke="#2c6a38" stroke-width="2"/>'
                 f'<path d="M {f(-r * .9)} {f(-r * .1)} L {f(-r * .35)} {f(-r * .05)} M {f(r * .9)} {f(r * .05)} L {f(r * .35)} {f(r * .1)}" stroke="{MID}" stroke-width="{f(5 * k + 1)}" stroke-linecap="round"/>'
                 f'<path d="M {f(-r * .4)} {f(-r * .6)} C {f(-r * .2)} {f(-r * .8)} {f(r * .1)} {f(-r * .9)} {f(r * .3)} {f(-r * .75)}" stroke="#7cc46e" stroke-width="2" opacity=".7" fill="none"/>'
                 "</g>")
    return "".join(s)


def pendant(room, u, d, v_bottom):
    P = room.P
    top = P(u, 1, d)
    bot = P(u, v_bottom, d)
    k = room.scale(d) / 900
    s = [path(f"M {f(top[0])} {f(top[1])} L {f(bot[0])} {f(bot[1] - 30 * k)}", stroke="#0e0b1a", sw=3)]
    w = 70 * k
    s.append(f'<path d="M {f(bot[0] - 12 * k)} {f(bot[1] - 34 * k)} L {f(bot[0] + 12 * k)} {f(bot[1] - 34 * k)} L {f(bot[0] + w)} {f(bot[1])} L {f(bot[0] - w)} {f(bot[1])} Z" fill="{RED}" stroke="{OUT}" stroke-width="3"/>')
    s.append(f'<path d="M {f(bot[0] - 6 * k)} {f(bot[1] - 30 * k)} L {f(bot[0] - w * .7)} {f(bot[1] - 2)}" stroke="#ff6a6f" stroke-width="3" opacity=".7"/>')
    s.append(f'<ellipse cx="{f(bot[0])}" cy="{f(bot[1] + 1)}" rx="{f(w * .92)}" ry="{f(8 * k)}" fill="#fff1c9" stroke="{OUT}" stroke-width="2"/>')
    return "".join(s), bot


def string_lights(room, d0, d1, v, u=-1.0, n=14, sag=.035):
    P = room.P
    s = []
    pts_ = []
    for i in range(n + 1):
        t = i / n
        dd = lerp(d0, d1, t)
        vv = v - sag * math.sin(math.pi * (t * 3 % 1))
        pts_.append(P(u, vv, dd))
    s.append(path("M " + " L ".join(f"{f(x)} {f(y)}" for x, y in pts_), stroke="#0e0b1a", sw=2))
    for i, (x, y) in enumerate(pts_[1:-1]):
        c = [GOLD, PEACH, PINK][i % 3]
        s.append(f'<circle class="bulb b{i % 3}" cx="{f(x)}" cy="{f(y + 5)}" r="5" fill="{c}"/>'
                 f'<circle cx="{f(x)}" cy="{f(y + 5)}" r="12" fill="{c}" opacity=".18"/>')
    return "".join(s)


def neon_bubble(room, u, v, d=1.0, size=1.0):
    """Speech-bubble sign (echoes the 'Ask us' button), no text."""
    x, y = room.P(u, v, d)
    k = room.scale(d) / 900 * size
    w, h = 120 * k, 74 * k
    d_ = (f"M {f(x - w / 2 + 14 * k)} {f(y - h / 2)} L {f(x + w / 2 - 14 * k)} {f(y - h / 2)} "
          f"Q {f(x + w / 2)} {f(y - h / 2)} {f(x + w / 2)} {f(y - h / 2 + 14 * k)} L {f(x + w / 2)} {f(y + h / 2 - 14 * k)} "
          f"Q {f(x + w / 2)} {f(y + h / 2)} {f(x + w / 2 - 14 * k)} {f(y + h / 2)} L {f(x - w / 6)} {f(y + h / 2)} "
          f"L {f(x - w / 3)} {f(y + h / 2 + 22 * k)} L {f(x - w / 3)} {f(y + h / 2)} L {f(x - w / 2 + 14 * k)} {f(y + h / 2)} "
          f"Q {f(x - w / 2)} {f(y + h / 2)} {f(x - w / 2)} {f(y + h / 2 - 14 * k)} L {f(x - w / 2)} {f(y - h / 2 + 14 * k)} "
          f"Q {f(x - w / 2)} {f(y - h / 2)} {f(x - w / 2 + 14 * k)} {f(y - h / 2)} Z")
    s = [path(d_, stroke=RED, sw=22 * k, extra='opacity=".18" class="neon-glow"'),
         path(d_, stroke="#ff4a55", sw=7 * k + 1),
         path(d_, stroke="#ffd2d5", sw=2.2 * k + .5)]
    for i in (-1, 0, 1):
        s.append(f'<circle cx="{f(x + i * 26 * k)}" cy="{f(y)}" r="{f(7 * k)}" fill="#ffd2d5"/>')
    return "".join(s)


def floor_planks(room):
    s = []
    P = room.P
    for i in range(1, 16):
        u = -1 + i * 2 / 16
        a, b = P(u, 0, 0), P(u, 0, 1)
        s.append(path(f"M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}", stroke="#2b2238", sw=2))
    for j, dd in enumerate([.12, .27, .4, .52, .63, .72, .8, .87, .93]):
        a, b = P(-1, 0, dd), P(1, 0, dd)
        s.append(path(f"M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}", stroke="#2b2238", sw=1.4, extra='opacity=".6"'))
    return "".join(s)


def rug(room, u0, u1, d0, d1):
    q = room.floor_quad(u0, u1, d0, d1)
    s = [poly(q, "#5a2a4a", OUT, 2.6)]
    q2 = room.floor_quad(u0 + .04, u1 - .04, d0 + .025, d1 - .03)
    s.append(poly(q2, "none", "#f0a2b8", 2.2))
    for k in range(1, 6):
        uu = lerp(u0 + .08, u1 - .08, k / 6)
        a, b = room.P(uu, 0, d0 + .05), room.P(uu, 0, d1 - .05)
        s.append(path(f"M {f(a[0])} {f(a[1])} L {f(b[0])} {f(b[1])}", stroke="#7a3a62", sw=6, extra='opacity=".7"'))
    return "".join(s)


def laptop(room, x, y, k, flip=False):
    """Open laptop seen from behind the lid (screen faces Gleb on the left)."""
    sx = -1 if flip else 1
    s = [f'<g transform="translate({f(x)} {f(y)}) scale({f(k * sx)} {f(k)})">',
         f'<path d="M -70 0 L 70 0 L 86 14 L -54 14 Z" fill="#8f8aa8" stroke="{OUT}" stroke-width="3"/>',
         f'<path d="M -66 0 L -74 -96 L 54 -104 L 64 0 Z" fill="#b8b3cc" stroke="{OUT}" stroke-width="3"/>',
         f'<path d="M -60 -6 L -66 -88 L -40 -90 L -36 -6 Z" fill="#d8d4e6" opacity=".6"/>',
         f'<circle cx="-4" cy="-52" r="15" fill="{RED}" stroke="{OUT}" stroke-width="2"/>',
         f'<rect x="20" y="-84" width="26" height="18" rx="4" fill="{GOLD}" stroke="{OUT}" stroke-width="2" transform="rotate(-6 33 -75)"/>',
         f'<path d="M -66 0 L -74 -96" stroke="#b9c7ff" stroke-width="3" opacity=".9"/>',
         "</g>"]
    return "".join(s)


def mic_arm(room, x, y, k):
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(k)})">'
            f'<path d="M 0 0 L -10 -110 L -70 -170" stroke="#1d1a2b" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M 0 0 L -10 -110 L -70 -170" stroke="#4a4466" stroke-width="2" fill="none"/>'
            f'<circle cx="-10" cy="-110" r="7" fill="#2a2540" stroke="{OUT}" stroke-width="2"/>'
            f'<rect x="-6" y="-6" width="20" height="14" rx="2" fill="#2a2540" stroke="{OUT}" stroke-width="2"/>'
            f'<g transform="rotate(35 -70 -170)"><rect x="-86" y="-204" width="32" height="62" rx="16" fill="#2a2540" stroke="{OUT}" stroke-width="3"/>'
            f'<path d="M -80 -190 L -60 -190 M -80 -180 L -60 -180 M -80 -170 L -60 -170" stroke="#5c5580" stroke-width="2"/>'
            f'<rect x="-88" y="-150" width="36" height="10" rx="3" fill="{RED}" stroke="{OUT}" stroke-width="2"/></g>'
            "</g>")


def mug(x, y, k, color):
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(k)})">'
            f'<path d="M 18 -26 C 32 -26 32 -8 18 -8" stroke="{OUT}" stroke-width="7" fill="none"/>'
            f'<path d="M 18 -26 C 30 -26 30 -8 18 -8" stroke="{color}" stroke-width="3.5" fill="none"/>'
            f'<path d="M -18 -36 L 20 -36 L 18 0 L -16 0 Z" fill="{color}" stroke="{OUT}" stroke-width="3"/>'
            f'<ellipse cx="1" cy="-36" rx="19" ry="5" fill="#3b2418" stroke="{OUT}" stroke-width="2.4"/>'
            f'<path class="steam" d="M -4 -46 C -10 -58 4 -64 -2 -78 M 8 -46 C 2 -56 14 -62 10 -74" stroke="#fff" stroke-width="2.5" fill="none" opacity=".35" stroke-linecap="round"/>'
            "</g>")


def notebook(x, y, k, rot=-8):
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({f(k)})">'
            f'<path d="M -50 -6 L 46 -10 L 56 10 L -42 14 Z" fill="#f3e3c8" stroke="{OUT}" stroke-width="2.6"/>'
            f'<path d="M -2 -8 L 6 12" stroke="#c9b48e" stroke-width="2"/>'
            f'<path d="M -36 0 L -12 -1 M 14 -2 L 40 -3 M -34 6 L -16 5" stroke="#8a7f9c" stroke-width="1.6"/>'
            f'<path d="M 30 -20 L 60 4" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M 30 -20 L 60 4" stroke="{GOLD}" stroke-width="3.5" stroke-linecap="round"/>'
            "</g>")


def camera_tripod(room, x, y, k):
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(k)})">'
            f'<path d="M 0 -40 L -30 40 M 0 -40 L 30 40 M 0 -40 L 4 44" stroke="#1d1a2b" stroke-width="5" stroke-linecap="round"/>'
            f'<rect x="-36" y="-82" width="72" height="44" rx="7" fill="#2a2540" stroke="{OUT}" stroke-width="3"/>'
            f'<rect x="-28" y="-92" width="22" height="12" rx="3" fill="#2a2540" stroke="{OUT}" stroke-width="2.4"/>'
            f'<circle cx="-36" cy="-60" r="17" fill="#1a1626" stroke="{OUT}" stroke-width="3"/>'
            f'<circle cx="-36" cy="-60" r="9" fill="#3c3660" stroke="#7d74b8" stroke-width="2"/>'
            f'<circle cx="22" cy="-72" r="4" fill="{RED}" class="rec"/>'
            "</g>")


# ---------------------------------------------------------------------------
def desk(room, lay, labels, names):
    """Production desk with the countdown display built into its front panel."""
    P = room.P
    u0, u1, d0, d1, vh = lay["desk"]
    s = []
    # shadow on floor
    s.append(poly(room.floor_quad(u0 - .03, u1 + .03, d0, d1 + .05), "#0c0916", extra='opacity=".55"'))
    # top and front
    top = [P(u0, vh, d0), P(u1, vh, d0), P(u1, vh, d1), P(u0, vh, d1)]
    front = [P(u0, 0.02, d0), P(u1, 0.02, d0), P(u1, vh, d0), P(u0, vh, d0)]
    s.append(poly(front, "#231c3a", OUT, 3.4))
    s.append(poly(top, "#7a5440", OUT, 3.4))
    # top surface sheen + wood edge
    ta, tb = P(u0, vh, d0), P(u1, vh, d0)
    s.append(f'<rect x="{f(ta[0])}" y="{f(ta[1] - 2)}" width="{f(tb[0] - ta[0])}" height="12" fill="#9a6c50" stroke="{OUT}" stroke-width="2.6"/>')
    s.append(f'<rect x="{f(ta[0])}" y="{f(ta[1] + 10)}" width="{f(tb[0] - ta[0])}" height="6" fill="{RED}"/>')
    # front panel: display window
    fa = P(u0, vh, d0)
    fb = P(u1, 0.02, d0)
    W, H = fb[0] - fa[0], fb[1] - fa[1]
    dx0, dx1 = fa[0] + W * lay["disp_x"][0], fa[0] + W * lay["disp_x"][1]
    dy0, dy1 = fa[1] + 16 + H * lay["disp_y"][0], fa[1] + 16 + H * lay["disp_y"][1]
    dw, dh = dx1 - dx0, dy1 - dy0
    s.append(f'<rect x="{f(dx0 - 10)}" y="{f(dy0 - 10)}" width="{f(dw + 20)}" height="{f(dh + 20)}" rx="16" fill="#120e20" stroke="{OUT}" stroke-width="3"/>')
    s.append(f'<rect x="{f(dx0 - 10)}" y="{f(dy0 - 10)}" width="{f(dw + 20)}" height="{f(dh + 20)}" rx="16" fill="none" stroke="{RED}" stroke-width="3"/>')
    gid = room.uid("glass")
    s.append(f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0b14"/><stop offset="1" stop-color="#07060c"/></linearGradient></defs>')
    s.append(f'<rect x="{f(dx0)}" y="{f(dy0)}" width="{f(dw)}" height="{f(dh)}" rx="10" fill="url(#{gid})"/>')
    # faint scanlines
    for i in range(int(dh // 7)):
        yy = dy0 + 4 + i * 7
        s.append(f'<rect x="{f(dx0 + 6)}" y="{f(yy)}" width="{f(dw - 12)}" height="1" fill="#fff" opacity=".035"/>')
    # digits (live text, filled by JS)
    cells = 4
    fs = lay["digit_fs"]
    lab_fs = lay["label_fs"]
    cy = dy0 + dh * .56
    for i in range(cells):
        cx = dx0 + dw * (i + .5) / cells
        s.append(f'<text class="cd-num" data-cd="{i}" x="{f(cx)}" y="{f(cy)}" font-size="{fs}" text-anchor="middle">--</text>')
        s.append(f'<text class="cd-label" x="{f(cx)}" y="{f(dy1 - dh * .1)}" font-size="{lab_fs}" text-anchor="middle">{labels[i]}</text>')
        if i < cells - 1:
            sx = dx0 + dw * (i + 1) / cells
            for yy in (cy - fs * .42, cy - fs * .12):
                s.append(f'<rect class="cd-colon" x="{f(sx - fs * .045)}" y="{f(yy)}" width="{f(fs * .09)}" height="{f(fs * .09)}" fill="{RED}"/>')
    # glass glare
    s.append(f'<path d="M {f(dx0 + dw * .62)} {f(dy0)} L {f(dx0 + dw * .7)} {f(dy0)} L {f(dx0 + dw * .6)} {f(dy1)} L {f(dx0 + dw * .52)} {f(dy1)} Z" fill="#fff" opacity=".04"/>')
    # panel details: speaker grilles, vents, sticker, cable
    for side in (0, 1):
        gx = fa[0] + (W * .045 if side == 0 else W * .955)
        gy = dy0 + dh * .5
        r = min(dh * .3, W * .035)
        s.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(r)}" fill="#171226" stroke="{OUT}" stroke-width="2.6"/>')
        s.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(r * .55)}" fill="#2a2342" stroke="#3d335e" stroke-width="2"/>')
        s.append(f'<circle cx="{f(gx)}" cy="{f(gy)}" r="{f(r * .18)}" fill="#4a4070"/>')
    for i in range(5):
        vx = fa[0] + W * .5 - 40 + i * 20
        s.append(f'<rect x="{f(vx)}" y="{f(fb[1] - 26)}" width="12" height="4" rx="2" fill="#120e20"/>')
    return "".join(s), (dx0, dy0, dw, dh)


def plates(room, lay, names):
    P = room.P
    u0, u1, d0, d1, vh = lay["desk"]
    s = []
    for (nx, name) in zip(lay["plates"], names):
        p = P(nx, vh, d0 + (d1 - d0) * .35)
        pw = lay["plate_w"]
        s.append(f'<g class="plate"><path d="M {f(p[0] - pw / 2)} {f(p[1] + 4)} L {f(p[0] + pw / 2)} {f(p[1] + 4)} L {f(p[0] + pw / 2 - 6)} {f(p[1] - 26)} L {f(p[0] - pw / 2 + 6)} {f(p[1] - 26)} Z" fill="#110d1d" stroke="{OUT}" stroke-width="2.4"/>'
                 f'<path d="M {f(p[0] - pw / 2 + 6)} {f(p[1] - 26)} L {f(p[0] + pw / 2 - 6)} {f(p[1] - 26)}" stroke="{RED}" stroke-width="3"/>'
                 f'<text class="plate-name" x="{f(p[0])}" y="{f(p[1] - 5)}" font-size="{lay["plate_fs"]}" text-anchor="middle">{name}</text></g>')
    return "".join(s)


def scene(sid, lang, lay):
    W, H = lay["size"]
    room = Room(sid, W, H, lay["front"], lay["back"])
    P = room.P
    labels = lay["labels"][lang]
    s = []
    # --- shell --------------------------------------------------------------
    fx0, fy0, fx1, fy1 = room.front
    bq = room.back_quad(-1, 1, 0, 1)
    lw = room.left_quad(0, 1, 0, 1)
    rw = room.right_quad(0, 1, 0, 1)
    fl = room.floor_quad(-1, 1, 0, 1)
    ce = [P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)]
    g = room.uid
    gw, gl, gr, gf, gc, gk = g("bw"), g("lw"), g("rw"), g("fl"), g("ce"), g("key")
    s.append(f'<defs>'
             f'<linearGradient id="{gw}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d1738"/><stop offset="1" stop-color="#2c2350"/></linearGradient>'
             f'<linearGradient id="{gl}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#140f28"/><stop offset="1" stop-color="#241d42"/></linearGradient>'
             f'<linearGradient id="{gr}" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#120e24"/><stop offset="1" stop-color="#211a3d"/></linearGradient>'
             f'<linearGradient id="{gf}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#3a2a3a"/><stop offset="1" stop-color="#2a2034"/></linearGradient>'
             f'<linearGradient id="{gc}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0918"/><stop offset="1" stop-color="#16112a"/></linearGradient>'
             f'<radialGradient id="{gk}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{PEACH}" stop-opacity=".55"/><stop offset=".45" stop-color="{PEACH}" stop-opacity=".16"/><stop offset="1" stop-color="{PEACH}" stop-opacity="0"/></radialGradient>'
             f'</defs>')
    s.append(poly(bq, f"url(#{gw})"))
    s.append(poly(lw, f"url(#{gl})"))
    s.append(poly(rw, f"url(#{gr})"))
    s.append(poly(ce, f"url(#{gc})"))
    s.append(poly(fl, f"url(#{gf})"))
    s.append(floor_planks(room))
    # wainscot / skirting lines
    for q in (room.back_quad(-1, 1, 0, .045), room.left_quad(0, 1, 0, .045), room.right_quad(0, 1, 0, .045)):
        s.append(poly(q, "#120e22"))
    s.append(poly(room.back_quad(-1, 1, .38, .395), "#2f2752"))
    # room edges
    for a, b in [((-1, 0, 1), (1, 0, 1)), ((-1, 1, 1), (1, 1, 1)), ((-1, 0, 1), (-1, 1, 1)), ((1, 0, 1), (1, 1, 1)),
                 ((-1, 0, 0), (-1, 0, 1)), ((1, 0, 0), (1, 0, 1)), ((-1, 1, 0), (-1, 1, 1)), ((1, 1, 0), (1, 1, 1))]:
        pa, pb = P(*a), P(*b)
        s.append(path(f"M {f(pa[0])} {f(pa[1])} L {f(pb[0])} {f(pb[1])}", stroke="#0b0816", sw=3))
    # ceiling beams
    for dd in (.25, .55, .82):
        s.append(poly([P(-1, 1, dd), P(1, 1, dd), P(1, 1, dd + .05), P(-1, 1, dd + .05)], "#1e1835", OUT, 1.6))

    # --- back wall ----------------------------------------------------------
    win = room.back_quad(*lay["window"])
    s.append(skyline(room, win, seed=lay.get("seed", 3)))
    if lay.get("shelf"):
        s.append(shelf_unit(room, *lay["shelf"]))
    if lay.get("neon"):
        s.append(neon_bubble(room, *lay["neon"]))
    # framed posters on the back wall
    for (u0, u1, v0, v1, col, acc) in lay.get("posters", []):
        q = room.back_quad(u0, u1, v0, v1)
        s.append(poly(q, "#f3e3c8", OUT, 2.6))
        q2 = room.back_quad(u0 + .012, u1 - .012, v0 + .012, v1 - .012)
        s.append(poly(q2, col))
        c = P((u0 + u1) / 2, (v0 + v1) / 2 + .01, 1)
        r = (P(u1, v0, 1)[0] - P(u0, v0, 1)[0]) * .22
        s.append(f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="{f(r)}" fill="{acc}"/>')
        a, b = P(u0 + .02, v0 + .05, 1), P(u1 - .02, v0 + .05, 1)
        s.append(path(f"M {f(a[0])} {f(a[1])} L {f((a[0] + b[0]) / 2)} {f(a[1] - r * 1.3)} L {f(b[0])} {f(b[1])}", stroke=MID, sw=3))

    # --- left wall ----------------------------------------------------------
    if lay.get("board"):
        s.append(storyboard(room, *lay["board"]))
    s.append(string_lights(room, *lay["lights_l"], u=-1.0))
    s.append(string_lights(room, *lay["lights_r"], u=1.0))
    # right wall: door with a hanging red cap and a small mirror
    if lay.get("door"):
        d0, d1 = lay["door"]
        s.append(poly(room.right_quad(d0, d1, 0, .72), "#2f2546", OUT, 2.8))
        s.append(poly(room.right_quad(d0 + .02, d1 - .02, .04, .68), "#3a2e57", "#241c3d", 2))
        k = P(1, .36, d0 + .03)
        s.append(f'<circle cx="{f(k[0])}" cy="{f(k[1])}" r="4.5" fill="{GOLD}" stroke="{OUT}" stroke-width="1.6"/>')
        h = P(1, .62, (d0 + d1) / 2)
        s.append(path(f"M {f(h[0] - 16)} {f(h[1] + 10)} C {f(h[0] - 16)} {f(h[1] - 14)} {f(h[0] + 14)} {f(h[1] - 14)} {f(h[0] + 14)} {f(h[1] + 10)} Z", fill=RED, stroke=OUT, sw=2.4))
        s.append(path(f"M {f(h[0] - 22)} {f(h[1] + 10)} L {f(h[0] + 4)} {f(h[1] + 12)}", stroke=OUT, sw=5))
    # right wall frames
    for (d0, d1, v0, v1, col) in lay.get("rframes", []):
        s.append(poly(room.right_quad(d0, d1, v0, v1), "#f3e3c8", OUT, 2.6))
        s.append(poly(room.right_quad(d0 + .012, d1 - .012, v0 + .02, v1 - .02), col))

    # --- floor props behind the desk ---------------------------------------
    s.append(rug(room, *lay["rug"]))
    if lay.get("ring"):
        s.append(ring_light(room, *lay["ring"]))
    if lay.get("plant"):
        s.append(monstera(room, *lay["plant"]))
    if lay.get("plant2"):
        s.append(monstera(room, *lay["plant2"], seed=9))
    if lay.get("crate"):
        u0, u1, d0, d1 = lay["crate"]
        s.append(room.box(u0, u1, 0, .1, d0, d1, "#a0683f", "#c4875a", "#7d4f30"))
        for k_ in range(4):
            a = P(lerp(u0, u1, .15 + k_ * .2), .1, lerp(d0, d1, .5))
            s.append(f'<rect x="{f(a[0] - 3)}" y="{f(a[1] - 34)}" width="34" height="34" fill="{[RED, "#f3e3c8", "#2b4d6e", PEACH][k_]}" stroke="{OUT}" stroke-width="2" transform="rotate({-8 + k_ * 5} {f(a[0])} {f(a[1])})"/>')

    # --- key light pool -----------------------------------------------------
    lamp, lamp_pos = pendant(room, *lay["pendant"])
    kp = P(0, lay["desk"][4], (lay["desk"][2] + lay["desk"][3]) / 2)
    rx = (P(1, 0, .2)[0] - P(-1, 0, .2)[0]) * .45
    s.append(f'<ellipse cx="{f(kp[0])}" cy="{f(kp[1] - rx * .35)}" rx="{f(rx)}" ry="{f(rx * .75)}" fill="url(#{gk})"/>')
    # light cone from the pendant
    k = room.scale(lay["pendant"][1]) / 900
    s.append(f'<path d="M {f(lamp_pos[0] - 60 * k)} {f(lamp_pos[1])} L {f(lamp_pos[0] + 60 * k)} {f(lamp_pos[1])} L {f(kp[0] + rx * .6)} {f(kp[1])} L {f(kp[0] - rx * .6)} {f(kp[1])} Z" fill="#ffe2b8" opacity=".07"/>')

    # --- characters -------------------------------------------------------
    gx, gy, gk_ = lay["gleb"]
    sx, sy, sk = lay["sude"]
    desk_back = P(0, lay["desk"][4], lay["desk"][3])[1]
    s.append(f'<g class="ch ch-sude" transform="translate({f(sx)} {f(desk_back)}) scale({f(sk)})">{sude_body(room)}</g>')
    s.append(f'<g class="ch ch-gleb" transform="translate({f(gx)} {f(desk_back)}) scale({f(gk_)})">{gleb_body(room)}</g>')
    # mic arm clamped at the back edge, between them
    if lay.get("mic"):
        mx, mk = lay["mic"]
        s.append(mic_arm(room, mx, desk_back + 4, mk))
    # cables running from the desk to the wall
    a = P(.4, 0, lay["desk"][3] + .01)
    b = P(.98, 0, .62)
    s.append(path(f"M {f(a[0])} {f(a[1])} C {f(a[0] + 60)} {f(a[1] + 20)} {f(b[0] - 80)} {f(b[1] + 30)} {f(b[0])} {f(b[1])}", stroke="#0d0a18", sw=4))
    s.append(path(f"M {f(a[0] - 20)} {f(a[1])} C {f(a[0] + 40)} {f(a[1] + 30)} {f(b[0] - 60)} {f(b[1] + 40)} {f(b[0])} {f(b[1] - 30)}", stroke=RED, sw=2.4, extra='opacity=".8"'))

    s.append(lamp)
    # --- desk + countdown -------------------------------------------------
    desk_svg, disp = desk(room, lay, labels, lay["names"])
    s.append(desk_svg)
    # props on the desk top
    topy = (P(0, lay["desk"][4], lay["desk"][2])[1] + desk_back) / 2
    s.append(f'<g transform="translate({f(gx)} {f(desk_back)}) scale({f(gk_)})">{gleb_arms(room)}</g>')
    lx, lk = lay["laptop"]
    s.append(laptop(room, lx, topy + 6, lk))
    for (mxx, mk_, col) in lay["mugs"]:
        s.append(mug(mxx, topy + 10, mk_, col))
    for (nx, nk) in lay["notebooks"]:
        s.append(notebook(nx, topy + 8, nk))
    if lay.get("cam"):
        cx, ck = lay["cam"]
        s.append(camera_tripod(room, cx, topy - 4, ck))
    s.append(plates(room, lay, lay["names"]))

    # --- front cut (cutaway frame keeps the whole room readable) -----------
    t = lay["cut"]
    s.append(f'<path d="M 0 0 H {W} V {H} H 0 Z M {f(fx0)} {f(fy0)} V {f(fy1)} H {f(fx1)} V {f(fy0)} Z" fill="#0f0c1c" fill-rule="evenodd"/>')
    s.append(f'<rect x="{f(fx0)}" y="{f(fy0)}" width="{f(fx1 - fx0)}" height="{f(fy1 - fy0)}" fill="none" stroke="{OUT}" stroke-width="4"/>')
    s.append(f'<path d="M {f(fx0 - t)} {f(fy0 - t)} H {f(fx1 + t)} V {f(fy1 + t)} H {f(fx0 - t)} Z" fill="none" stroke="#2a2340" stroke-width="2"/>')
    s.append(f'<path d="M {f(fx0 - t)} {f(fy0 - t / 2)} H {f(fx1 + t)}" stroke="{RED}" stroke-width="4"/>')
    s.append(f'<path d="M {f(fx0 - t)} {f(fy1 + t / 2)} H {f(fx1 + t)}" stroke="{RED}" stroke-width="2" opacity=".55"/>')
    return (f'<svg class="scene scene-{sid}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-labelledby="{sid}-t" preserveAspectRatio="xMidYMid meet">'
            f'<title id="{sid}-t">{lay["title"][lang]}</title>' + "".join(s) + "</svg>")


LABELS = {"tr": ["GÜN", "SAAT", "DAKİKA", "SANİYE"], "en": ["DAYS", "HOURS", "MINUTES", "SECONDS"]}
TITLES = {"tr": "Gleb ve Sude, geri sayımın masaya gömülü olduğu stüdyoda birlikte çalışıyor.",
          "en": "Gleb and Sude working together in their studio, with the countdown built into the desk."}

DESKTOP = dict(
    size=(1300, 1080), front=(28, 28, 1272, 1052), back=(344, 214, 956, 722),
    labels=LABELS, title=TITLES, names=["Gleb", "Sude"], cut=14, seed=3,
    window=(-0.92, -0.12, .44, .93),
    shelf=(.05, .9, .4, .8, 1.0, 7),
    neon=(.47, .9, 1.0, 1.0),
    posters=[(-0.96, -0.79, .58, .82, "#2b4d6e", PEACH)],
    board=(.18, .62, .42, .84, 11),
    lights_l=(.02, .98, .97), lights_r=(.02, .98, .97),
    door=(.5, .78),
    rframes=[(.14, .32, .55, .8, VIOLET), (.36, .44, .6, .74, "#7a2a3a")],
    rug=(-.75, .75, .14, .6),
    ring=(-.78, .62, .58, 1.15),
    plant=(.86, .8, 1.25), plant2=(-.9, .2, .9),
    crate=(.62, .86, .34, .44),
    pendant=(0, .32, .72),
    desk=(-.84, .84, .035, .2, .3),
    disp_x=(.12, .88), disp_y=(.12, .74),
    digit_fs=112, label_fs=17,
    plates=[-.7, .5], plate_w=118, plate_fs=22,
    gleb=(400, 0, 1.0), sude=(892, 0, 1.0),
    mic=(640, .92),
    laptop=(640, 1.0),
    mugs=[(200, .95, "#f3e3c8"), (1110, .9, RED)],
    notebooks=[(1010, .95)],
    cam=None,
)

MOBILE = dict(
    size=(900, 1180), front=(20, 20, 880, 1160), back=(214, 210, 686, 862),
    labels=LABELS, title=TITLES, names=["Gleb", "Sude"], cut=10, seed=4,
    window=(-0.96, .28, .42, .95),
    shelf=None,
    neon=(.72, .78, 1.0, 1.25),
    posters=[(.56, .92, .42, .64, "#2b4d6e", GOLD)],
    board=(.3, .7, .44, .86, 12),
    lights_l=(.02, .98, .975), lights_r=(.02, .98, .975),
    door=None,
    rframes=[(.3, .55, .55, .8, VIOLET)],
    rug=(-.8, .8, .16, .6),
    ring=None,
    plant=(.84, .84, 1.1), plant2=None,
    crate=None,
    pendant=(0, .3, .76),
    desk=(-.94, .94, .025, .17, .3),
    disp_x=(.115, .885), disp_y=(.1, .74),
    digit_fs=108, label_fs=19,
    plates=[-.72, .62], plate_w=120, plate_fs=26,
    gleb=(232, 0, 1.12), sude=(664, 0, 1.12),
    mic=None,
    laptop=(452, 1.04),
    mugs=[(818, .95, RED)],
    notebooks=[],
    cam=None,
)
