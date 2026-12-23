"""DreadApex visual-first scene library: animated characters, black-outlined objects, minimal text."""
import math, re
from PIL import Image
from dx_engine import *
from dx_characters import draw_character
from dx_objects import OBJECTS

# ---------- cue resolution ----------
def norm(w): return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def find_cue(words, cue):
    """words: [{norm,start,end}]; cue: 'phrase' or 'phrase#2'. Returns (start,end) or None."""
    nth = 1
    if '#' in cue: cue, n = cue.rsplit('#', 1); nth = int(n)
    toks = [norm(t) for t in cue.split() if norm(t)]
    if not toks: return None
    seen = 0
    for i in range(len(words) - len(toks) + 1):
        if all(words[i + j]['norm'] == toks[j] for j in range(len(toks))):
            seen += 1
            if seen == nth: return words[i]['start'], words[i + len(toks) - 1]['end']
    return None


class Ctx:
    def __init__(self, beat, t, words, t0, t1, s, bg='studio'):
        self.beat, self.p, self.t, self.words, self.t0, self.t1, self.s = beat, beat.get('params', {}), t, words, t0, t1, s
        self.bg = bg or 'studio'
        self.is_light = self.bg in LIGHT_BGS
        self.W, self.H = W, H

    def fg(self, color='cream'):
        if self.is_light and color in ('cream', 'ivory', 'white'):
            return 'ink'
        if self.is_light and color == 'muted':
            return 'slate'
        return color

    def at(self, key, default=0., src=None, lead=.15):
        """Entry time: cue word start - 0.15 s. Number = seconds after beat start. Missing -> t0+default."""
        v = (self.p if src is None else src).get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool): return self.t0 + v
        if isinstance(v, str):
            r = find_cue(self.words, v)
            if r: return r[0] - lead
        return self.t0 + default

    def land(self, key, src=None, default=1.5):
        """Time a spoken number lands (word start + 0.12)."""
        v = (self.p if src is None else src).get(key)
        if isinstance(v, str):
            r = find_cue(self.words, v)
            if r: return r[0] + .12
        return self.t0 + default


# ---------- UI & animation components ----------
def text_in(c, s, x, y, size, color, t, at, weight='SemiBold', track=0., anchor='mm', dur=.3, shadow=False):
    p = prog(t, at, dur)
    if p <= 0: return 0
    a = out_cubic(p); c.text(s, x, y + 12 * (1 - a), size, color, a, anchor, weight, track, shadow=shadow); return a


def keyword(c, s, x, y, size, t, at, color='cream', maxw=W - 180):
    p = prog(t, at, .24)
    if p <= 0: return 0
    size = fit_size(s, size, maxw, 'Bold', -.01); sc = .92 + .08 * out_back(p)
    c.text(s, x, y, size * sc, color, clamp(p * 2.2), 'mm', 'Bold', track=-.01, shadow=True); return p


def pill(c, s, x, y, t, at, color, outline=False, size=24):
    if not s: return
    p = prog(t, at, .22)
    if p <= 0: return
    sc = max(.01, out_back(p)); a = clamp(p * 2.5)
    tw = text_width(s, size, 'SemiBold'); h = 1.80 * size * sc; w = (tw + size * 1.6) * sc
    if outline:
        c.rrect(x - w / 2, y - h / 2, w, h, h / 2, fill='navy', alpha=.72 * a, outline=color, ow=2.5, oalpha=a)
        c.text(s, x, y, size * sc, color, a, 'mm', 'SemiBold')
    else:
        c.rrect(x - w / 2, y - h / 2, w, h, h / 2, fill=color, alpha=a, outline=INK, ow=2.4, oalpha=a)
        c.text(s, x, y, size * sc, INK, a, 'mm', 'SemiBold')


def glass(c, x, y, w, h, t, at, tint=None, r=18, light=False):
    p = prog(t, at, .32)
    if p <= 0: return 0, 0
    a = out_cubic(p); sc = .97 + .03 * a; dy = 10 * (1 - a); cx, cy = x + w / 2, y + h / 2
    w2, h2 = w * sc, h * sc; x0, y0 = cx - w2 / 2, cy - h2 / 2 + dy
    base = '#FFFFFF' if light else 'navy'
    edge = 'ink' if light else 'cyan'
    c.rrect(x0, y0, w2, h2, r, fill=base, alpha=(.84 if light else .82) * a, outline=edge, ow=2.2 if light else 1.8, oalpha=(.48 if light else .42) * a)
    if tint: c.rrect(x0, y0, w2, h2, r, fill=tint, alpha=.28 * a)
    return a, dy


def bracket(c, x, y, hw, hh, t, at, color, L=None):
    p = prog(t, at, .3)
    if p <= 0: return
    k = 1 + .45 * (1 - out_back(p)); a = clamp(p * 3); hw2, hh2 = hw * k, hh * k; L = L or min(hw, hh) * .48
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py = x + sx * hw2, y + sy * hh2
        c.line([(px - sx * L, py), (px, py), (px, py - sy * L)], color, 4.5, a, glow=3)


