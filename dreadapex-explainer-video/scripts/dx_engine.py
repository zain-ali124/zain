"""DreadApex engine core: modern palette, cel-shaded/black-ink Canvas, layered backgrounds, finish, shape bridge."""
import math, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
INK = '#0B0E14'
INK_SOFT = '#1C2432'

PAL = {
    # Ink & Neutrals
    'ink': '#0B0E14', 'ink_soft': '#1C2432', 'black': '#0B0E14',
    'cream': '#FAF7F0', 'ivory': '#FAF7F0', 'white': '#FFFFFF',
    'muted': '#94A3B8', 'slate': '#334155', 'steel': '#64748B',
    'navy': '#0F172A', 'navy2': '#1E293B', 'dark': '#111827',
    # Vibrant Editorial & Animation Accents
    'cyan': '#38BDF8', 'cyan2': '#7DD3FC', 'sky': '#0EA5E9',
    'teal': '#14B8A6', 'shark': '#2E8EA6', 'body': '#24526E',
    'coral': '#FF5E5B', 'red': '#EF4444', 'rose': '#F43F5E',
    'amber': '#F59E0B', 'amber2': '#FCD34D', 'gold': '#EAB308',
    'mint': '#10B981', 'mint2': '#6EE7B7', 'leaf': '#22C55E',
    'indigo': '#6366F1', 'violet': '#8B5CF6',
    'sand': '#E5D3B3', 'wood': '#8C5A3C', 'sepia': '#2D2F2C',
}


def rgb(c):
    if isinstance(c, (tuple, list)):
        return tuple(int(clamp(v, 0, 255)) for v in c[:3])
    c = PAL.get(c, c).lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def shade_rgb(c, factor=0.72):
    r, g, b = rgb(c)
    return (int(clamp(r * factor, 0, 255)), int(clamp(g * factor, 0, 255)), int(clamp(b * factor, 0, 255)))


def mix_rgb(c1, c2, t):
    r1, g1, b1 = rgb(c1); r2, g2, b2 = rgb(c2)
    return (int(r1 + (r2 - r1) * t), int(g1 + (g2 - g1) * t), int(b1 + (b2 - b1) * t))


def clamp(v, a=0., b=1.): return max(a, min(b, v))
def prog(t, t0, d): return clamp((t - t0) / d) if d > 0 else (1. if t >= t0 else 0.)
def out_cubic(p): return 1 - (1 - p) ** 3
def inout_cubic(p): return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def inout_sine(p): return -(math.cos(math.pi * p) - 1) / 2
def out_back(p, k=1.3):
    p = p - 1
    return 1 + (k + 1) * p ** 3 + k * p ** 2


# ---------- fonts ----------
_FONTS = {}
def _find(name):
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(here, '..', 'assets', 'fonts'), '/usr/share/fonts', '/usr/local/share/fonts', os.path.expanduser('~/.fonts')):
        if os.path.isdir(d):
            hits = glob.glob(os.path.join(d, '**', name), recursive=True)
            if hits: return hits[0]


def font(weight, px):
    px = max(4, int(round(px))); k = (weight, px)
    if k not in _FONTS:
        p = (_find(f'Poppins-{weight}.ttf') or (weight == 'SemiBold' and _find('Poppins-Medium.ttf'))
             or _find('Poppins-Bold.ttf') or _find('DejaVuSans-Bold.ttf'))
        if p:
            _FONTS[k] = ImageFont.truetype(p, px)
        else:
            _FONTS[k] = ImageFont.load_default()
    return _FONTS[k]


def text_width(s, size, weight='Bold', track=0, tabular=False):
    f = font(weight, size)
    cw = [f.getlength('0') if (tabular and ch.isdigit()) else f.getlength(ch) for ch in s]
    return (sum(cw) + track * size * (len(s) - 1)) if (track or tabular) else f.getlength(s)


def fit_size(s, size, maxw, weight='Bold', track=0):
    w = text_width(s, size, weight, track)
    return size if w <= maxw else size * maxw / max(1., w)


