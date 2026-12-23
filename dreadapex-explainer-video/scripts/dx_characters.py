"""Realistic articulated 2D animated characters with cel-shading and bold black ink outlines."""
import math
from dx_engine import INK, INK_SOFT, clamp, rgb, shade_rgb, mix_rgb, chaikin

SKIN_TONES = {
    'light': '#F6D0B8',
    'fair': '#F9DEC9',
    'warm': '#E6B18A',
    'tan': '#D2946B',
    'olive': '#C8926E',
    'brown': '#9B6443',
    'deep': '#6A402A',
}

HAIR_COLORS = {
    'black': '#1D1E26',
    'dark': '#2A2321',
    'brown': '#593A28',
    'chestnut': '#7C452B',
    'blonde': '#DFB664',
    'auburn': '#9C4227',
    'gray': '#9CA3AF',
    'white': '#E2E8F0',
}

ROLE_PRESETS = {
    'casual':    {'outfit': 'casual',    'top': '#3B82F6', 'pants': '#1E293B', 'accent': '#F59E0B', 'shoes': '#E2E8F0', 'hair_style': 'quiff'},
    'business':  {'outfit': 'suit',      'top': '#1E293B', 'pants': '#0F172A', 'accent': '#EF4444', 'shoes': '#111827', 'hair_style': 'parted'},
    'suit':      {'outfit': 'suit',      'top': '#24344D', 'pants': '#172233', 'accent': '#38BDF8', 'shoes': '#111827', 'hair_style': 'parted'},
    'scientist': {'outfit': 'scientist', 'top': '#F1F5F9', 'pants': '#334155', 'accent': '#14B8A6', 'shoes': '#1E293B', 'hair_style': 'bob', 'glasses': True},
    'doctor':    {'outfit': 'scientist', 'top': '#F8FAFC', 'pants': '#1E3A5F', 'accent': '#38BDF8', 'shoes': '#1E293B', 'hair_style': 'parted'},
    'tech':      {'outfit': 'tech',      'top': '#4F46E5', 'pants': '#27303F', 'accent': '#38BDF8', 'shoes': '#F8FAFC', 'hair_style': 'short'},
    'explorer':  {'outfit': 'explorer',  'top': '#B47B44', 'pants': '#3F4E4F', 'accent': '#10B981', 'shoes': '#4A3222', 'hair_style': 'short'},
    'creator':   {'outfit': 'casual',    'top': '#E11D48', 'pants': '#1E293B', 'accent': '#FCD34D', 'shoes': '#F8FAFC', 'hair_style': 'ponytail'},
}


def _rot(px, py, deg):
    r = math.radians(deg)
    return px + 0, py + 0, math.cos(r), math.sin(r)


def _limb_end(x, y, length, angle_deg):
    r = math.radians(angle_deg)
    return x + math.sin(r) * length, y + math.cos(r) * length


