"""Rich multi-part animated objects & props with cel-shading and bold black ink outlines."""
import math
from dx_engine import INK, INK_SOFT, clamp, rgb, shade_rgb, mix_rgb, chaikin


def _ow(size, ow):
    return ow if ow else clamp(size * 0.016, 2.2, 4.5)


def obj_shark(c, cx, cy, size, t=0., color='shark', accent=None, alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0, bull=False):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1
    wag = wag if wag else math.sin(t * 2.4) * 0.055
    def tr(ux, uy):
        return (cx + f * ux * k, cy + uy * k + wag * k * ((1 - ux) / 2) ** 2)
    ym = 1.18 if bull else 1.0
    body = chaikin([
        (1.0, .05), (.85, -.10 * ym), (.60, -.22 * ym), (.35, -.28 * ym), (.20, -.30 * ym),
        (.10, -.64 * ym), (-.02, -.29 * ym), (-.28, -.22 * ym), (-.58, -.14 * ym),
        (-.80, -.07), (-1.0, -.56), (-.88, -.02), (-.98, .32), (-.78, .07),
        (-.55, .15 * ym), (-.25, .23 * ym), (.08, .26 * ym), (.16, .30 * ym),
        (.02, .54 * ym), (.28, .29 * ym), (.56, .20 * ym), (.82, .12 * ym), (.96, .09),
    ], 2)
    # Pectoral far fin
    c.ink_poly([tr(.24, .22 * ym), tr(.14, .46 * ym), tr(.34, .24 * ym)], fill=shade_rgb(color, 0.72), alpha=alpha, ow=w, outline=outline)
    # Main body
    c.ink_poly([tr(x, y) for x, y in body], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    # Counter-shaded pale underbelly
    belly = chaikin([(.93, .08), (.65, .18 * ym), (.28, .25 * ym), (-.25, .20 * ym), (-.72, .06),
                     (-.55, .04), (-.15, .08), (.35, .07), (.78, .05)], 1)
    c.poly([tr(x, y) for x, y in belly], fill='#E2EDF4', alpha=alpha * .82)
    # Re-stroke clean outline on top of belly seam
    c.poly([tr(x, y) for x, y in body], fill=None, outline=outline, width=w, oalpha=alpha)
    # Gill slits
    for gx in (.47, .41, .35):
        c.line([tr(gx, -.12 * ym), tr(gx - .03, .06 * ym)], outline, max(2., w * .75), alpha * .85)
    # Eye + catchlight
    ex, ey = tr(.75, -.05 * ym)
    c.ink_circle(ex, ey, max(3., k * .042), fill='#FFFFFF', alpha=alpha, ow=max(1.5, w * .6), shade=False)
    c.circle(ex + f * k * .008, ey, max(1.8, k * .022), fill=INK, alpha=alpha)
    # Mouth line
    c.line([tr(.90, .09), tr(.74, .14 * ym), tr(.68, .12 * ym)], outline, max(2., w * .7), alpha * .9)


def obj_bull_shark(c, cx, cy, size, t=0., **kw):
    obj_shark(c, cx, cy, size, t=t, bull=True, **kw)


def obj_whale(c, cx, cy, size, t=0., color='#2563EB', accent=None, alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1
    wag = wag if wag else math.sin(t * 1.8) * 0.05
    def tr(ux, uy):
        return (cx + f * ux * k, cy + uy * k + wag * k * ((1 - ux) / 2) ** 2)
    body = chaikin([
        (.95, .06), (.88, -.22), (.58, -.38), (.12, -.40), (-.35, -.28), (-.78, -.10),
        (-1.02, -.44), (-.90, -.02), (-1.0, .38), (-.76, .08), (-.32, .22), (.25, .30), (.74, .24), (.94, .14)
    ], 2)
    c.ink_poly([tr(x, y) for x, y in body], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    belly = chaikin([(.92, .12), (.68, .22), (.25, .28), (-.25, .18), (-.20, .04), (.35, .08), (.78, .06)], 1)
    c.poly([tr(x, y) for x, y in belly], fill='#DBEAFE', alpha=alpha * .88)
    for gy in (.11, .16, .21):
        c.line([tr(.68, gy), tr(.28, gy + .03)], '#93C5FD', max(1.8, w * .55), alpha * .7)
    c.poly([tr(x, y) for x, y in body], fill=None, outline=outline, width=w, oalpha=alpha)
    ex, ey = tr(.68, -.03)
    c.ink_circle(ex, ey, max(3., k * .038), fill='#FFFFFF', alpha=alpha, ow=max(1.5, w * .55), shade=False)
    c.circle(ex, ey, max(1.8, k * .02), fill=INK, alpha=alpha)


def obj_fish(c, cx, cy, size, t=0., color='amber', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1; acc = accent or 'coral'
    wag = wag if wag else math.sin(t * 3.5) * 0.07
    def tr(ux, uy):
        return (cx + f * ux * k, cy + uy * k + wag * k * ((1 - ux) / 2) ** 2)
    c.ink_poly([tr(.1, -.25), tr(-.15, -.52), tr(-.28, -.22)], fill=acc, alpha=alpha, ow=w, outline=outline)
    body = chaikin([(.88, 0), (.55, -.32), (0, -.36), (-.48, -.16), (-.92, -.44), (-.78, 0), (-.92, .44), (-.48, .16), (0, .36), (.55, .32)], 1)
    c.ink_poly([tr(x, y) for x, y in body], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.line([tr(.2, -.28), tr(.15, .28)], acc, max(3., w * 1.4), alpha * .85)
    c.line([tr(-.05, -.30), tr(-.1, .30)], acc, max(3., w * 1.2), alpha * .85)
    ex, ey = tr(.54, -.06)
    c.ink_circle(ex, ey, max(3., k * .07), fill='#FFFFFF', alpha=alpha, ow=max(1.5, w * .6), shade=False)
    c.circle(ex + f * k * .015, ey, max(2., k * .035), fill=INK, alpha=alpha)


def obj_earth(c, cx, cy, size, t=0., color='#2563EB', accent='#22C55E', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    r = size * 0.44; w = _ow(size, ow); acc = accent or '#22C55E'
    # Atmospheric halo
    c.circle(cx, cy, r * 1.12, fill='#38BDF8', alpha=alpha * .18)
    c.ink_circle(cx, cy, r, fill=color, alpha=alpha, ow=w, outline=outline, shade=True, glow=glow)
    # Slowly drifting continents clipped inside radius
    drift = (t * 0.18) % 2.0 - 1.0
    for ox, oy, rx, ry in [(-.35 + drift * .4, -.28, .30, .20), (.28 + drift * .35, -.12, .26, .32), (-.15 + drift * .35, .34, .28, .18)]:
        px = cx + clamp(ox, -.55, .55) * r; py = cy + oy * r
        c.ink_ellipse(px, py, rx * r * .78, ry * r * .78, fill=acc, alpha=alpha * .92, ow=max(1.5, w * .65), outline=outline, shade=False)
    # Re-stroke outer circle cleanly
    c.circle(cx, cy, r, fill=None, outline=outline, width=w, oalpha=alpha)


def obj_rocket(c, cx, cy, size, t=0., color='#F8FAFC', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'coral'
    bob = math.sin(t * 4) * size * .018; cy += bob
    # Animated exhaust flame
    fl = 1.0 + 0.22 * math.sin(t * 24)
    c.ink_poly([(cx - .18 * k, cy + .46 * k), (cx + .18 * k, cy + .46 * k), (cx, cy + (.88 * fl) * k)], fill='#F59E0B', alpha=alpha, ow=max(2., w * .8), outline=outline, shade=False)
    c.poly([(cx - .09 * k, cy + .46 * k), (cx + .09 * k, cy + .46 * k), (cx, cy + (.72 * fl) * k)], fill='#FEF08A', alpha=alpha)
    # Side fins
    c.ink_poly([(cx - .24 * k, cy + .16 * k), (cx - .50 * k, cy + .52 * k), (cx - .20 * k, cy + .44 * k)], fill=acc, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([(cx + .24 * k, cy + .16 * k), (cx + .50 * k, cy + .52 * k), (cx + .20 * k, cy + .44 * k)], fill=acc, alpha=alpha, ow=w, outline=outline)
    # Body fuselage
    body = chaikin([(0, -.86), (.22, -.42), (.26, .10), (.20, .46), (-.20, .46), (-.26, .10), (-.22, -.42)], 1)
    c.ink_poly([(cx + x * k, cy + y * k) for x, y in body], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    # Nose cone
    c.ink_poly([(cx, cy - .86 * k), (cx + .19 * k, cy - .45 * k), (cx - .19 * k, cy - .45 * k)], fill=acc, alpha=alpha, ow=w, outline=outline)
    # Porthole window
    c.ink_circle(cx, cy - .10 * k, .15 * k, fill='#38BDF8', alpha=alpha, ow=w, outline=outline)
    c.circle(cx - .04 * k, cy - .14 * k, .04 * k, fill='#FFFFFF', alpha=alpha * .8)


def obj_brain(c, cx, cy, size, t=0., color='#F472B6', accent='#FB7185', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); pulse = 1.0 + 0.025 * math.sin(t * 3.0); k *= pulse
    # Brain stem
    c.ink_rrect(cx - .11 * k, cy + .32 * k, .22 * k, .34 * k, .08 * k, fill=shade_rgb(color, 0.85), alpha=alpha, ow=w, outline=outline)
    # Left & right lobes
    c.ink_ellipse(cx - .28 * k, cy - .05 * k, .46 * k, .50 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_ellipse(cx + .28 * k, cy - .05 * k, .46 * k, .50 * k, fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_ellipse(cx, cy - .24 * k, .56 * k, .36 * k, fill=color, alpha=alpha, ow=max(2., w * .8), outline=None)
    c.ellipse(cx, cy - .05 * k, .76 * k, .54 * k, fill=None, outline=outline, width=w, oalpha=alpha)
    # Gyri folds + neural spark dots
    fold_col = shade_rgb(color, 0.65)
    for pts in [[(-.45, -.15), (-.22, -.25), (-.10, -.05)], [(.42, -.18), (.20, -.26), (.08, -.08)],
                [(-.42, .15), (-.18, .24), (-.06, .08)], [(.40, .14), (.18, .22), (.08, .06)], [(0, -.50), (0, .34)]]:
        c.line([(cx + x * k, cy + y * k) for x, y in pts], fold_col, max(2., w * .75), alpha * .85)
    for i, (sx, sy) in enumerate([(-.26, -.22), (.24, -.18), (-.18, .16), (.28, .10)]):
        a_sp = 0.4 + 0.6 * max(0., math.sin(t * 4.5 + i * 1.6))
        c.circle(cx + sx * k, cy + sy * k, .045 * k, fill='#FEF08A', alpha=alpha * a_sp)


def obj_dna(c, cx, cy, size, t=0., color='cyan', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'coral'
    steps = 12; pts1, pts2 = [], []
    for i in range(steps + 1):
        f = i / steps; yy = cy + (f * 1.6 - 0.8) * k
        ph = f * math.pi * 2.2 - t * 2.4
        x1 = cx + math.sin(ph) * .36 * k
        x2 = cx - math.sin(ph) * .36 * k
        pts1.append((x1, yy)); pts2.append((x2, yy))
        if i % 2 == 1 and 0 < i < steps:
            c.line([(x1, yy), (x2, yy)], outline, max(4., w * 1.8), alpha)
            c.line([(x1, yy), (x2, yy)], '#E2E8F0', max(2., w * .9), alpha)
    c.line(pts1, outline, max(6., w * 2.6), alpha)
    c.line(pts1, color, max(3.5, w * 1.4), alpha)
    c.line(pts2, outline, max(6., w * 2.6), alpha)
    c.line(pts2, acc, max(3.5, w * 1.4), alpha)


def obj_atom(c, cx, cy, size, t=0., color='cyan', accent='amber', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'amber'
    for idx, tilt in enumerate((0, 60, -60)):
        rad = math.radians(tilt); ca, sa = math.cos(rad), math.sin(rad)
        pts = []
        for i in range(37):
            a = 2 * math.pi * i / 36
            lx, ly = .78 * k * math.cos(a), .28 * k * math.sin(a)
            pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
        c.line(pts, outline, max(4., w * 1.6), alpha)
        c.line(pts, color, max(2., w * .9), alpha)
        ea = t * 2.6 + idx * 2.1
        lx, ly = .78 * k * math.cos(ea), .28 * k * math.sin(ea)
        c.ink_circle(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, .085 * k, fill=acc, alpha=alpha, ow=max(2., w * .75))
    c.ink_circle(cx, cy, .17 * k, fill='coral', alpha=alpha, ow=w, outline=outline, glow=glow)


def obj_gear(c, cx, cy, size, t=0., color='steel', accent='amber', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); teeth = 10; ang0 = t * 0.8 * (-1 if flip else 1)
    pts = []
    for i in range(teeth):
        for da, rr in [(-0.18, .64), (-0.11, .88), (0.11, .88), (0.18, .64)]:
            a = ang0 + 2 * math.pi * i / teeth + da
            pts.append((cx + rr * k * math.cos(a), cy + rr * k * math.sin(a)))
    c.ink_poly(pts, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_circle(cx, cy, .40 * k, fill=shade_rgb(color, 0.82), alpha=alpha, ow=w, outline=outline)
    c.ink_circle(cx, cy, .18 * k, fill=accent or 'navy2', alpha=alpha, ow=w, outline=outline, shade=False)


def obj_lightbulb(c, cx, cy, size, t=0., color='amber2', accent='#94A3B8', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); pulse = 0.85 + 0.15 * math.sin(t * 4)
    for i in range(7):
        a = -math.pi * 0.85 + i * math.pi * 0.283
        r0, r1 = .62 * k, (.82 + .08 * pulse) * k
        c.line([(cx + r0 * math.cos(a), cy - .12 * k + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy - .12 * k + r1 * math.sin(a))],
               'amber2', max(3., w), alpha * .85)
    c.ink_circle(cx, cy - .14 * k, .46 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow or 10)
    c.ink_rrect(cx - .20 * k, cy + .24 * k, .40 * k, .22 * k, .05 * k, fill=color, alpha=alpha, ow=w, outline=outline, shade=False)
    c.ink_rrect(cx - .18 * k, cy + .42 * k, .36 * k, .24 * k, .06 * k, fill=accent or '#94A3B8', alpha=alpha, ow=w, outline=outline)
    c.line([(cx - .10 * k, cy + .18 * k), (cx - .06 * k, cy - .14 * k), (cx, cy - .04 * k), (cx + .06 * k, cy - .14 * k), (cx + .10 * k, cy + .18 * k)],
           '#FFFFFF', max(2., w * .75), alpha * .9)


def obj_heart(c, cx, cy, size, t=0., color='coral', accent=None, alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    beat = 1.0 + 0.06 * (max(0., math.sin(t * 4.2)) ** 3)
    k = size * 0.45 * beat; w = _ow(size, ow)
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        x = 16 * (math.sin(a) ** 3) / 17.0
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17.0
        pts.append((cx + x * k, cy + y * k))
    c.ink_poly(pts, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ellipse(cx - .32 * k, cy - .26 * k, .14 * k, .08 * k, fill='#FFFFFF', alpha=alpha * .5)


def obj_car(c, cx, cy, size, t=0., color='coral', accent='cyan2', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1
    def pt(ux, uy): return (cx + f * ux * k, cy + uy * k)
    # Cabin + roof
    cabin = [pt(-.58, -.06), pt(-.34, -.46), pt(.30, -.46), pt(.62, -.06)]
    c.ink_poly(cabin, fill=color, alpha=alpha, ow=w, outline=outline)
    # Windows
    win = [pt(-.44, -.10), pt(-.27, -.38), pt(.26, -.38), pt(.48, -.10)]
    c.ink_poly(win, fill=accent or '#BAE6FD', alpha=alpha, ow=max(1.8, w * .7), outline=outline, shade=False)
    # Main body
    body = [pt(-.92, -.04), pt(.76, -.06), pt(.94, .06), pt(.92, .30), pt(-.92, .30)]
    c.ink_poly(body, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    # Headlight
    c.ink_rrect(cx + f * (.80 if f > 0 else -.92) * k, cy + .02 * k, .12 * k, .10 * k, 3, fill='#FEF08A', alpha=alpha, ow=max(1.5, w * .6), shade=False)
    # Wheels
    for wx in (-.52, .52):
        c.ink_circle(cx + f * wx * k, cy + .32 * k, .22 * k, fill='#334155', alpha=alpha, ow=w, outline=outline, shade=False)
        c.ink_circle(cx + f * wx * k, cy + .32 * k, .11 * k, fill='#E2E8F0', alpha=alpha, ow=max(1.5, w * .6), outline=outline, shade=False)


def obj_motorcycle(c, cx, cy, size, t=0., color='coral', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1
    def pt(ux, uy): return (cx + f * ux * k, cy + uy * k)
    for wx in (-.56, .56):
        c.ink_circle(cx + f * wx * k, cy + .24 * k, .26 * k, fill='#334155', alpha=alpha, ow=w, outline=outline, shade=False)
        c.ink_circle(cx + f * wx * k, cy + .24 * k, .14 * k, fill='#E2E8F0', alpha=alpha, ow=max(1.5, w * .6), outline=outline, shade=False)
    # Engine & frame
    c.ink_poly([pt(-.22, -.02), pt(.26, -.04), pt(.18, .24), pt(-.16, .24)], fill='#64748B', alpha=alpha, ow=w, outline=outline)
    c.line([pt(-.56, .24), pt(-.12, .05), pt(.36, -.22), pt(.56, .24)], outline, max(4., w * 1.4), alpha)
    # Tank / fairing
    c.ink_poly([pt(-.38, -.12), pt(.06, -.26), pt(.34, -.20), pt(.18, .02), pt(-.28, .02)], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    # Handlebar + headlight
    c.line([pt(.34, -.22), pt(.24, -.38), pt(.38, -.40)], outline, max(4., w * 1.3), alpha)
    c.ink_circle(cx + f * .42 * k, cy - .16 * k, .09 * k, fill='#FEF08A', alpha=alpha, ow=max(1.5, w * .65), shade=False)


def obj_ship(c, cx, cy, size, t=0., color='#F8FAFC', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); cy += math.sin(t * 2.2) * size * .02; acc = accent or 'coral'
    c.ink_rrect(cx - .44 * k, cy - .34 * k, .68 * k, .32 * k, .05 * k, fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_rrect(cx - .22 * k, cy - .58 * k, .18 * k, .26 * k, .03 * k, fill=acc, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([(cx - .82 * k, cy - .04 * k), (cx + .88 * k, cy - .04 * k), (cx + .64 * k, cy + .34 * k), (cx - .66 * k, cy + .34 * k)],
               fill='#1E3A8A', alpha=alpha, ow=w, outline=outline, glow=glow)
    c.line([(cx - .70 * k, cy + .14 * k), (cx + .72 * k, cy + .14 * k)], acc, max(3., w), alpha)


def obj_airplane(c, cx, cy, size, t=0., color='#F8FAFC', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1; cy += math.sin(t * 2.6) * size * .02
    def pt(ux, uy): return (cx + f * ux * k, cy + uy * k)
    c.ink_poly([pt(-.12, -.08), pt(-.34, -.52), pt(-.08, -.52), pt(.18, -.08)], fill=shade_rgb(color, 0.85), alpha=alpha, ow=w, outline=outline)
    c.ink_poly([pt(-.84, -.04), pt(-.74, -.36), pt(-.52, -.36), pt(-.54, -.04)], fill=accent or 'cyan', alpha=alpha, ow=w, outline=outline)
    body = chaikin([(.92, .05), (.62, -.12), (-.68, -.10), (-.86, .02), (-.68, .14), (.58, .14)], 1)
    c.ink_poly([pt(x, y) for x, y in body], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_poly([pt(-.05, .04), pt(-.32, .48), (-.04 * f + cx, cy + .48 * k), pt(.24, .04)], fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([pt(.62, -.07), pt(.78, -.03), pt(.62, .01)], fill='#38BDF8', alpha=alpha, ow=max(1.5, w * .6), shade=False)


def obj_laptop(c, cx, cy, size, t=0., color='#334155', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'cyan'
    c.ink_rrect(cx - .66 * k, cy - .52 * k, 1.32 * k, .84 * k, .07 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_rrect(cx - .56 * k, cy - .43 * k, 1.12 * k, .66 * k, .04 * k, fill='#0F172A', alpha=alpha, ow=max(1.5, w * .65), outline=outline, shade=False)
    # Screen UI bars
    for i, bw in enumerate([.72, .52, .85]):
        c.rrect(cx - .44 * k, cy - .30 * k + i * .16 * k, bw * k, .08 * k, 4, fill=acc if i == 0 else 'mint' if i == 1 else 'amber', alpha=alpha * .9)
    c.ink_poly([(cx - .82 * k, cy + .32 * k), (cx + .82 * k, cy + .32 * k), (cx + .92 * k, cy + .48 * k), (cx - .92 * k, cy + .48 * k)],
               fill='#94A3B8', alpha=alpha, ow=w, outline=outline)


def obj_phone(c, cx, cy, size, t=0., color='#1E293B', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'cyan'
    c.ink_rrect(cx - .34 * k, cy - .64 * k, .68 * k, 1.28 * k, .10 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_rrect(cx - .27 * k, cy - .52 * k, .54 * k, 1.00 * k, .05 * k, fill='#0F172A', alpha=alpha, ow=max(1.5, w * .6), shade=False)
    c.rrect(cx - .18 * k, cy - .36 * k, .36 * k, .24 * k, 6, fill=acc, alpha=alpha * .9)
    c.rrect(cx - .18 * k, cy - .04 * k, .36 * k, .08 * k, 4, fill='#64748B', alpha=alpha * .8)
    c.rrect(cx - .18 * k, cy + .10 * k, .24 * k, .08 * k, 4, fill='#64748B', alpha=alpha * .8)


def obj_house(c, cx, cy, size, t=0., color='#F1F5F9', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'coral'
    c.ink_rrect(cx - .56 * k, cy - .08 * k, 1.12 * k, .68 * k, .04 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_poly([(cx - .68 * k, cy - .04 * k), (cx, cy - .62 * k), (cx + .68 * k, cy - .04 * k)], fill=acc, alpha=alpha, ow=w, outline=outline)
    c.ink_rrect(cx - .14 * k, cy + .18 * k, .28 * k, .42 * k, .04 * k, fill='#92400E', alpha=alpha, ow=max(2., w * .75), outline=outline)
    for wx in (-.40, .20):
        c.ink_rrect(cx + wx * k, cy + .08 * k, .20 * k, .20 * k, .03 * k, fill='#FEF08A', alpha=alpha, ow=max(1.8, w * .65), outline=outline, shade=False)


def obj_city(c, cx, cy, size, t=0., color='#334155', accent='amber2', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); acc = accent or 'amber2'
    specs = [(-.68, -.28, .38, .88, '#475569'), (.24, -.42, .42, 1.02, '#334155'), (-.26, -.66, .52, 1.26, color)]
    for bx, by, bw, bh, bc in specs:
        x0, y0 = cx + bx * k, cy + by * k
        c.ink_rrect(x0, y0, bw * k, bh * k, .03 * k, fill=bc, alpha=alpha, ow=w, outline=outline)
        for wy in range(3):
            for wx in range(2):
                c.rrect(x0 + (.08 + wx * .16) * k, y0 + (.12 + wy * .20) * k, .09 * k, .11 * k, 2, fill=acc, alpha=alpha * .9)


def obj_tree(c, cx, cy, size, t=0., color='#22C55E', accent='#78350F', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); sway = math.sin(t * 1.6) * .02 * k
    c.ink_poly([(cx - .11 * k, cy + .64 * k), (cx - .08 * k, cy + .06 * k), (cx + .08 * k, cy + .06 * k), (cx + .13 * k, cy + .64 * k)],
               fill=accent or '#78350F', alpha=alpha, ow=w, outline=outline)
    for ox, oy, rr in [(-.26, -.02, .30), (.26, -.02, .30), (0, -.32, .38)]:
        c.ink_circle(cx + ox * k + sway, cy + oy * k, rr * k, fill=color, alpha=alpha, ow=w, outline=outline)


def obj_clock(c, cx, cy, size, t=0., color='#F8FAFC', accent='coral', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    r = size * 0.44; w = _ow(size, ow); acc = accent or 'coral'
    c.ink_circle(cx, cy, r, fill='#475569', alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_circle(cx, cy, r * .84, fill=color, alpha=alpha, ow=max(2., w * .75), outline=outline, shade=False)
    for i in range(12):
        a = i * math.pi / 6
        c.line([(cx + r * .68 * math.cos(a), cy + r * .68 * math.sin(a)), (cx + r * .76 * math.cos(a), cy + r * .76 * math.sin(a))], INK, max(2., w * .7), alpha)
    a_m = t * 1.2 - math.pi / 2; a_h = t * 0.2 - math.pi / 2
    c.line([(cx, cy), (cx + r * .44 * math.cos(a_h), cy + r * .44 * math.sin(a_h))], INK, max(4., w * 1.4), alpha)
    c.line([(cx, cy), (cx + r * .64 * math.cos(a_m), cy + r * .64 * math.sin(a_m))], acc, max(3., w), alpha)
    c.ink_circle(cx, cy, r * .08, fill=INK, alpha=alpha, ow=1.5, shade=False)


def obj_coin(c, cx, cy, size, t=0., color='#FBBF24', accent='#FEF08A', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    for idx, oy in enumerate((.26, .06, -.14)):
        c.ink_ellipse(cx, cy + oy * k, .56 * k, .22 * k, fill=shade_rgb(color, 0.85), alpha=alpha, ow=w, outline=outline)
        c.ink_ellipse(cx, cy + (oy - .07) * k, .56 * k, .22 * k, fill=color, alpha=alpha, ow=w, outline=outline)
    c.ellipse(cx, cy - .21 * k, .38 * k, .13 * k, fill=None, outline=accent or '#FEF08A', width=max(2., w * .7), oalpha=alpha)


def obj_chart(c, cx, cy, size, t=0., color='mint', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    c.ink_rrect(cx - .68 * k, cy - .56 * k, 1.36 * k, 1.12 * k, .08 * k, fill='#1E293B', alpha=alpha, ow=w, outline=outline, glow=glow)
    bars = [(.28, accent or 'cyan'), (.48, 'amber'), (.72, color)]
    for i, (bh, bc) in enumerate(bars):
        bx = cx - .44 * k + i * .34 * k
        c.ink_rrect(bx, cy + .34 * k - bh * k, .22 * k, bh * k, .03 * k, fill=bc, alpha=alpha, ow=max(2., w * .75), outline=outline)
    c.line([(cx - .45 * k, cy - .05 * k), (cx - .10 * k, cy - .20 * k), (cx + .38 * k, cy - .42 * k)], '#FEF08A', max(3.5, w * 1.1), alpha)


def obj_book(c, cx, cy, size, t=0., color='indigo', accent='#FAF7F0', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    c.ink_poly([(cx - .68 * k, cy - .44 * k), (cx, cy - .36 * k), (cx, cy + .46 * k), (cx - .68 * k, cy + .38 * k)],
               fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([(cx + .68 * k, cy - .44 * k), (cx, cy - .36 * k), (cx, cy + .46 * k), (cx + .68 * k, cy + .38 * k)],
               fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([(cx - .58 * k, cy - .38 * k), (cx, cy - .30 * k), (cx, cy + .36 * k), (cx - .58 * k, cy + .28 * k)],
               fill=accent or '#FAF7F0', alpha=alpha, ow=max(1.8, w * .7), outline=outline, shade=False)
    c.ink_poly([(cx + .58 * k, cy - .38 * k), (cx, cy - .30 * k), (cx, cy + .36 * k), (cx + .58 * k, cy + .28 * k)],
               fill='#E2E8F0', alpha=alpha, ow=max(1.8, w * .7), outline=outline, shade=False)


def obj_shield(c, cx, cy, size, t=0., color='mint', accent='#FFFFFF', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    pts = [(cx, cy - .76 * k), (cx + .62 * k, cy - .52 * k), (cx + .58 * k, cy + .08 * k),
           (cx + .34 * k, cy + .48 * k), (cx, cy + .76 * k), (cx - .34 * k, cy + .48 * k),
           (cx - .58 * k, cy + .08 * k), (cx - .62 * k, cy - .52 * k)]
    c.ink_poly(pts, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.line([(cx - .26 * k, cy + .02 * k), (cx - .06 * k, cy + .24 * k), (cx + .30 * k, cy - .22 * k)], accent or '#FFFFFF', max(4., w * 1.6), alpha)


def obj_lock(c, cx, cy, size, t=0., color='amber', accent='#94A3B8', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    sh = [(cx - .28 * k, cy - .08 * k), (cx - .28 * k, cy - .38 * k), (cx, cy - .60 * k), (cx + .28 * k, cy - .38 * k), (cx + .28 * k, cy - .08 * k)]
    c.line(sh, outline, max(8., w * 3.0), alpha); c.line(sh, accent or '#CBD5E1', max(4.5, w * 1.6), alpha)
    c.ink_rrect(cx - .46 * k, cy - .10 * k, .92 * k, .68 * k, .10 * k, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_circle(cx, cy + .18 * k, .10 * k, fill=INK, alpha=alpha, ow=1.5, shade=False)


def obj_magnifier(c, cx, cy, size, t=0., color='cyan', accent='#475569', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    c.capsule((cx + .14 * k, cy + .14 * k), (cx + .64 * k, cy + .64 * k), .08 * k, .10 * k, accent or '#475569', alpha, outline, w)
    c.ink_circle(cx - .12 * k, cy - .12 * k, .44 * k, fill='#94A3B8', alpha=alpha, ow=w, outline=outline)
    c.ink_circle(cx - .12 * k, cy - .12 * k, .34 * k, fill=color, alpha=alpha * .65, ow=max(2., w * .75), outline=outline, shade=False)
    c.line([(cx - .28 * k, cy - .24 * k), (cx - .16 * k, cy - .34 * k)], '#FFFFFF', max(3., w), alpha * .85)


def obj_trophy(c, cx, cy, size, t=0., color='gold', accent='#92400E', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    for sx in (-1, 1):
        c.line([(cx + sx * .38 * k, cy - .42 * k), (cx + sx * .62 * k, cy - .36 * k), (cx + sx * .58 * k, cy - .08 * k), (cx + sx * .28 * k, cy - .06 * k)],
               outline, max(6., w * 2), alpha)
        c.line([(cx + sx * .38 * k, cy - .42 * k), (cx + sx * .62 * k, cy - .36 * k), (cx + sx * .58 * k, cy - .08 * k), (cx + sx * .28 * k, cy - .06 * k)],
               color, max(3., w), alpha)
    c.ink_poly([(cx - .44 * k, cy - .56 * k), (cx + .44 * k, cy - .56 * k), (cx + .30 * k, cy + .04 * k), (cx - .30 * k, cy + .04 * k)],
               fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_rrect(cx - .10 * k, cy + .02 * k, .20 * k, .34 * k, .03 * k, fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_rrect(cx - .34 * k, cy + .34 * k, .68 * k, .20 * k, .04 * k, fill=accent or '#78350F', alpha=alpha, ow=w, outline=outline)


def obj_sun(c, cx, cy, size, t=0., color='#FBBF24', accent='#F59E0B', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    r = size * 0.28; w = _ow(size, ow)
    for i in range(10):
        a = t * 0.4 + 2 * math.pi * i / 10
        p0 = (cx + r * 1.25 * math.cos(a), cy + r * 1.25 * math.sin(a))
        p1 = (cx + r * 1.65 * math.cos(a), cy + r * 1.65 * math.sin(a))
        c.line([p0, p1], outline, max(6., w * 2.1), alpha)
        c.line([p0, p1], accent or '#F59E0B', max(3., w * 1.1), alpha)
    c.ink_circle(cx, cy, r, fill=color, alpha=alpha, ow=w, outline=outline, glow=glow or 10)


def obj_cloud(c, cx, cy, size, t=0., color='#F8FAFC', accent=None, alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    pts = chaikin([(-.68, .28), (-.82, .08), (-.62, -.16), (-.32, -.18), (-.10, -.44), (.24, -.40), (.42, -.14), (.74, -.08), (.82, .18), (.68, .28)], 1)
    c.ink_poly([(cx + x * k, cy + y * k) for x, y in pts], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)


def obj_mountain(c, cx, cy, size, t=0., color='#475569', accent='#F8FAFC', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    c.ink_poly([(cx - .88 * k, cy + .52 * k), (cx - .06 * k, cy - .56 * k), (cx + .78 * k, cy + .52 * k)], fill=color, alpha=alpha, ow=w, outline=outline)
    c.ink_poly([(cx - .29 * k, cy - .26 * k), (cx - .06 * k, cy - .56 * k), (cx + .18 * k, cy - .24 * k), (cx, cy - .16 * k)],
               fill=accent or '#F8FAFC', alpha=alpha, ow=max(2., w * .75), outline=outline, shade=False)


def obj_microscope(c, cx, cy, size, t=0., color='#E2E8F0', accent='cyan', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow)
    c.ink_rrect(cx - .48 * k, cy + .46 * k, .96 * k, .18 * k, .05 * k, fill='#334155', alpha=alpha, ow=w, outline=outline)
    c.line([(cx + .18 * k, cy + .46 * k), (cx + .32 * k, cy), (cx + .12 * k, cy - .36 * k)], outline, max(8., w * 2.8), alpha)
    c.line([(cx + .18 * k, cy + .46 * k), (cx + .32 * k, cy), (cx + .12 * k, cy - .36 * k)], color, max(4.5, w * 1.5), alpha)
    c.ink_poly([(cx - .24 * k, cy - .60 * k), (cx - .06 * k, cy - .66 * k), (cx + .12 * k, cy - .08 * k), (cx - .06 * k, cy - .02 * k)],
               fill=accent or 'cyan', alpha=alpha, ow=w, outline=outline)
    c.ink_rrect(cx - .38 * k, cy + .14 * k, .56 * k, .10 * k, .03 * k, fill='#1E293B', alpha=alpha, ow=max(2., w * .75), outline=outline)


def obj_megaphone(c, cx, cy, size, t=0., color='coral', accent='#F8FAFC', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f = -1 if flip else 1
    def pt(ux, uy): return (cx + f * ux * k, cy + uy * k)
    c.ink_poly([pt(-.28, .08), pt(-.12, .08), pt(-.20, .48), pt(-.34, .48)], fill='#334155', alpha=alpha, ow=w, outline=outline)
    c.ink_poly([pt(-.58, -.16), pt(.36, -.46), pt(.36, .34), pt(-.58, .08)], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow)
    c.ink_ellipse(cx + f * .36 * k, cy - .06 * k, .12 * k, .40 * k, fill=accent or '#F8FAFC', alpha=alpha, ow=w, outline=outline)
    for i in range(2):
        r = (.52 + i * .18 + 0.06 * math.sin(t * 6 - i)) * k
        c.line([pt(.52 + i * .16, -.22), pt(.60 + i * .16, -.06), pt(.52 + i * .16, .12)], 'amber2', max(3., w), alpha * .85)


def obj_scale_balance(c, cx, cy, size, t=0., color='amber', accent='#94A3B8', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); tilt = math.sin(t * 2.0) * 0.14
    c.ink_rrect(cx - .32 * k, cy + .46 * k, .64 * k, .14 * k, .04 * k, fill=accent or '#64748B', alpha=alpha, ow=w, outline=outline)
    c.capsule((cx, cy + .46 * k), (cx, cy - .44 * k), .06 * k, .05 * k, accent or '#94A3B8', alpha, outline, w)
    lx, ly = cx - .56 * k, cy - .38 * k - tilt * k
    rx, ry = cx + .56 * k, cy - .38 * k + tilt * k
    c.line([(lx, ly), (rx, ry)], outline, max(6., w * 2.0), alpha)
    c.line([(lx, ly), (rx, ry)], color, max(3., w), alpha)
    for px, py in ((lx, ly), (rx, ry)):
        c.line([(px, py), (px - .16 * k, py + .34 * k)], outline, max(2., w * .7), alpha)
        c.line([(px, py), (px + .16 * k, py + .34 * k)], outline, max(2., w * .7), alpha)
        c.ink_poly([(px - .22 * k, py + .34 * k), (px + .22 * k, py + .34 * k), (px + .14 * k, py + .46 * k), (px - .14 * k, py + .46 * k)],
                   fill=color, alpha=alpha, ow=max(2., w * .8), outline=outline)


def obj_building(c, cx, cy, size, t=0., color='#64748B', accent='amber2', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    obj_city(c, cx, cy, size, t=t, color=color, accent=accent, alpha=alpha, ow=ow, outline=outline)


def obj_fire(c, cx, cy, size, t=0., color='coral', accent='amber2', alpha=1., ow=None, outline=INK, flip=False, wag=0., glow=0):
    k = size / 2; w = _ow(size, ow); f1 = math.sin(t * 10) * .08; f2 = math.cos(t * 8) * .06
    outer = chaikin([(0, -.76 + f1), (.38, -.28), (.52, .18), (.30, .58), (0, .64), (-.32, .58), (-.50, .16), (-.34, -.24 + f2)], 1)
    c.ink_poly([(cx + x * k, cy + y * k) for x, y in outer], fill=color, alpha=alpha, ow=w, outline=outline, glow=glow or 8)
    inner = chaikin([(0, -.34 + f2), (.22, .05), (.18, .44), (0, .50), (-.18, .44), (-.20, .06)], 1)
    c.ink_poly([(cx + x * k, cy + y * k) for x, y in inner], fill=accent or 'amber2', alpha=alpha, ow=max(1.8, w * .7), outline=outline, shade=False)


OBJECTS = {
    'shark': obj_shark, 'bull_shark': obj_bull_shark, 'whale': obj_whale, 'fish': obj_fish,
    'earth': obj_earth, 'globe': obj_earth, 'rocket': obj_rocket, 'brain': obj_brain,
    'dna': obj_dna, 'atom': obj_atom, 'gear': obj_gear, 'gears': obj_gear,
    'lightbulb': obj_lightbulb, 'bulb': obj_lightbulb, 'idea': obj_lightbulb,
    'heart': obj_heart, 'car': obj_car, 'motorcycle': obj_motorcycle,
    'ship': obj_ship, 'boat': obj_ship, 'airplane': obj_airplane, 'plane': obj_airplane,
    'laptop': obj_laptop, 'computer': obj_laptop, 'screen': obj_laptop,
    'phone': obj_phone, 'smartphone': obj_phone,
    'house': obj_house, 'home': obj_house, 'city': obj_city, 'building': obj_building,
    'tree': obj_tree, 'clock': obj_clock, 'time': obj_clock,
    'coin': obj_coin, 'money': obj_coin, 'coins': obj_coin,
    'chart': obj_chart, 'growth': obj_chart, 'book': obj_book,
    'shield': obj_shield, 'lock': obj_lock, 'security': obj_lock,
    'magnifier': obj_magnifier, 'search': obj_magnifier, 'trophy': obj_trophy,
    'sun': obj_sun, 'cloud': obj_cloud, 'mountain': obj_mountain,
    'microscope': obj_microscope, 'megaphone': obj_megaphone,
    'scale_balance': obj_scale_balance, 'balance': obj_scale_balance,
    'fire': obj_fire, 'flame': obj_fire,
}