# ---------- canvas ----------
class Canvas:
    """Draw in 1920x1080 design pixels; `s` supersampling factor handled internally."""
    def __init__(self, im, s=1):
        self.im, self.s = im, s
        self.d = ImageDraw.Draw(im, 'RGBA')

    def _c(self, color, a=1.): return rgb(color) + (int(255 * clamp(a)),)
    def _w(self, w): return max(1, int(round(w * self.s)))

    def _glow(self, bbox, fn, color, radius, gain=1.6):
        S = self.s; pad = int(radius * S * 3) + 2
        x0, y0, x1, y1 = [int(v * S) for v in bbox]
        x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(self.im.width, x1), min(self.im.height, y1)
        if cx1 <= cx0 or cy1 <= cy0: return
        tmp = Image.new('RGBA', (x1 - x0, y1 - y0), rgb(color) + (0,))
        fn(ImageDraw.Draw(tmp), -x0, -y0)
        tmp = tmp.filter(ImageFilter.GaussianBlur(radius * S))
        a = tmp.getchannel('A').point(lambda v: min(255, int(v * gain)))
        box = (cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)
        self.im.paste(tmp.crop(box).convert('RGB'), (cx0, cy0), a.crop(box))

    @staticmethod
    def _bbox(pts):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def _stroke_closed(self, P, color, width, alpha):
        if len(P) < 2 or alpha <= .01: return
        w = self._w(width)
        col = self._c(color, alpha)
        # Wrap first two points so joint='curve' closes seamlessly without a notch at P[0]
        closed = P + ([P[0], P[1]] if len(P) > 2 else [P[0]])
        self.d.line(closed, fill=col, width=w, joint='curve')

    def poly(self, pts, fill=None, alpha=1., outline=None, width=3., oalpha=1., glow=0):
        if (alpha <= .01 and oalpha <= .01) or len(pts) < 3: return
        S = self.s; P = [(x * S, y * S) for x, y in pts]
        if glow and (outline is not None or fill is not None):
            gc = outline if outline is not None else fill
            def fn(d, ox, oy):
                Q = [(x + ox, y + oy) for x, y in P]
                if outline is not None: d.line(Q + [Q[0], Q[1]], fill=self._c(outline, 1), width=self._w(width), joint='curve')
                else: d.polygon(Q, fill=self._c(fill, 1))
            self._glow(self._bbox(pts), fn, gc, glow, 1.5 * (oalpha if outline is not None else alpha))
        if fill is not None and alpha > .01:
            self.d.polygon(P, fill=self._c(fill, alpha))
        if outline is not None and oalpha > .01:
            self._stroke_closed(P, outline, width, oalpha)

    def ink_poly(self, pts, fill, alpha=1., ow=3.2, outline=INK, shade=0.78, hi=None, glow=0):
        """Cel-shaded polygon with bold animated black ink outline."""
        if alpha <= .01 or len(pts) < 3: return
        self.poly(pts, fill=fill, alpha=alpha, outline=None, glow=glow)
        if shade and shade < 1.0:
            # Subtle bottom-right shadow band clipped inside polygon via offset inner slice
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            sh_pts = [(cx + (x - cx) * 0.88 + 2, cy + (y - cy) * 0.88 + 3) if y > cy else (x, y) for x, y in pts]
            # Draw lower-half shadow polygon safely
            low = [p for p in sh_pts]
            if len(low) >= 3:
                self.poly([(p[0], max(cy, p[1])) if p[1] < cy else p for p in pts], fill=shade_rgb(fill, shade), alpha=alpha * .45)
        if hi:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            hi_pts = [(cx + (x - cx) * 0.78 - 2, cy + (y - cy) * 0.78 - 2) for x, y in pts if y <= cy + 2]
            if len(hi_pts) >= 3:
                self.poly(hi_pts, fill=hi, alpha=alpha * .32)
        if outline is not None:
            self._stroke_closed([(x * self.s, y * self.s) for x, y in pts], outline, ow, alpha)

    def line(self, pts, color, width=3., alpha=1., glow=0):
        if alpha <= .01 or len(pts) < 2: return
        S = self.s; P = [(x * S, y * S) for x, y in pts]
        if glow:
            def fn(d, ox, oy): d.line([(x + ox, y + oy) for x, y in P], fill=self._c(color, 1), width=self._w(width), joint='curve')
            self._glow(self._bbox(pts), fn, color, glow, 1.5 * alpha)
        self.d.line(P, fill=self._c(color, alpha), width=self._w(width), joint='curve')
        r = self._w(width) / 2
        for q in (P[0], P[-1]):
            self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=self._c(color, alpha))

    def capsule(self, p0, p1, r0, r1, fill, alpha=1., outline=INK, ow=3., shade=True, bend=0.):
        """Smooth anatomical tapered limb / capsule between p0 (radius r0) and p1 (radius r1) with black ink outline."""
        if alpha <= .01: return
        x0, y0 = p0; x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-3:
            self.circle(x0, y0, max(r0, r1), fill=fill, alpha=alpha, outline=outline, width=ow, oalpha=alpha)
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        # Midpoint bow for natural muscle curvature
        mx, my = (x0 + x1) * .5 + nx * bend, (y0 + y1) * .5 + ny * bend
        rm = (r0 + r1) * .52
        pts = []
        ang0 = math.atan2(ny, nx)
        # Cap around p0 (from +normal back to -normal)
        for i in range(7):
            a = ang0 + math.pi * i / 6
            pts.append((x0 + math.cos(a) * r0, y0 + math.sin(a) * r0))
        # Midpoint side 1
        pts.append((mx - nx * rm, my - ny * rm))
        # Cap around p1 (from -normal to +normal)
        for i in range(7):
            a = ang0 + math.pi + math.pi * i / 6
            pts.append((x1 + math.cos(a) * r1, y1 + math.sin(a) * r1))
        # Midpoint side 2
        pts.append((mx + nx * rm, my + ny * rm))
        self.poly(pts, fill=fill, alpha=alpha, outline=None)
        if shade:
            # Darken back/underside edge inside capsule
            sh_pts = [
                (x0 - nx * r0 * .15, y0 - ny * r0 * .15),
                (mx - nx * rm * .25, my - ny * rm * .25),
                (x1 - nx * r1 * .15, y1 - ny * r1 * .15),
                (x1 + nx * r1 * .92, y1 + ny * r1 * .92),
                (mx + nx * rm * .92, my + ny * rm * .92),
                (x0 + nx * r0 * .92, y0 + ny * r0 * .92),
            ]
            self.poly(sh_pts, fill=shade_rgb(fill, 0.78), alpha=alpha * .45)
        if outline is not None:
            self._stroke_closed([(x * self.s, y * self.s) for x, y in pts], outline, ow, alpha)

    def dashed(self, p0, p1, color, width=2., alpha=1., dash=14, gap=10, q=1.):
        (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0)
        if L < 1: return
        ux, uy = (x1 - x0) / L, (y1 - y0) / L; pos = 0
        while pos < L * q:
            e = min(pos + dash, L * q)
            self.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * e, y0 + uy * e)], color, width, alpha)
            pos += dash + gap

    def ellipse(self, x, y, rx, ry, fill=None, alpha=1., outline=None, width=2., oalpha=1., glow=0):
        if (alpha <= .01 and oalpha <= .01) or rx <= 0 or ry <= 0: return
        S = self.s; box = [(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S]
        if glow and (outline is not None or fill is not None):
            gc = outline if outline is not None else fill
            def fn(d, ox, oy):
                b2 = [box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy]
                if outline is not None: d.ellipse(b2, outline=self._c(outline, 1), width=self._w(width))
                else: d.ellipse(b2, fill=self._c(fill, 1))
            self._glow((x - rx, y - ry, x + rx, y + ry), fn, gc, glow, 1.4 * (oalpha if outline is not None else alpha))
        self.d.ellipse(box, fill=self._c(fill, alpha) if fill is not None else None,
                       outline=self._c(outline, oalpha) if outline is not None else None, width=self._w(width))

    def ink_ellipse(self, x, y, rx, ry, fill, alpha=1., ow=3., outline=INK, shade=True, glow=0):
        if alpha <= .01 or rx <= 0 or ry <= 0: return
        self.ellipse(x, y, rx, ry, fill=fill, alpha=alpha, outline=None, glow=glow)
        if shade:
            self.ellipse(x + rx * .12, y + ry * .16, rx * .84, ry * .80, fill=shade_rgb(fill, 0.80), alpha=alpha * .45)
            self.ellipse(x - rx * .26, y - ry * .28, rx * .32, ry * .22, fill=mix_rgb(fill, 'white', 0.45), alpha=alpha * .38)
        if outline is not None:
            self.ellipse(x, y, rx, ry, fill=None, outline=outline, width=ow, oalpha=alpha)

    def circle(self, x, y, r, **kw): self.ellipse(x, y, r, r, **kw)
    def ink_circle(self, x, y, r, **kw): self.ink_ellipse(x, y, r, r, **kw)

    def rrect(self, x, y, w, h, r, fill=None, alpha=1., outline=None, ow=2., oalpha=1., glow=0):
        if (alpha <= .01 and oalpha <= .01) or w <= 0 or h <= 0: return
        S = self.s; r = min(r, w / 2, h / 2); box = [x * S, y * S, (x + w) * S, (y + h) * S]
        if glow and outline is not None:
            def fn(d, ox, oy): d.rounded_rectangle([box[0] + ox, box[1] + oy, box[2] + ox, box[3] + oy], r * S, outline=self._c(outline, 1), width=self._w(ow))
            self._glow((x, y, x + w, y + h), fn, outline, glow, 1.5 * oalpha)
        self.d.rounded_rectangle(box, radius=r * S, fill=self._c(fill, alpha) if fill is not None else None,
                                 outline=self._c(outline, oalpha) if outline is not None else None, width=self._w(ow))

    def ink_rrect(self, x, y, w, h, r, fill, alpha=1., ow=3., outline=INK, shade=True, glow=0):
        if alpha <= .01 or w <= 0 or h <= 0: return
        self.rrect(x, y, w, h, r, fill=fill, alpha=alpha, outline=None, glow=glow)
        if shade and h > 10:
            self.rrect(x + 2, y + h * .58, w - 4, h * .40, max(2, r * .6), fill=shade_rgb(fill, 0.80), alpha=alpha * .45)
        if outline is not None:
            self.rrect(x, y, w, h, r, fill=None, outline=outline, ow=ow, oalpha=alpha)

    def text(self, s_, x, y, size, color, alpha=1., anchor='mm', weight='Bold', track=0., shadow=False, tabular=False, stroke=0):
        if alpha <= .01 or not s_: return
        S = self.s; f = font(weight, size * S); tr = track * size * S
        sh = (8, 12, 18, int(255 * .45 * alpha)); off = size * .045 * S
        sw = max(0, int(round(stroke * S)))
        sc = self._c(INK, alpha) if sw else None
        if not track and not tabular:
            if shadow: self.d.text((x * S, y * S + off), s_, font=f, fill=sh, anchor=anchor)
            self.d.text((x * S, y * S), s_, font=f, fill=self._c(color, alpha), anchor=anchor, stroke_width=sw, stroke_fill=sc); return
        cw = [f.getlength('0') if (tabular and ch.isdigit()) else f.getlength(ch) for ch in s_]
        total = sum(cw) + tr * (len(s_) - 1); h, v = anchor[0], anchor[1]
        x0 = x * S - (total / 2 if h == 'm' else total if h == 'r' else 0)
        for ch, w in zip(s_, cw):
            if shadow: self.d.text((x0 + w / 2, y * S + off), ch, font=f, fill=sh, anchor='m' + v)
            self.d.text((x0 + w / 2, y * S), ch, font=f, fill=self._c(color, alpha), anchor='m' + v, stroke_width=sw, stroke_fill=sc)
            x0 += w + tr


# ---------- atmospheric backgrounds ----------
_BG = {}
_NOISE = None
_RAYS = None

LIGHT_BGS = {'daylight', 'paper', 'light', 'sky'}


def _grad(stops):
    ys = np.linspace(0, 1, H)
    cols = np.array([rgb(c) for _, c in stops], np.float32); pos = [p for p, _ in stops]
    col = np.stack([np.interp(ys, pos, cols[:, k]) for k in range(3)], 1)
    return np.repeat(col[:, None, :], W, 1)


def _radial_lift(arr, cx, cy, rx, ry, lift_rgb, strength=0.35):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    m = np.exp(-d2 * 1.4)[..., None] * strength
    target = np.array(lift_rgb, np.float32)[None, None, :]
    return arr * (1 - m) + target * m


def _bg_array(kind):
    if kind in _BG: return _BG[kind]
    if kind == 'river':
        arr = _grad([(0, '#2C3E4C'), (.32, '#5F7A82'), (.345, '#466866'), (.72, '#243C3D'), (1, '#122224')])
        arr = _radial_lift(arr, W * .5, H * .35, W * .45, H * .3, (175, 210, 200), 0.22)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        wl = int(H * .34); d.rectangle([0, wl, W, wl + 4], fill=(235, 248, 245, 165))
    elif kind == 'deep':
        arr = _grad([(0, '#136F8A'), (.42, '#0D4A61'), (1, '#06202E')])
        arr = _radial_lift(arr, W * .5, H * .25, W * .45, H * .4, (56, 189, 248), 0.25)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    elif kind in ('daylight', 'sky'):
        arr = _grad([(0, '#4FA8DC'), (.45, '#9BD7F5'), (.76, '#DDF2FD'), (.765, '#4F8F64'), (1, '#2E5D40')])
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        # Distant rolling hills
        hill = [(0, int(H * .76)), (260, int(H * .66)), (620, int(H * .72)), (980, int(H * .63)), (1380, int(H * .71)), (1720, int(H * .65)), (W, int(H * .73)), (W, int(H * .77)), (0, int(H * .77))]
        d.polygon(hill, fill=(104, 158, 134, 185))
        d.line([(0, int(H * .765)), (W, int(H * .765))], fill=(11, 14, 20, 200), width=3)
    elif kind in ('paper', 'light'):
        arr = _grad([(0, '#F6F3EC'), (.77, '#EAE4D7'), (.775, '#DDD5C5'), (1, '#CFC5B2')])
        arr = _radial_lift(arr, W * .5, H * .45, W * .45, H * .4, (255, 255, 255), 0.35)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        d.line([(0, int(H * .775)), (W, int(H * .775))], fill=(140, 130, 115, 110), width=2)
    elif kind == 'sunset':
        arr = _grad([(0, '#2B1E4A'), (.35, '#8A3B63'), (.65, '#E27A4E'), (.77, '#F7C873'), (.775, '#2A2236'), (1, '#171221')])
        arr = _radial_lift(arr, W * .5, H * .68, W * .28, H * .22, (254, 232, 165), 0.45)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        ridge = [(0, int(H * .77)), (220, int(H * .67)), (460, int(H * .73)), (780, int(H * .64)), (1100, int(H * .72)), (1460, int(H * .63)), (1760, int(H * .70)), (W, int(H * .68)), (W, int(H * .78)), (0, int(H * .78))]
        d.polygon(ridge, fill=(48, 32, 66, 220))
        d.line([(0, int(H * .775)), (W, int(H * .775))], fill=(11, 14, 20, 220), width=3)
    elif kind == 'city':
        arr = _grad([(0, '#1B283C'), (.55, '#334B69'), (.77, '#4B6787'), (.775, '#1D2430'), (1, '#11161F')])
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        rng = np.random.default_rng(42)
        bx = -20
        while bx < W + 40:
            bw = int(rng.integers(75, 145)); bh = int(rng.integers(140, 390))
            by = int(H * .775) - bh
            d.rectangle([bx, by, bx + bw, int(H * .775)], fill=(28, 41, 61, 235), outline=(11, 14, 20, 180), width=2)
            for wy in range(by + 18, int(H * .775) - 24, 34):
                for wx in range(bx + 14, bx + bw - 18, 26):
                    if rng.random() > 0.42:
                        d.rectangle([wx, wy, wx + 12, wy + 18], fill=(252, 211, 109, int(rng.integers(110, 210))))
            bx += bw + int(rng.integers(6, 22))
        d.line([(0, int(H * .775)), (W, int(H * .775))], fill=(11, 14, 20, 230), width=3)
    elif kind in ('lab', 'office'):
        arr = _grad([(0, '#263447'), (.77, '#354861'), (.775, '#1F2937'), (1, '#141B26')])
        arr = _radial_lift(arr, W * .5, H * .44, W * .45, H * .36, (94, 130, 170), 0.30)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        # Subtle architectural wall panels & floor horizon
        for gx in range(160, W, 320):
            d.line([(gx, 0), (gx, int(H * .775))], fill=(255, 255, 255, 14), width=2)
        d.line([(0, int(H * .775)), (W, int(H * .775))], fill=(11, 14, 20, 220), width=3)
    elif kind == 'midnight':
        arr = _grad([(0, '#0D1326'), (.6, '#1B2547'), (.78, '#28365E'), (.785, '#131A2D'), (1, '#090D18')])
        arr = _radial_lift(arr, W * .5, H * .46, W * .42, H * .35, (72, 95, 165), 0.25)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        rng = np.random.default_rng(19)
        for _ in range(70):
            sx, sy, sr = int(rng.integers(20, W - 20)), int(rng.integers(20, int(H * .72))), int(rng.integers(1, 3))
            d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(248, 250, 252, int(rng.integers(90, 220))))
        d.line([(0, int(H * .78)), (W, int(H * .78))], fill=(11, 14, 20, 220), width=3)
    elif kind == 'data':
        arr = _grad([(0, '#132033'), (1, '#1E344D')])
        arr = _radial_lift(arr, W * .5, H * .48, W * .45, H * .4, (58, 108, 150), 0.34)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        for r in range(180, 1500, 190):
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=(125, 211, 252, 18), width=2)
    else:  # 'studio' (new clean default — luminous center so black outlines pop cleanly!)
        arr = _grad([(0, '#22344A'), (.77, '#344E6E'), (.775, '#253447'), (1, '#1A2536')])
        arr = _radial_lift(arr, W * .5, H * .46, W * .46, H * .38, (102, 146, 192), 0.38)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
        d.line([(0, int(H * .775)), (W, int(H * .775))], fill=(11, 14, 20, 220), width=3)
    _BG[kind] = np.asarray(im, np.float32)
    return _BG[kind]