def ring_pulse(c, x, y, r, t, at, color, n=2, period=.85):
    if t < at: return
    c.circle(x, y, r, outline=color, width=3, oalpha=.9)
    for k in range(n):
        ph = ((t - at) / period + k / n) % 1
        c.circle(x, y, r * (1 + 1.2 * ph), outline=color, width=2.5, oalpha=.85 * (1 - ph))


def partial(pts, q):
    """First fraction q of a polyline (draw-on effect)."""
    if q >= 1: return pts
    segs = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    goal = sum(segs) * q; out = [pts[0]]
    for i, L in enumerate(segs):
        if goal >= L: out.append(pts[i + 1]); goal -= L
        else:
            f = goal / L if L else 0
            out.append((pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1]))); break
    return out


def count_value(t, start, land, value):
    return value * out_cubic(prog(t, start, max(.15, land - start)))


def fmt(v, value, landed):
    if isinstance(value, float) and value != int(value):
        dec = len(str(value).split('.')[1]); return f"{v:,.{dec}f}"
    if landed: return f"{int(round(value)):,}"
    return f"{v:.1f}" if abs(value) < 10 else f"{int(v):,}"


def title(c, x, text_, color='muted'):
    if text_:
        text_in(c, text_.upper(), 72, 74, 34, x.fg(color), x.t, x.t0 - .1, 'SemiBold', .05, 'lm', shadow=not x.is_light)


def _anim_offset(anim, t, at):
    if anim == 'float': return 0, math.sin((t - at) * 2.2) * 10
    if anim == 'bob': return 0, -abs(math.sin((t - at) * 3.0)) * 12
    return 0, 0


def _draw_char_spec(c, x, spec, default_x=.5, default_y=.775, default_h=460):
    at = x.at('cue', 0.05, spec)
    p = prog(x.t, at, .38)
    if p <= 0: return
    ease = out_cubic(p)
    cx = W * spec.get('x', default_x)
    cy = H * spec.get('y', default_y)
    if 'move_to' in spec:
        mt = spec['move_to']
        tx = W * (mt[0] if isinstance(mt, (list, tuple)) else mt)
        ty = H * (mt[1] if isinstance(mt, (list, tuple)) and len(mt) > 1 else spec.get('y', default_y))
        mp = inout_cubic(prog(x.t, at, max(1.0, spec.get('move_dur', 2.2))))
        cx = cx + (tx - cx) * mp
        cy = cy + (ty - cy) * mp
    else:
        cy += 18 * (1 - ease)
    talk_at = x.at('talk_cue', 999, spec) if spec.get('talk_cue') else None
    talking = spec.get('talking') if 'talking' in spec else (talk_at is not None and x.t >= talk_at)
    draw_character(
        c, cx, cy,
        height=spec.get('height', default_h), t=x.t,
        role=spec.get('role', 'casual'), pose=spec.get('pose', 'idle'),
        expr=spec.get('expr', 'neutral'), facing=spec.get('facing', 'right'),
        skin=spec.get('skin', 'warm'), hair_style=spec.get('hair_style'),
        hair_color=spec.get('hair_color', 'dark'), outfit=spec.get('outfit'),
        top_color=spec.get('top_color'), pants_color=spec.get('pants_color'),
        accent_color=spec.get('accent_color'), glasses=spec.get('glasses'),
        beard=spec.get('beard', False), alpha=ease, anchor=spec.get('anchor', 'feet'),
        talking=talking, prop=spec.get('prop'),
    )
    if spec.get('label'):
        pill(c, spec['label'], cx, cy - spec.get('height', default_h) - 24, x.t, at + .2, spec.get('label_color', 'amber'), size=20)


def _draw_obj_spec(c, x, spec, default_x=.5, default_y=.55, default_size=280):
    at = x.at('cue', 0.1, spec)
    p = prog(x.t, at, .38)
    if p <= 0: return
    ease = out_back(p) if spec.get('anim', 'enter') == 'pop' else out_cubic(p)
    dx, dy = _anim_offset(spec.get('anim', 'float'), x.t, at)
    cx = W * spec.get('x', default_x) + dx
    cy = H * spec.get('y', default_y) + dy + (16 * (1 - clamp(ease)))
    sz = spec.get('size', default_size) * clamp(ease, .2, 1.08)
    if spec.get('anim') == 'pulse':
        sz *= 1.0 + 0.04 * math.sin(x.t * 3.5)
    # Soft shadow under floating object
    c.ellipse(cx, cy + sz * .48, sz * .28, sz * .06, fill='#06080D', alpha=0.22 * clamp(p * 2))
    draw_shape(
        c, spec.get('shape', 'lightbulb'), cx, cy, sz,
        spec.get('color', 'cyan'), alpha=clamp(p * 2),
        outline=INK, flip=spec.get('flip', False), t=x.t,
        accent=spec.get('accent'), glow=spec.get('glow', 0),
    )
    if spec.get('label'):
        text_in(c, spec['label'].upper(), cx, cy + sz * .56, 22, x.fg('cream'), x.t, at + .15, 'SemiBold', .08, shadow=not x.is_light)