def _hand(c, hx, hy, angle_deg, r, skin, dir_sign, alpha, ow, open_palm=True):
    """Draw anatomical palm + thumb silhouette with black ink outline."""
    rad = math.radians(angle_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    nx, ny = uy * dir_sign, -ux * dir_sign
    palm = [
        (hx - nx * r * .75, hy - ny * r * .75),
        (hx + ux * r * 1.45 - nx * r * .65, hy + uy * r * 1.45 - ny * r * .65),
        (hx + ux * r * 1.75, hy + uy * r * 1.75),
        (hx + ux * r * 1.35 + nx * r * .75, hy + uy * r * 1.35 + ny * r * .75),
        (hx + ux * r * .5 + nx * r * 1.15, hy + uy * r * .5 + ny * r * 1.15),
        (hx - ux * r * .2 + nx * r * .8, hy - uy * r * .2 + ny * r * .8),
    ]
    c.ink_poly(palm, fill=skin, alpha=alpha, ow=max(1.8, ow * .75), shade=0.82)
    if open_palm:
        c.line([(hx + ux * r * .55, hy + uy * r * .55), (hx + ux * r * 1.25, hy + uy * r * 1.25)],
               shade_rgb(skin, 0.7), max(1.2, r * .18), alpha * .5)


def _shoe(c, ax, ay, u, col, dir_sign, alpha, ow, tilt_deg=0., sneaker=True):
    """Realistic shoe with sole + toe cap + black ink outline."""
    rad = math.radians(tilt_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    def pt(lx, ly):
        lx *= dir_sign
        return (ax + lx * ca - ly * sa, ay + lx * sa + ly * ca)
    body = [pt(-2.2 * u, -2.5 * u), pt(1.5 * u, -2.2 * u), pt(5.6 * u, -0.4 * u), pt(5.8 * u, 1.0 * u), pt(-2.4 * u, 1.0 * u)]
    c.ink_poly(body, fill=col, alpha=alpha, ow=ow, shade=0.75)
    sole_col = '#F1F5F9' if sneaker else '#0F172A'
    sole = [pt(-2.4 * u, 0.3 * u), pt(5.8 * u, 0.3 * u), pt(5.7 * u, 1.3 * u), pt(-2.4 * u, 1.3 * u)]
    c.ink_poly(sole, fill=sole_col, alpha=alpha, ow=max(1.8, ow * .75), shade=0.85)


def _eye(c, ex, ey, rx, ry, iris_col, dir_sign, blink, expr, alpha, ow):
    if blink > 0.72:
        c.line([(ex - rx, ey), (ex, ey + ry * .25), (ex + rx, ey)], INK, max(2., ow * .85), alpha)
        return
    ry_open = ry * (1.0 - blink * 0.85)
    if expr == 'surprised':
        ry_open *= 1.18
    elif expr in ('focused', 'serious'):
        ry_open *= 0.84
    c.ellipse(ex, ey, rx, ry_open, fill='#FFFFFF', alpha=alpha, outline=None)
    ir = min(rx * .55, ry_open * .88)
    gx = dir_sign * rx * .18
    c.circle(ex + gx, ey, ir, fill=iris_col, alpha=alpha)
    c.circle(ex + gx, ey, ir * .54, fill=INK, alpha=alpha)
    # Catchlight
    c.circle(ex + gx - ir * .32, ey - ir * .35, max(1.2, ir * .28), fill='#FFFFFF', alpha=alpha * .95)
    # Clean upper eyelid arc + subtle lower lid
    c.line([(ex - rx * 1.05, ey + ry_open * .15), (ex, ey - ry_open * 1.04), (ex + rx * 1.05, ey + ry_open * .10)],
           INK, max(2.2, ow * .82), alpha)
    c.line([(ex - rx * .85, ey + ry_open * .85), (ex, ey + ry_open * 1.02), (ex + rx * .85, ey + ry_open * .85)],
           INK_SOFT, max(1.0, ow * .35), alpha * .45)


def _hair_back(c, hx, hy, hr, u, style, hcol, d, alpha, ow):
    if style in ('bald', 'short', 'quiff', 'parted'):
        return
    if style == 'bob':
        pts = [(hx - d * hr * 1.05, hy - hr * .3), (hx + d * hr * .95, hy - hr * .4),
               (hx + d * hr * .85, hy + hr * 1.05), (hx - d * hr * 1.15, hy + hr * .95)]
        c.ink_poly(pts, fill=shade_rgb(hcol, 0.82), alpha=alpha, ow=ow, shade=0.8)
    elif style == 'long':
        pts = [(hx - d * hr * 1.08, hy - hr * .2), (hx + d * hr * .75, hy - hr * .3),
               (hx + d * hr * .65, hy + hr * 2.15), (hx - d * hr * 1.25, hy + hr * 2.05)]
        c.ink_poly(pts, fill=shade_rgb(hcol, 0.82), alpha=alpha, ow=ow, shade=0.78)
    elif style == 'ponytail':
        px, py = hx - d * hr * 1.05, hy - hr * .15
        tail = [(px, py), (px - d * hr * .95, py + hr * .45), (px - d * hr * 1.1, py + hr * 1.55),
                (px - d * hr * .5, py + hr * 1.25), (px - d * hr * .2, py + hr * .35)]
        c.ink_poly(tail, fill=hcol, alpha=alpha, ow=ow, shade=0.78)
        c.ink_circle(px, py, 1.3 * u, fill='#EF4444', alpha=alpha, ow=max(1.5, ow * .65))
    elif style == 'curly':
        for ox, oy, rr in [(-1.0, -.1, .55), (-.85, .55, .5), (.65, -.3, .45), (-.4, -.85, .55)]:
            c.ink_circle(hx + d * hr * ox, hy + hr * oy, hr * rr, fill=shade_rgb(hcol, 0.85), alpha=alpha, ow=ow)


def _hair_front(c, hx, hy, hr, u, style, hcol, d, alpha, ow):
    if style == 'bald':
        return
    hi = mix_rgb(hcol, '#FFFFFF', 0.22)
    if style == 'short':
        pts = [
            (hx - d * hr * .98, hy + hr * .15), (hx - d * hr * 1.06, hy - hr * .55),
            (hx - d * hr * .45, hy - hr * 1.12), (hx + d * hr * .45, hy - hr * 1.08),
            (hx + d * hr * .95, hy - hr * .55), (hx + d * hr * .75, hy - hr * .38),
            (hx - d * hr * .20, hy - hr * .46), (hx - d * hr * .72, hy - hr * .08),
        ]
        c.ink_poly(pts, fill=hcol, alpha=alpha, ow=ow, hi=hi)
    elif style == 'quiff':
        pts = [
            (hx - d * hr * .98, hy + hr * .15), (hx - d * hr * 1.08, hy - hr * .55),
            (hx - d * hr * .35, hy - hr * 1.28), (hx + d * hr * .65, hy - hr * 1.26),
            (hx + d * hr * 1.08, hy - hr * .62), (hx + d * hr * .72, hy - hr * .38),
            (hx - d * hr * .18, hy - hr * .50), (hx - d * hr * .74, hy - hr * .05),
        ]
        c.ink_poly(pts, fill=hcol, alpha=alpha, ow=ow, hi=hi)
    elif style == 'parted':
        pts = [
            (hx - d * hr * 1.0, hy + hr * .20), (hx - d * hr * 1.08, hy - hr * .55),
            (hx - d * hr * .40, hy - hr * 1.18), (hx + d * hr * .55, hy - hr * 1.12),
            (hx + d * hr * .98, hy - hr * .48), (hx + d * hr * .55, hy - hr * .35),
            (hx + d * hr * .10, hy - hr * .62), (hx - d * hr * .55, hy - hr * .22),
            (hx - d * hr * .80, hy + hr * .15),
        ]
        c.ink_poly(pts, fill=hcol, alpha=alpha, ow=ow, hi=hi)
    elif style in ('bob', 'long', 'ponytail'):
        pts = [
            (hx - d * hr * 1.02, hy + hr * .25), (hx - d * hr * 1.06, hy - hr * .58),
            (hx - d * hr * .30, hy - hr * 1.16), (hx + d * hr * .58, hy - hr * 1.10),
            (hx + d * hr * .96, hy - hr * .42), (hx + d * hr * .48, hy - hr * .36),
            (hx - d * hr * .25, hy - hr * .54), (hx - d * hr * .78, hy + hr * .02),
        ]
        c.ink_poly(pts, fill=hcol, alpha=alpha, ow=ow, hi=hi)
    elif style == 'curly':
        for ox, oy, rr in [(-.55, -.88, .48), (.15, -.95, .52), (.70, -.68, .42), (-.88, -.42, .42)]:
            c.ink_circle(hx + d * hr * ox, hy + hr * oy, hr * rr, fill=hcol, alpha=alpha, ow=ow)


def draw_character(c, cx, cy, height=460, t=0., role='casual', pose='idle', expr='neutral',
                   facing='right', skin='warm', hair_style=None, hair_color='dark',
                   outfit=None, top_color=None, pants_color=None, accent_color=None,
                   glasses=None, beard=False, alpha=1., ow=None, anchor='feet', talking=None,
                   prop=None):
    """Render an articulated, cel-shaded, black-outlined realistic character.
    cx, cy: ground contact (anchor='feet') or visual center (anchor='center').
    """
    if alpha <= .01: return
    preset = ROLE_PRESETS.get(role, ROLE_PRESETS['casual'])
    outfit = outfit or preset['outfit']
    top_col = top_color or preset['top']
    pants_col = pants_color or preset['pants']
    acc_col = accent_color or preset['accent']
    shoe_col = preset['shoes']
    hair_style = hair_style or preset['hair_style']
    if glasses is None: glasses = preset.get('glasses', False)

    skin_col = SKIN_TONES.get(skin, skin)
    hair_col = HAIR_COLORS.get(hair_color, hair_color)

    u = height / 100.0
    ow = ow if ow is not None else clamp(height * 0.007, 2.2, 4.2)
    d = -1 if facing == 'left' else 1
    if anchor == 'center':
        cy = cy + height * 0.5

    # Naturalistic timing: breathing + blink + pose cycle
    breath = math.sin(t * 2.1) * 0.45 * u
    bob = 0.0
    if pose == 'walk':
        bob = abs(math.sin(t * 5.2)) * 2.0 * u
    elif pose == 'run':
        bob = abs(math.sin(t * 8.4)) * 3.2 * u

    # Deterministic blink every ~3.4 s
    bp = (t + (cx * 0.013)) % 3.4
    blink = math.sin((bp - 3.24) / 0.14 * math.pi) if 3.24 <= bp <= 3.38 else 0.

    is_talk = talking if talking is not None else (pose == 'talk')

    # Contact shadow on ground plane
    c.ellipse(cx, cy + 0.8 * u, 11.5 * u - bob * .4, 2.6 * u, fill='#06080D', alpha=0.35 * alpha)

    # Pose kinematics (angles in degrees: 0 = straight down, + = forward in facing dir)
    lean = 0.0
    l_hip, l_knee, r_hip, r_knee = -5 * d, 4 * d, 6 * d, -2 * d
    l_sh, l_el, r_sh, r_el = -10 * d, -14 * d, 10 * d, 18 * d
    head_tilt = 0.0

    if pose == 'idle':
        sway = math.sin(t * 1.4) * 2.5
        l_sh = (-8 + sway) * d; l_el = (-16 + sway * .5) * d
        r_sh = (9 - sway) * d; r_el = (18 - sway * .5) * d
    elif pose == 'walk':
        ph = t * 5.2
        lean = 4 * d
        s = math.sin(ph)
        l_hip = s * 28 * d; l_knee = max(0, -math.cos(ph)) * 34 * d
        r_hip = -s * 28 * d; r_knee = max(0, math.cos(ph)) * 34 * d
        l_sh = -s * 24 * d; l_el = 20 * d
        r_sh = s * 24 * d; r_el = 22 * d
    elif pose == 'run':
        ph = t * 8.4
        lean = 14 * d
        s = math.sin(ph)
        l_hip = s * 42 * d; l_knee = (18 + max(0, -math.cos(ph)) * 45) * d
        r_hip = -s * 42 * d; r_knee = (18 + max(0, math.cos(ph)) * 45) * d
        l_sh = -s * 38 * d; l_el = 65 * d
        r_sh = s * 38 * d; r_el = 65 * d
    elif pose == 'talk':
        g1 = math.sin(t * 3.8) * 14
        g2 = math.cos(t * 2.9) * 10
        head_tilt = math.sin(t * 2.3) * 4 * d
        l_sh = (-14 + g2 * .4) * d; l_el = (45 + g2) * d
        r_sh = (18 + g1 * .5) * d; r_el = (62 + g1) * d
    elif pose == 'point':
        lean = 3 * d
        l_sh = -12 * d; l_el = -14 * d
        r_sh = (78 + math.sin(t * 3) * 3) * d; r_el = 84 * d
    elif pose == 'present':
        l_sh = -10 * d; l_el = 15 * d
        r_sh = (42 + math.sin(t * 2.5) * 4) * d; r_el = (72 + math.sin(t * 2.5) * 5) * d
    elif pose == 'think':
        head_tilt = -6 * d
        l_sh = 14 * d; l_el = 55 * d
        r_sh = 34 * d; r_el = 138 * d
    elif pose == 'celebrate':
        w = math.sin(t * 6) * 8
        l_sh = (-145 + w) * d; l_el = (-155 + w) * d
        r_sh = (145 - w) * d; r_el = (155 - w) * d
        bob = abs(math.sin(t * 6)) * 2.5 * u
    elif pose == 'work':
        lean = 8 * d; head_tilt = 10 * d
        l_sh = 28 * d; l_el = 86 * d
        r_sh = 34 * d; r_el = 92 * d
    elif pose == 'worry':
        lean = -4 * d; head_tilt = -5 * d
        l_sh = -22 * d; l_el = 115 * d
        r_sh = 24 * d; r_el = 122 * d

    # Skeleton joints
    hip_x = cx
    hip_y = cy - 49 * u - bob
    lean_rad = math.radians(lean)
    torso_h = 27.5 * u
    sh_cx = hip_x + math.sin(lean_rad) * torso_h
    sh_cy = hip_y - math.cos(lean_rad) * torso_h - breath

    # Leg lengths
    thigh_l, shin_l = 24.5 * u, 23.0 * u
    # Arm lengths
    uarm_l, farm_l = 16.5 * u, 15.0 * u

    # Back shoulder & front shoulder in 3/4 view
    sh_bx = sh_cx - d * 4.5 * u; sh_by = sh_cy + 1.0 * u
    sh_fx = sh_cx + d * 4.5 * u; sh_fy = sh_cy + 1.4 * u
    hip_bx = hip_x - d * 3.0 * u; hip_by = hip_y
    hip_fx = hip_x + d * 3.0 * u; hip_fy = hip_y

    # ---- 1. Back Arm ----
    el_bx, el_by = _limb_end(sh_bx, sh_by, uarm_l, l_sh)
    wr_bx, wr_by = _limb_end(el_bx, el_by, farm_l, l_el)
    back_sleeve = shade_rgb(top_col, 0.80)
    back_skin = shade_rgb(skin_col, 0.85)
    c.capsule((sh_bx, sh_by), (el_bx, el_by), 3.3 * u, 2.7 * u, back_sleeve, alpha, INK, ow)
    c.capsule((el_bx, el_by), (wr_bx, wr_by), 2.5 * u, 1.9 * u, back_skin if outfit in ('tech', 'explorer') else back_sleeve, alpha, INK, ow)
    _hand(c, wr_bx, wr_by, l_el, 1.95 * u, back_skin, d, alpha, ow)

    # ---- 2. Back Leg ----
    kn_bx, kn_by = _limb_end(hip_bx, hip_by, thigh_l, l_hip)
    an_bx, an_by = _limb_end(kn_bx, kn_by, shin_l, l_hip - l_knee)
    back_pants = shade_rgb(pants_col, 0.78)
    c.capsule((hip_bx, hip_by), (kn_bx, kn_by), 4.6 * u, 3.4 * u, back_pants, alpha, INK, ow)
    c.capsule((kn_bx, kn_by), (an_bx, an_by), 3.3 * u, 2.2 * u, back_pants, alpha, INK, ow)
    _shoe(c, an_bx, an_by, u, shade_rgb(shoe_col, 0.82), d, alpha, ow, sneaker=(outfit != 'suit'))

    # ---- 3. Front Leg ----
    kn_fx, kn_fy = _limb_end(hip_fx, hip_fy, thigh_l, r_hip)
    an_fx, an_fy = _limb_end(kn_fx, kn_fy, shin_l, r_hip - r_knee)
    c.capsule((hip_fx, hip_fy), (kn_fx, kn_fy), 4.8 * u, 3.5 * u, pants_col, alpha, INK, ow)
    c.capsule((kn_fx, kn_fy), (an_fx, an_fy), 3.4 * u, 2.25 * u, pants_col, alpha, INK, ow)
    _shoe(c, an_fx, an_fy, u, shoe_col, d, alpha, ow, sneaker=(outfit != 'suit'))

    # ---- 4. Torso / Jacket / Outfit ----
    tw_top = 7.6 * u
    tw_waist = 6.2 * u
    tw_hip = 6.8 * u
    wx = hip_x + (sh_cx - hip_x) * .48
    wy = hip_y + (sh_cy - hip_y) * .48
    torso_pts = chaikin([
        (sh_cx - d * tw_top, sh_cy - 1.2 * u),
        (sh_cx + d * tw_top * .92, sh_cy - 1.0 * u),
        (wx + d * tw_waist * .92, wy),
        (hip_x + d * tw_hip * .95, hip_y + 2.5 * u),
        (hip_x - d * tw_hip, hip_y + 2.5 * u),
        (wx - d * tw_waist, wy),
    ], 1)
    c.ink_poly(torso_pts, fill=top_col, alpha=alpha, ow=ow, shade=0.78)

    if outfit == 'suit':
        # Crisp white V-shirt & tie
        shirt_pts = [(sh_cx - d * 1.2 * u, sh_cy - 1.2 * u), (sh_cx + d * 4.2 * u, sh_cy - 1.0 * u), (wx + d * 2.2 * u, wy + 2 * u)]
        c.ink_poly(shirt_pts, fill='#F8FAFC', alpha=alpha, ow=max(1.5, ow * .65), shade=0.92)
        tie_pts = [(sh_cx + d * 1.6 * u, sh_cy - 0.2 * u), (sh_cx + d * 2.4 * u, sh_cy + 1.5 * u),
                   (wx + d * 2.2 * u, wy + 3 * u), (wx + d * 1.3 * u, wy + 1.5 * u)]
        c.ink_poly(tie_pts, fill=acc_col, alpha=alpha, ow=max(1.4, ow * .6), shade=0.8)
    elif outfit == 'scientist':
        # Coat skirt below hip + inner shirt + pocket
        coat_pts = [
            (hip_x - d * 7.5 * u, hip_y + 1.5 * u), (hip_x + d * 7.2 * u, hip_y + 1.5 * u),
            (hip_x + d * 8.2 * u, hip_y + 15.5 * u), (hip_x - d * 8.4 * u, hip_y + 15.5 * u),
        ]
        c.ink_poly(coat_pts, fill=top_col, alpha=alpha, ow=ow, shade=0.85)
        shirt_pts = [(sh_cx - d * 0.5 * u, sh_cy - 1.2 * u), (sh_cx + d * 4.0 * u, sh_cy - 1.0 * u), (wx + d * 2.2 * u, wy + 3 * u)]
        c.ink_poly(shirt_pts, fill=acc_col, alpha=alpha, ow=max(1.5, ow * .65), shade=0.85)
        c.rrect(sh_cx + d * 2.2 * u, sh_cy + 7 * u, 3.2 * u, 3.5 * u, 2, fill='#E2E8F0', outline=INK, ow=max(1.4, ow * .55), alpha=alpha)
    elif outfit == 'explorer':
        # Utility vest pockets & belt
        c.ink_rrect(hip_x - d * 7.2 * u, hip_y - 0.5 * u, 14.2 * u, 2.2 * u, 2, fill='#292524', alpha=alpha, ow=max(1.5, ow * .6))
        c.ink_rrect(sh_cx + d * 1.5 * u, sh_cy + 7 * u, 3.8 * u, 4.0 * u, 2, fill=acc_col, alpha=alpha, ow=max(1.4, ow * .55))
    else:
        # Subtle collar & hem accent
        c.line([(sh_cx - d * 2.2 * u, sh_cy - 1.2 * u), (sh_cx + d * 1.8 * u, sh_cy + 1.5 * u), (sh_cx + d * 4.4 * u, sh_cy - 0.9 * u)],
               INK, max(1.8, ow * .7), alpha)

    # ---- 5. Neck & Head ----
    nx0, ny0 = sh_cx + d * 0.4 * u, sh_cy - 1.0 * u
    nx1, ny1 = nx0 + d * 0.5 * u + math.sin(math.radians(head_tilt)) * 3 * u, ny0 - 5.2 * u
    c.capsule((nx0, ny0), (nx1, ny1), 2.7 * u, 2.4 * u, skin_col, alpha, INK, ow, shade=False)
    # Neck chin shadow
    c.ellipse(nx1 + d * 0.4 * u, ny1 + 1.4 * u, 2.5 * u, 1.3 * u, fill=shade_rgb(skin_col, 0.72), alpha=alpha * .65)

    hr = 6.7 * u
    hx = nx1 + d * 0.6 * u
    hy = ny1 - hr * 0.92

    # Back hair behind head
    _hair_back(c, hx, hy, hr, u, hair_style, hair_col, d, alpha, ow)

    # Sculpted 3/4 Head (smooth cranium + cheek + jawline + chin)
    head_pts = chaikin([
        (hx - d * hr * .90, hy - hr * .28),
        (hx - d * hr * .74, hy - hr * .90),
        (hx,                hy - hr * 1.04),
        (hx + d * hr * .72, hy - hr * .82),
        (hx + d * hr * .92, hy - hr * .20),
        (hx + d * hr * .92, hy + hr * .24),
        (hx + d * hr * .68, hy + hr * .80),
        (hx + d * hr * .26, hy + hr * 1.02),
        (hx - d * hr * .36, hy + hr * .86),
        (hx - d * hr * .82, hy + hr * .30),
    ], 1)
    c.ink_poly(head_pts, fill=skin_col, alpha=alpha, ow=ow, shade=0.88)

    # Ear (back side of 3/4 head)
    ear_x, ear_y = hx - d * hr * .86, hy + hr * .08
    c.ink_ellipse(ear_x, ear_y, 1.15 * u, 1.75 * u, fill=skin_col, alpha=alpha, ow=max(1.8, ow * .7), shade=False)
    c.line([(ear_x, ear_y - 0.7 * u), (ear_x + d * 0.3 * u, ear_y + 0.5 * u)], shade_rgb(skin_col, 0.68), max(1.4, ow * .45), alpha)

    # Subtle cheek warmth
    c.ellipse(hx + d * hr * .38, hy + hr * .25, 1.4 * u, 0.8 * u, fill='#F472B6', alpha=alpha * .14)

    # Facial features (3/4 shifted toward facing direction d)
    eye_y = hy - hr * .05
    ex_near = hx + d * hr * .06
    ex_far = hx + d * hr * .60
    _eye(c, ex_near, eye_y, 1.25 * u, 1.05 * u, '#2D5473', d, blink, expr, alpha, ow)
    _eye(c, ex_far, eye_y - 0.1 * u, 1.02 * u, 0.96 * u, '#2D5473', d, blink, expr, alpha, ow)

    # Eyebrows
    brow_y = eye_y - 1.75 * u
    if expr in ('worried', 'curious'):
        c.line([(ex_near - 1.2 * u, brow_y + 0.3 * u), (ex_near + 1.1 * u, brow_y - 0.4 * u)], hair_col, max(2., ow * .75), alpha)
        c.line([(ex_far - 0.9 * u, brow_y - 0.4 * u), (ex_far + 0.9 * u, brow_y + 0.2 * u)], hair_col, max(2., ow * .75), alpha)
    elif expr in ('focused', 'serious'):
        c.line([(ex_near - 1.2 * u, brow_y - 0.2 * u), (ex_near + 1.1 * u, brow_y + 0.35 * u)], hair_col, max(2.2, ow * .8), alpha)
        c.line([(ex_far - 0.9 * u, brow_y + 0.3 * u), (ex_far + 0.9 * u, brow_y - 0.2 * u)], hair_col, max(2.2, ow * .8), alpha)
    else:
        lift = -0.35 * u if expr in ('happy', 'surprised') else 0.
        c.line([(ex_near - 1.2 * u, brow_y + lift), (ex_near, brow_y - 0.35 * u + lift), (ex_near + 1.1 * u, brow_y + lift)], hair_col, max(2., ow * .72), alpha)
        c.line([(ex_far - 0.9 * u, brow_y + lift), (ex_far, brow_y - 0.3 * u + lift), (ex_far + 0.9 * u, brow_y + lift)], hair_col, max(2., ow * .72), alpha)

    # Subtle realistic nose bridge + tip
    nx_tip = hx + d * hr * .56
    ny_tip = hy + hr * .24
    c.line([(hx + d * hr * .38, eye_y + 0.3 * u), (nx_tip, ny_tip), (nx_tip - d * 0.8 * u, ny_tip + 0.45 * u)],
           shade_rgb(skin_col, 0.62), max(1.6, ow * .55), alpha)

    # Beard (optional)
    if beard:
        bpts = [(hx - d * hr * .74, hy + hr * .30), (hx + d * hr * .76, hy + hr * .45),
                (hx + d * hr * .68, hy + hr * .85), (hx + d * hr * .25, hy + hr * 1.06), (hx - d * hr * .38, hy + hr * .90)]
        c.poly(bpts, fill=hair_col, alpha=alpha * .82, outline=INK, width=max(1.5, ow * .6))

    # Mouth (animated talk or expression)
    mx = hx + d * hr * .34
    my = hy + hr * .58
    if is_talk:
        open_h = (0.45 + 0.45 * abs(math.sin(t * 11.5))) * u
        c.ellipse(mx, my, 1.5 * u, open_h, fill='#7F1D1D', alpha=alpha, outline=INK, width=max(1.5, ow * .6))
    elif expr == 'surprised':
        c.ellipse(mx, my + 0.1 * u, 0.95 * u, 1.1 * u, fill='#7F1D1D', alpha=alpha, outline=INK, width=max(1.5, ow * .6))
    elif expr in ('worried', 'serious'):
        c.line([(mx - 1.2 * u, my + 0.2 * u), (mx + 1.1 * u, my - 0.05 * u)], INK_SOFT, max(1.8, ow * .6), alpha)
    else:
        c.line([(mx - 1.3 * u, my - 0.1 * u), (mx, my + 0.45 * u), (mx + 1.3 * u, my - 0.25 * u)], INK_SOFT, max(1.8, ow * .6), alpha)

    # Glasses (optional)
    if glasses:
        c.rrect(ex_near - 1.7 * u, eye_y - 1.25 * u, 3.3 * u, 2.45 * u, 0.6 * u, fill=None, outline=INK, ow=max(1.8, ow * .65), oalpha=alpha)
        c.rrect(ex_far - 1.45 * u, eye_y - 1.25 * u, 2.9 * u, 2.4 * u, 0.6 * u, fill=None, outline=INK, ow=max(1.8, ow * .65), oalpha=alpha)
        c.line([(ex_near + 1.6 * u, eye_y - 0.2 * u), (ex_far - 1.45 * u, eye_y - 0.2 * u)], INK, max(1.8, ow * .65), alpha)
        c.line([(ex_near - 1.7 * u, eye_y - 0.2 * u), (ear_x + d * 0.4 * u, ear_y - 0.5 * u)], INK, max(1.6, ow * .55), alpha)

    # Front hair over cranium
    _hair_front(c, hx, hy, hr, u, hair_style, hair_col, d, alpha, ow)

    # ---- 6. Front Arm (drawn over torso!) ----
    el_fx, el_fy = _limb_end(sh_fx, sh_fy, uarm_l, r_sh)
    wr_fx, wr_fy = _limb_end(el_fx, el_fy, farm_l, r_el)
    c.capsule((sh_fx, sh_fy), (el_fx, el_fy), 3.45 * u, 2.8 * u, top_col, alpha, INK, ow)
    c.capsule((el_fx, el_fy), (wr_fx, wr_fy), 2.6 * u, 1.95 * u, skin_col if outfit in ('tech', 'explorer') else top_col, alpha, INK, ow)
    _hand(c, wr_fx, wr_fy, r_el, 2.0 * u, skin_col, d, alpha, ow)

    # Optional handheld prop (e.g. tablet/laptop when working)
    if prop == 'laptop' or pose == 'work':
        lx, ly = wr_fx + d * 3.5 * u, wr_fy + 0.5 * u
        c.ink_poly([(lx - d * 5 * u, ly + 1.5 * u), (lx + d * 5 * u, ly + 1.5 * u), (lx + d * 7 * u, ly - 5.5 * u), (lx + d * 1.5 * u, ly - 5.5 * u)],
                   fill='#475569', alpha=alpha, ow=max(1.8, ow * .7))
        c.ink_rrect(lx - 5.5 * u, ly + 1.0 * u, 11 * u, 1.4 * u, 2, fill='#94A3B8', alpha=alpha, ow=max(1.6, ow * .65))