def _noise():
    global _NOISE
    if _NOISE is None:
        rng = np.random.default_rng(7)
        n = rng.normal(size=(H // 70 + 4, W // 70 + 4)).astype(np.float32)
        n = np.asarray(Image.fromarray(n).resize((W + 80, H + 80), Image.BICUBIC), np.float32)
        _NOISE = n / (np.abs(n).max() + 1e-6) * 9
    return _NOISE


def _rays():
    global _RAYS
    if _RAYS is None:
        lay = Image.new('L', (W + 400, H), 0); d = ImageDraw.Draw(lay)
        rng = np.random.default_rng(3)
        for _ in range(7):
            x = int(rng.uniform(100, W + 200)); w = int(rng.uniform(50, 150))
            d.polygon([(x, 0), (x + w, 0), (x + w - 380, H), (x - 380, H)], fill=int(rng.uniform(18, 40)))
        _RAYS = lay.filter(ImageFilter.GaussianBlur(30))
    return _RAYS


def bg_frame(kind, s, t):
    kind = kind or 'studio'
    arr = _bg_array(kind); nz = _noise()
    ox = int(40 + 30 * math.sin(t * .25)); oy = int(40 + 22 * math.cos(t * .2))
    im = Image.fromarray(np.clip(arr + nz[oy:oy + H, ox:ox + W, None], 0, 255).astype(np.uint8))
    if kind in ('river', 'deep', 'lab'):
        col = '#C9E6DF' if kind == 'river' else '#9ED2DB' if kind == 'deep' else '#CBD5E1'
        sh = int(60 * math.sin(t * .3)) + 150
        im.paste(Image.new('RGB', (W, H), rgb(col)), (0, 0), _rays().crop((sh, 0, sh + W, H)))
    if s != 1: im = im.resize((int(W * s), int(H * s)), Image.BILINEAR)
    return im


def ambient(c, kind, t):
    """Always-moving atmospheric layer: clouds on daylight/sunset, dust/bubbles/bokeh elsewhere."""
    kind = kind or 'studio'
    if kind in ('daylight', 'sky', 'sunset'):
        # Soft drifting cel clouds
        cloud_col = '#FFFFFF' if kind != 'sunset' else '#FDE68A'
        alpha = .55 if kind != 'sunset' else .28
        for i, (cx0, cy0, sc, sp) in enumerate([(260, 175, 1.0, 12), (880, 130, 0.8, 9), (1500, 210, 1.15, 14)]):
            cx = (cx0 + sp * t) % (W + 320) - 160
            for dx, dy, rx, ry in [(0, 0, 78, 34), (-52, 10, 48, 26), (54, 12, 50, 25)]:
                c.ellipse(cx + dx * sc, cy0 + dy * sc, rx * sc, ry * sc, fill=cloud_col, alpha=alpha)
    rng = np.random.default_rng(11)
    col = '#94A3B8' if kind in LIGHT_BGS else '#E2E8F0' if kind in ('studio', 'lab', 'city') else '#7DD3FC'
    for i in range(32):
        x0, y0, sp, ph, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 20), rng.uniform(0, 6.28), rng.uniform(1.5, 3.2)
        x = (x0 + 12 * math.sin(t * .5 + ph)) % W; y = (y0 - sp * t) % H
        c.circle(x, y, r, fill=col, alpha=.14)
    if kind == 'data':
        a = t * .45; cx, cy = W / 2, H / 2
        c.line([(cx, cy), (cx + 1300 * math.cos(a), cy + 1300 * math.sin(a))], 'cyan2', 2, .05)


_VIG = None; _GRAIN = None
def finish(img, i):
    """Subtle vignette (-20% at corners) + clean film grain sigma 1.2. img: PIL RGB at WxH. Returns float32 HxWx3."""
    global _VIG, _GRAIN
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _VIG = (1 - .20 * np.clip(r, 0, 1) ** 2.2)[..., None].astype(np.float32)
        _GRAIN = np.random.default_rng(5).normal(0, 1.2, (H + 64, W + 64)).astype(np.float32)
    rng = np.random.default_rng(i); ox, oy = int(rng.integers(0, 64)), int(rng.integers(0, 64))
    return np.asarray(img, np.float32) * _VIG + _GRAIN[oy:oy + H, ox:ox + W, None]


# ---------- shapes bridge (unit square -1..1, facing +x, y down) ----------
def chaikin(pts, n=1):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [(.75 * p[0] + .25 * q[0], .75 * p[1] + .25 * q[1]), (.25 * p[0] + .75 * q[0], .25 * p[1] + .75 * q[1])]
        pts = out
    return pts


_SHARK = [(1.0, .05), (.85, -.10), (.65, -.20), (.40, -.26), (.22, -.30), (.12, -.62), (.0, -.30), (-.25, -.22), (-.55, -.14),
          (-.78, -.07), (-1.0, -.55), (-.90, -.02), (-.98, .30), (-.78, .06), (-.55, .14), (-.25, .22), (.10, .26),
          (.18, .30), (.05, .52), (.30, .28), (.55, .20), (.80, .12), (.95, .09)]
def _circle(r, n=28): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]