def _draw_arrow(c, p0, p1, color, t, at, kind='arrow'):
    p = prog(t, at, .45)
    if p <= 0: return
    q = out_cubic(p)
    x0, y0 = p0; x1, y1 = p1
    ex, ey = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
    if kind == 'dashed':
        c.dashed(p0, p1, color, 4, .85, q=q)
    else:
        c.line([(x0, y0), (ex, ey)], INK, 9, .9)
        c.line([(x0, y0), (ex, ey)], color, 4.5, .95)
    # Animated energy dot traveling along link
    if q > .8:
        f = ((t - at) * 0.9) % 1.0
        c.ink_circle(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 7, fill='#FEF08A', alpha=.95, ow=2, shade=False)
    if q > .85:
        ang = math.atan2(y1 - y0, x1 - x0); hl = 18
        tip = (x1, y1)
        a1 = (x1 - hl * math.cos(ang - .45), y1 - hl * math.sin(ang - .45))
        a2 = (x1 - hl * math.cos(ang + .45), y1 - hl * math.sin(ang + .45))
        c.ink_poly([tip, a1, a2], fill=color, alpha=clamp((q - .85) / .15), ow=2.5, shade=False)


def hero_icon(c, x, spec):
    _draw_obj_spec(c, x, spec, default_x=.5, default_y=.62, default_size=340)


# ---------- upgraded cel-shaded line/prop helpers ----------
def draw_legs(c, cx, a):
    """Upgraded shaded & black-outlined legs (backward compatible with KEYWORD legs)."""
    col = '#1E293B'; shoe = '#0F172A'
    for dx in (-58, 58):
        c.ink_poly([(cx + dx - 34, -10), (cx + dx + 34, -10), (cx + dx + 22, H * .61), (cx + dx - 22, H * .61)], fill=col, alpha=a, ow=3.5)
        c.ink_ellipse(cx + dx + (16 if dx > 0 else -16), H * .63, 46, 17, fill=shoe, alpha=a, ow=3.5)


SHIELD = [(0, -1), (.8, -.7), (.8, .1), (.5, .6), (0, 1), (-.5, .6), (-.8, .1), (-.8, -.7), (0, -1)]
CHECK = [(-.38, .02), (-.1, .32), (.42, -.3)]
def draw_shield(c, cx, cy, size, q, color):
    k = size / 2
    if q >= .95:
        OBJECTS['shield'](c, cx, cy, size, 0., color=color)
        return
    c.line(partial([(cx + u * k, cy + v * k) for u, v in SHIELD], clamp(q * 1.4)), INK, 10, 1)
    c.line(partial([(cx + u * k, cy + v * k) for u, v in SHIELD], clamp(q * 1.4)), color, 6, 1)
    if q > .7: c.line(partial([(cx + u * k, cy + v * k) for u, v in CHECK], (q - .7) / .3), '#FFFFFF', 6, 1)


def draw_door(c, x0, y, x1, h, color, k=1., label_panels=True):
    w = (x1 - x0) * k
    if w < 6: return
    fill_col = '#784A2A' if color in ('#FFFFFF', 'cream', 'white') else color
    c.ink_rrect(x0, y, w, h, 8, fill=fill_col, alpha=.95, ow=3.2)
    if label_panels and w > 60:
        c.ink_rrect(x0 + w * .12, y + h * .14, w * .32, h * .72, 4, fill=shade_rgb(fill_col, 0.78), ow=2.2)
        c.ink_rrect(x0 + w * .56, y + h * .14, w * .32, h * .72, 4, fill=shade_rgb(fill_col, 0.78), ow=2.2)
        c.ink_circle(x0 + w * .93, y + h * .54, 6, fill='amber2', ow=2.0, shade=False)


# ---------- NEW visual-first scenes ----------
def scene_STORY(c, x):
    """Full illustrated animated scene: environment + realistic characters + black-outlined objects + connectors."""
    p, t = x.p, x.t
    title(c, x, p.get('title'))
    for conn in p.get('connectors', []):
        p0 = (W * conn['from'][0], H * conn['from'][1])
        p1 = (W * conn['to'][0], H * conn['to'][1])
        _draw_arrow(c, p0, p1, conn.get('color', 'amber'), t, x.at('cue', .4, conn), conn.get('kind', 'arrow'))
    for obj in p.get('objects', []):
        _draw_obj_spec(c, x, obj)
    for ch in p.get('characters', []):
        _draw_char_spec(c, x, ch)
    if p.get('caption'):
        pill(c, p['caption'], W / 2, H * .91, t, x.at('caption_cue', .3), p.get('caption_color', 'amber'), size=24)