SHAPES = {
    'shark': {'body': chaikin(_SHARK, 2), 'lines': [], 'dots': [(.78, -.05, .03, 'cream')],
              'anchors': {'body': (0, 0, .5, .3), 'snout': (.93, .05, .16, .13), 'eye': (.78, -.05, .06, .06), 'mouth': (.8, .14, .14, .06), 'fin': (.1, -.45, .18, .2)}},
    'bull_shark': {'body': chaikin([(x, y * 1.22) for x, y in _SHARK], 2),
                   'lines': [[(.46, -.20), (.43, -.02)], [(.40, -.21), (.37, -.01)], [(.34, -.21), (.31, 0)]],
                   'dots': [(.74, -.07, .03, 'cream')],
                   'anchors': {'body': (0, 0, .55, .36), 'snout': (.93, .05, .17, .15), 'eye': (.74, -.07, .07, .07), 'mouth': (.80, .17, .15, .07), 'fin': (.1, -.5, .2, .24)}},
    'person': {'body': chaikin([(-.35, -.15), (-.2, -.28), (.2, -.28), (.35, -.15), (.30, .35), (.12, .35), (.10, .95), (-.10, .95), (-.12, .35), (-.30, .35)], 1),
               'lines': [], 'dots': [(0, -.52, .17, 'body')], 'anchors': {'body': (0, .2, .4, .75), 'head': (0, -.52, .2, .2)}},
    'fish': {'body': chaikin([(.9, 0), (.5, -.3), (0, -.34), (-.5, -.14), (-.9, -.45), (-.8, 0), (-.9, .45), (-.5, .14), (0, .34), (.5, .3)], 1),
             'lines': [], 'dots': [(.6, -.05, .04, 'cream')], 'anchors': {'body': (0, 0, .6, .3)}},
    'dot': {'body': _circle(.5), 'lines': [], 'dots': [], 'anchors': {'body': (0, 0, .5, .5)}},
    'square': {'body': [(-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6)], 'lines': [], 'dots': [], 'anchors': {'body': (0, 0, .6, .6)}},
    'blob': {'body': chaikin([(.9, 0), (.5, -.5), (-.3, -.6), (-.8, -.2), (-.7, .4), (-.1, .6), (.6, .45)], 2), 'lines': [], 'dots': [],
             'anchors': {'body': (0, 0, .7, .5)}},
}


def register_shape(name, body, lines=None, dots=None, anchors=None, smooth=0):
    """body: [[x,y],...] in -1..1 unit box facing +x (y down). anchors: {name: [ux,uy,hw,hh]}."""
    b = [tuple(p) for p in body]
    SHAPES[name] = {'body': chaikin(b, smooth) if smooth else b, 'lines': lines or [], 'dots': [tuple(d) for d in (dots or [])],
                    'anchors': {k: tuple(v) for k, v in (anchors or {'body': (0, 0, .6, .4)}).items()}}


def draw_shape(c, name, cx, cy, size, color, alpha=1., outline=INK, oalpha=1., glow=0, wag=0., flip=False, ow=3., t=0., accent=None):
    """Draw a rich object if available in dx_objects, else custom/built-in polygon with bold black outline & shading."""
    from dx_objects import OBJECTS
    if name in OBJECTS:
        OBJECTS[name](c, cx, cy, size, t, color=color, accent=accent, alpha=alpha, ow=ow, outline=outline, flip=flip, wag=wag, glow=glow)
        return
    if name == 'person':
        from dx_characters import draw_character
        draw_character(c, cx, cy + size * .46, size * 1.1, t, pose='idle', facing='left' if flip else 'right', alpha=alpha, ow=ow)
        return
    sh = SHAPES.get(name) or SHAPES['blob']; k = size / 2
    def tr(ux, uy):
        if flip: ux = -ux
        return (cx + ux * k, cy + uy * k + wag * k * ((1 - ux) / 2) ** 2)
    pts = [tr(*p) for p in sh['body']]
    c.ink_poly(pts, fill=color, alpha=alpha, ow=ow, outline=outline if oalpha > .01 else None, glow=glow)
    for ln in sh['lines']:
        c.line([tr(*p) for p in ln], INK_SOFT, max(2, size * .01), alpha)
    for ux, uy, r, kind in sh['dots']:
        px, py = tr(ux, uy)
        c.ink_circle(px, py, max(2.5, r * k), fill=(color if kind == 'body' else 'cream'), alpha=alpha, ow=max(1.5, ow * .6), shade=False)


def anchor_xy(a, cx, cy, size):
    ux, uy, hw, hh = a; k = size / 2
    return cx + ux * k, cy + uy * k, hw * k, hh * k