def scene_PROCESS(c, x):
    """Animated step-by-step visual flow: 2-4 outlined objects/characters connected by moving flow arrows."""
    p, t = x.p, x.t
    title(c, x, p.get('title'))
    steps = p.get('steps', [])
    n = max(1, min(4, len(steps)))
    xs = [W * (.20 + .60 * i / max(1, n - 1)) for i in range(n)] if n > 1 else [W * .5]
    cy = H * .48
    sz = 230 if n <= 3 else 185
    for i in range(n - 1):
        at_link = x.at('cue', .3 + i * .5, steps[i + 1])
        _draw_arrow(c, (xs[i] + sz * .48, cy), (xs[i + 1] - sz * .48, cy), p.get('arrow_color', 'cyan'), t, at_link)
    for i, st in enumerate(steps[:n]):
        at = x.at('cue', .15 + i * .45, st)
        if st.get('character'):
            ch = dict(st['character']); ch.setdefault('x', xs[i] / W); ch.setdefault('y', .68); ch.setdefault('height', 310); ch.setdefault('cue', at - x.t0)
            _draw_char_spec(c, x, ch)
        else:
            obj = {'shape': st.get('shape', 'gear'), 'x': xs[i] / W, 'y': cy / H, 'size': sz,
                   'color': st.get('color', 'cyan'), 'accent': st.get('accent'), 'cue': st.get('cue', .15 + i * .45), 'anim': st.get('anim', 'float')}
            _draw_obj_spec(c, x, obj)
        if st.get('label'):
            text_in(c, st['label'].upper(), xs[i], H * .75, 24, x.fg('cream'), t, at + .15, 'SemiBold', .08, shadow=not x.is_light)
    if p.get('character'):
        _draw_char_spec(c, x, p['character'], default_x=.12, default_y=.86, default_h=300)


# ---------- Upgraded classic scenes (graphic-rich, low-text, black-outlined) ----------
def scene_KEYWORD(c, x):
    """Visual hero centerpiece (object or character) + concise headline (never a wordy slide)."""
    p, t = x.p, x.t
    has_visual = bool(p.get('icon') or p.get('character') or p.get('subject') or p.get('legs'))
    if p.get('legs'):
        a = prog(t, x.at('legs_cue', 0), .5); draw_legs(c, W * .25, out_cubic(a))
        r = prog(t, x.at('legs_cue', 0) + .5, 1.0)
        if 0 < r < 1: c.ellipse(W * .25, H * .34, 160 * r + 20, 30 * r + 4, outline='mint', width=3, oalpha=.8 * (1 - r))
    if p.get('shield'):
        draw_shield(c, W * .88, H * .18, 120, out_cubic(prog(t, x.at('shield_cue', .5), .6)), 'mint')

    if p.get('character'):
        _draw_char_spec(c, x, p['character'], default_x=.28, default_y=.82, default_h=480)
    if p.get('icon'):
        ic = dict(p['icon'])
        if p.get('character') and 'x' not in ic: ic['x'] = .66
        if 'y' not in ic: ic['y'] = .56 if p.get('word') else .52
        if 'size' not in ic: ic['size'] = 380
        _draw_obj_spec(c, x, ic)
    elif p.get('subject'):
        _draw_obj_spec(c, x, {'shape': p['subject'], 'x': .5, 'y': .58, 'size': 420, 'color': p.get('subject_color', 'shark'), 'cue': 0.1})

    wy = H * (.20 if has_visual else .46)
    if p.get('kicker') and not has_visual:
        text_in(c, p['kicker'].upper(), W / 2, H * .22, 20, x.fg('muted'), t, x.t0, 'SemiBold', .28)
    if p.get('pill'):
        pill(c, p['pill'], W / 2, H * (.11 if has_visual else .28), t, x.at('pill_cue', .25), p.get('pill_color', 'amber'), size=24)
    elif p.get('amber'):
        text_in(c, p['amber'].upper(), W / 2, H * (.11 if has_visual else .28), 32, p.get('amber_color', 'amber'), t, x.at('amber_cue', .25), 'Bold', .08, shadow=not x.is_light)

    if p.get('word'):
        default_sz = 112 if has_visual else 160
        sz = min(p.get('size', default_sz), 130 if has_visual else 175)
        tx = W * (.65 if (p.get('character') and not p.get('icon')) else .50)
        ty = H * (.45 if (p.get('character') and not p.get('icon')) else wy)
        keyword(c, p['word'], tx, ty, sz, t, x.at('word_cue', .35), x.fg(p.get('color', 'cream')))
        if p.get('strike') and t >= x.at('strike_cue', 1.0, lead=0):
            fsz = fit_size(p['word'], sz, W - 180, 'Bold', -.01); w = text_width(p['word'], fsz, 'Bold', -.01)
            q = out_cubic(prog(t, x.at('strike_cue', 1.0, lead=0), .5))
            c.line([(tx - w / 2, ty), (tx - w / 2 + w * q, ty)], 'coral', 10, .95, glow=5)


def scene_SPLIT(c, x):
    """Side-by-side visual contrast with large black-outlined objects/characters + animated barrier."""
    p, t = x.p, x.t
    title(c, x, p.get('title'))
    L = (W * .045, H * .18, W * .39, H * .68); R = (W * .565, H * .18, W * .39, H * .68)
    for side, (cx_, cy_, cw, ch), default_tint in ((p['left'], L, '#1E3A5F'), (p['right'], R, '#33293A')):
        at_s = x.at('cue', .1, side)
        a, dy = glass(c, cx_, cy_, cw, ch, t, at_s, tint=side.get('tint', default_tint), light=x.is_light)
        if not a: continue
        if side.get('title'):
            text_in(c, side['title'].upper(), cx_ + cw / 2, cy_ + 52, 34, x.fg('cream'), t, at_s, 'SemiBold', .04)
        scx, scy = cx_ + cw / 2, cy_ + ch * .54 + dy
        if side.get('character'):
            ch_spec = dict(side['character'])
            ch_spec.setdefault('x', scx / W); ch_spec.setdefault('y', (cy_ + ch * .90) / H); ch_spec.setdefault('height', 360)
            _draw_char_spec(c, x, ch_spec)
        else:
            count = side.get('count', 1)
            icon = side.get('icon', 'fish' if side is p['left'] else 'globe')
            col = side.get('color', 'cyan' if side is p['left'] else 'amber')
            if count > 1:
                for i in range(min(count, 6)):
                    q = out_cubic(prog(t, at_s + .15 + i * .1, .3))
                    if q > 0:
                        ox = cx_ + cw * (.24 + .52 * ((i * .43) % 1)) + 8 * math.sin(t + i)
                        oy = cy_ + ch * (.34 + .46 * ((i * .31) % 1)) + dy
                        draw_shape(c, icon, ox, oy, 115, col, alpha=a * q, wag=math.sin(t * 2 + i) * .06, t=t)
            else:
                draw_shape(c, icon, scx, scy, 260, col, alpha=a, t=t, accent=side.get('accent'))
        if side.get('label'):
            pill(c, side['label'], cx_ + cw / 2, cy_ + ch - 42, t, at_s + .35, side.get('color', 'cyan'), size=22)

    b = p.get('barrier')
    if b:
        bx = W / 2; a0 = x.at('cue', .8, b)
        if t >= a0:
            for y0 in range(int(H * .22), int(H * .82), 34):
                c.line([(bx, y0), (bx, y0 + 18)], INK, 7, .9)
                c.line([(bx, y0), (bx, y0 + 18)], 'coral', 3.5, .95)
            s_ = out_back(prog(t, a0, .25)) * 22
            c.ink_circle(bx, H * .52, 32, fill='coral', alpha=1., ow=3)
            c.line([(bx - s_ * .6, H * .52 - s_ * .6), (bx + s_ * .6, H * .52 + s_ * .6)], '#FFFFFF', 6)
            c.line([(bx - s_ * .6, H * .52 + s_ * .6), (bx + s_ * .6, H * .52 - s_ * .6)], '#FFFFFF', 6)
        if b.get('label'):
            pill(c, b['label'], bx, H * .14, t, x.at('label_cue', 1.4, b), 'coral', outline=True, size=22)

    tg = p.get('target')
    if tg:
        ta = x.at('cue', 1.6, tg); cx_, cy_ = R[0] + R[2] / 2, R[1] + R[3] * .54
        ring_pulse(c, cx_, cy_, 155 if p['right'].get('icon') else 44, t, ta, 'mint')
        if tg.get('icon') and not p['right'].get('icon') and not p['right'].get('character'):
            draw_shape(c, tg['icon'], cx_, cy_, 200, tg.get('color', 'mint'), alpha=out_cubic(prog(t, ta, .35)), t=t)
        if tg.get('label'):
            pill(c, tg['label'], cx_, cy_ + 165, t, ta + .4, 'mint', size=24)


def scene_SWARM(c, x):
    """Crowd of black-outlined objects + standout cel-shaded hero + expanding pulse ring."""
    p, t = x.p, x.t; cx_, cy_ = W / 2, H * .56; n = p.get('count', 12); icon = p.get('icon', 'fish')
    if p.get('word'):
        keyword(c, p['word'], W / 2, H * .13, 96, t, x.at('word_cue', .1), x.fg('cream'))
    rx, ry = 560, 240; st = x.at('swarm_cue', .2)
    for i in range(n):
        q = out_cubic(prog(t, st + i * .04, .3))
        if q > 0:
            ang = 2 * math.pi * i / n + .25 * math.sin(t * .4 + i) * .12
            draw_shape(c, icon, cx_ + rx * math.cos(ang), cy_ + ry * math.sin(ang), 110, '#64748B', alpha=.82 * q, flip=math.cos(ang) < 0, wag=math.sin(t * 2 + i) * .06, t=t)
    h0 = x.at('hero_cue', .5); q = out_cubic(prog(t, h0, .4))
    if q > 0:
        draw_shape(c, p.get('hero_icon', icon), cx_, cy_, 210, p.get('hero_color', 'coral'), alpha=q, glow=8, wag=math.sin(t * 2.4) * .07, t=t)
    r = out_cubic(prog(t, x.at('ring_cue', .8), max(.8, x.t1 - x.t0 - 1.1)))
    if r > 0: c.ellipse(cx_, cy_, 140 + (rx + 90 - 140) * r, 110 + (ry + 80 - 110) * r, outline='coral', width=4, oalpha=.85, glow=4)
    if p.get('label'):
        pill(c, p['label'], W / 2, H * .90, t, x.at('label_cue', .7), 'amber', size=24)


def scene_ANATOMY(c, x):
    """Large outlined subject (or character) + collision-free callouts + shaded inset card."""
    p, t = x.p, x.t; title(c, x, p.get('title'))
    subj = p.get('subject', 'bull_shark'); size = W * .48; cx_, cy_ = W * .45, H * .57
    a = out_cubic(prog(t, x.t0 - .2, .6))
    if subj == 'character' and p.get('character'):
        _draw_char_spec(c, x, p['character'], default_x=.45, default_y=.86, default_h=620)
        anchors = {'head': (0, -.75, .22, .22), 'body': (0, -.25, .36, .45), 'hand': (.25, -.25, .16, .16), 'feet': (0, .4, .25, .15)}
    else:
        draw_shape(c, subj, cx_, cy_, size, p.get('color', 'shark'), alpha=a, outline=INK, oalpha=a, glow=10, wag=math.sin(t * 2.1) * .045, t=t)
        anchors = (SHAPES.get(subj) or SHAPES['blob'])['anchors']

    placed = {'up': [], 'down': []}
    for co in p.get('callouts', []):
        an = co.get('anchor') or ('body' if 'body' in anchors else list(anchors)[0])
        ax, ay, hw, hh = anchor_xy(co.get('at') or anchors.get(an, (0, 0, .4, .3)), cx_, cy_, size)
        col = co.get('color', 'amber'); at_ = x.at('cue', .4, co)
        bracket(c, ax, ay, hw, hh, t, at_, col)
        side = co.get('side', 'up'); py = ay - hh - 88 if side == 'up' else ay + hh + 88
        px = clamp(ax, 220, W - 220)
        # Prevent callout pill overlap on same side
        for ox, oy in placed[side]:
            if abs(px - ox) < 260 and abs(py - oy) < 64:
                py += (-68 if side == 'up' else 68)
        py = clamp(py, 90, H - 70)
        placed[side].append((px, py))
        if t >= at_ + .05:
            q = out_cubic(prog(t, at_ + .05, .3))
            y_edge = py + (26 if side == 'up' else -26)
            y_tgt = ay + (-hh if side == 'up' else hh)
            c.line([(px, y_edge), (px + (ax - px) * q, y_edge + (y_tgt - y_edge) * q)], col, 2.5, .88)
        pill(c, co['text'], px, py, t, at_ + .05, col, size=24)

    ins = p.get('inset')
    if ins:
        w, h = W * .25, H * .30; x0, y0 = W - 64 - w, 64; at0 = x.at('cue', 1.6, ins)
        ga, dy = glass(c, x0, y0, w, h, t, at0, light=x.is_light)
        if ga:
            text_in(c, ins['label'].upper(), x0 + w / 2, y0 + 32 + dy, 16, x.fg('muted'), t, at0, 'SemiBold', .20)
            ma = anchors.get(ins.get('anchor', 'mouth'), anchors.get('mouth', anchors['body']))
            mx, my, _, _ = anchor_xy(ma, cx_, cy_, size)
            c.dashed((mx, my), (x0 + 10, y0 + h - 10), 'cyan', 2.5, .55 * ga, q=out_cubic(prog(t, at0, .5)))
            if ins.get('kind', 'teeth') == 'teeth':
                n = ins.get('count', 6); iw = (w - 60) / n; sera = x.at('serrated_cue', 99, ins) if ins.get('serrated_cue') else 1e9
                for i in range(n):
                    q = out_cubic(prog(t, at0 + .1 + i * .1, .25))
                    if q <= 0: continue
                    tx = x0 + 30 + i * iw; ty = y0 + 74 + dy; mid = (n // 2 - 1 <= i <= n // 2 + 1)
                    tri = [(tx + 6, ty), (tx + iw - 6, ty), (tx + iw / 2, ty + 116 * q)]
                    c.ink_poly(tri, fill='#FAF7F0', alpha=(1 if (mid or t < sera) else .45) * q, ow=2.2)
                    if t >= sera and mid:
                        zz = [(tx + 6 + (iw / 2 - 6) * (k / 8) + (4 if k % 2 else -4), ty + 116 * (k / 8)) for k in range(9)]
                        zz2 = [(tx + iw - 6 - (iw / 2 - 6) * (k / 8) + (-4 if k % 2 else 4), ty + 116 * (k / 8)) for k in range(9)]
                        s_ = clamp((t - sera) / .3); c.line(zz, 'coral', 3.5, s_); c.line(zz2, 'coral', 3.5, s_)
                if ins.get('serrated_label'): pill(c, ins['serrated_label'], x0 + w / 2, y0 + h + 44, t, sera, 'coral', size=22)
            else:
                S = c.s; cw, ch = int((w - 24) * S), int((h - 70) * S)
                sub = Canvas(Image.new('RGB', (cw, ch), rgb('navy2')), S); z = ins.get('zoom', 2.8)
                draw_shape(sub, subj, (w - 24) / 2 - (mx - cx_) * z, (h - 70) / 2 - (my - cy_) * z, size * z, p.get('color', 'shark'), outline=INK, ow=3, t=t)
                c.im.paste(sub.im, (int((x0 + 12) * S), int((y0 + 56 + dy) * S)))
                c.rrect(x0 + 12, y0 + 56 + dy, w - 24, h - 70, 6, fill=None, outline=INK, ow=2.5)


def _nice_step(mx):
    if mx <= 12: return 1
    raw = mx / 7.0
    mag = 10 ** math.floor(math.log10(max(1, raw)))
    for m in (1, 2, 5, 10):
        if m * mag >= raw: return int(m * mag)
    return int(10 * mag)


def scene_SCALE(c, x):
    """Animated ruler + clean tick spacing + outlined blocks/vehicles + optional human scale character."""
    p, t = x.p, x.t
    has_ch = bool(p.get('character'))
    x0, x1, ay = W * (.37 if has_ch else .27), W * .94, H * .34
    nx_pos = W * (.20 if has_ch else .10)
    mx = max(1, p.get('scale_max', math.ceil(p['value'])))
    if has_ch:
        _draw_char_spec(c, x, p['character'], default_x=.09, default_y=.78, default_h=380)
    elif p.get('tag'):
        draw_shape(c, p.get('icon', 'shark'), W * .09, H * .14, 140, 'shark', alpha=out_cubic(prog(t, x.t0 + .1, .4)), wag=math.sin(t * 2) * .05, t=t)
        pill(c, p['tag'], W * .10, H * .24, t, x.at('tag_cue', .2), 'amber', size=22)

    q = inout_cubic(prog(t, x.at('ruler_cue', .5), .7))
    if q > 0:
        c.line([(x0, ay), (x0 + (x1 - x0) * q, ay)], INK, 8)
        c.line([(x0, ay), (x0 + (x1 - x0) * q, ay)], 'cyan2', 4)
        step = _nice_step(mx)
        ticks = list(range(0, int(mx) + 1, step))
        if ticks[-1] != int(mx) and (mx - ticks[-1]) > step * .35:
            ticks.append(int(mx))
        for v in ticks:
            f = v / mx
            if f <= q + 1e-6:
                tx = x0 + (x1 - x0) * f
                c.line([(tx, ay - 12), (tx, ay + 12)], 'cyan2', 3)
                c.text(f"{v:,}", tx, ay - 34, 22, x.fg('muted'), 1, 'mm', 'SemiBold')

    land = x.land('value_cue', default=1.4); st = x.at('count_from', .6)
    if t >= st:
        v = count_value(t, st, land, p['value']); done = t >= land + .05
        if p.get('caps'): text_in(c, p['caps'].upper(), nx_pos, H * .30, 18, x.fg('muted'), t, st, 'SemiBold', .18, 'lm')
        txt = fmt(v, p['value'], done); c.text(txt, nx_pos, H * .40, 108, 'coral', 1, 'lm', 'Bold', tabular=True, shadow=True)
        if done and p.get('unit'):
            u = out_back(prog(t, land + .05, .22))
            c.text(p['unit'], nx_pos + text_width(txt, 108, 'Bold', 0, True) + 12, H * .405, 56 * max(.01, u), 'coral', clamp(u * 2), 'lm', 'Bold')

    for blk in p.get('blocks', []):
        a = x.at('cue', 1.6, blk); k = out_cubic(prog(t, a, .5))
        bx0 = x0 + (x1 - x0) * blk['from'] / mx; bx1 = x0 + (x1 - x0) * blk['to'] / mx
        if k > 0:
            col = blk.get('color', 'amber')
            if blk.get('kind', 'door') == 'door': draw_door(c, bx0, H * .425, bx1, H * .14, col, k)
            else: c.ink_rrect(bx0, H * .425, max(8, (bx1 - bx0) * k), H * .14, 8, fill=col, alpha=.9)
            pill(c, blk['label'], (bx0 + bx1) / 2, H * .62, t, a + .2, col if col != '#FFFFFF' else 'cream', size=22)

    wt = p.get('weight')
    if wt:
        st2 = x.at('count_from', 2.8, wt); land2 = x.land('cue', wt, 3.8)
        wx_pos = W * (.20 if has_ch else .14)
        if t >= st2:
            if wt.get('caps'): text_in(c, wt['caps'].upper(), wx_pos, H * .70, 18, x.fg('muted'), t, st2, 'SemiBold', .18, 'lm')
            v = count_value(t, st2, land2, wt['value']); done = t >= land2 + .05; txt = fmt(v, wt['value'], done)
            c.text(txt, wx_pos, H * .80, 108, 'coral', 1, 'lm', 'Bold', tabular=True, shadow=True)
            if done and wt.get('unit'):
                u = out_back(prog(t, land2 + .05, .22))
                c.text(wt['unit'], wx_pos + text_width(txt, 108, 'Bold', 0, True) + 12, H * .805, 56 * max(.01, u), 'coral', clamp(u * 2), 'lm', 'Bold')
        ia = prog(t, x.at('icon_cue', 4.2, wt), .5)
        if ia > 0 and wt.get('icon'):
            draw_shape(c, wt['icon'], W * .78, H * .76, W * .24, wt.get('color', 'coral'), alpha=out_cubic(ia), t=t)
            if wt.get('icon_label'):
                pill(c, wt['icon_label'], W * .78, H * .92, t, x.at('icon_cue', 4.2, wt) + .4, 'amber', size=22)


def scene_STAT(c, x):
    """Animated count-up paired with rich visual proof (object, character, or animated bar) instead of a naked number slide."""
    p, t = x.p, x.t
    has_visual = bool(p.get('icon') or p.get('character') or p.get('visual'))
    nx = W * (.62 if has_visual else .50)
    if p.get('character'):
        _draw_char_spec(c, x, p['character'], default_x=.22, default_y=.82, default_h=460)
    if p.get('icon'):
        _draw_obj_spec(c, x, {'shape': p['icon'], 'x': .28 if not p.get('character') else .38, 'y': .52,
                               'size': p.get('icon_size', 360), 'color': p.get('icon_color', 'cyan'), 'cue': .15})
    if p.get('kicker'):
        text_in(c, p['kicker'].upper(), nx, H * .27, 20, x.fg('muted'), t, x.t0, 'SemiBold', .24)
    st = x.at('count_from', .4); land = x.land('value_cue', default=1.6); val = p['value']
    if t >= st:
        v = count_value(t, st, land, val); done = t >= land + .05; txt = fmt(v, val, done)
        pre = p.get('prefix', ''); suf = p.get('suffix', '') if done else ''
        full = pre + txt + suf; size = fit_size(full, 165 if has_visual else 195, W * (.56 if has_visual else .78), 'Bold')
        c.text(full, nx, H * .47, size, 'coral', 1, 'mm', 'Bold', tabular=True, shadow=True)
        if done:
            if p.get('unit'):
                u = out_back(prog(t, land + .05, .22))
                c.text(p['unit'], nx, H * .47 + size * .62, 48 * max(.01, u), x.fg('cream'), clamp(u * 2), 'mm', 'Bold')
            if t < land + 1.6:
                ring_pulse(c, nx, H * .47, size * .75, t, land, 'coral', period=.9)
    if p.get('pill'):
        pill(c, p['pill'], nx, H * .74, t, x.at('pill_cue', 1.9), p.get('pill_color', 'amber'), size=26)


def scene_GRID(c, x):
    """Reading-order reveal of black-outlined animated object cards with concise labels."""
    p, t = x.p, x.t; items = p['items']; n = len(items); title(c, x, p.get('title'))
    cols = min(n, 4); rows = math.ceil(n / cols); cw, ch, gap = 380, 330, 38
    gx0 = (W - (cols * cw + (cols - 1) * gap)) / 2; gy0 = (H - (rows * ch + (rows - 1) * gap)) / 2 + 24
    for i, it in enumerate(items):
        r, k = divmod(i, cols); x0, y0 = gx0 + k * (cw + gap), gy0 + r * (ch + gap)
        at = x.at('cue', .25 + i * .30, it); a, dy = glass(c, x0, y0, cw, ch, t, at, light=x.is_light)
        if a:
            draw_shape(c, it.get('shape', 'gear'), x0 + cw / 2, y0 + ch * .42 + dy, 195, it.get('color', 'cyan'), alpha=a, wag=math.sin(t * 2 + i) * .05, t=t, accent=it.get('accent'))
            if it.get('label'):
                text_in(c, it['label'].upper(), x0 + cw / 2, y0 + ch - 46 + dy, 22, x.fg('cream'), t, at + .1, 'SemiBold', .10)


SCENES = {
    'STORY': scene_STORY,
    'PROCESS': scene_PROCESS,
    'KEYWORD': scene_KEYWORD,
    'RIVER': scene_KEYWORD,
    'SPLIT': scene_SPLIT,
    'SWARM': scene_SWARM,
    'ANATOMY': scene_ANATOMY,
    'SCALE': scene_SCALE,
    'STAT': scene_STAT,
    'GRID': scene_GRID,
}
