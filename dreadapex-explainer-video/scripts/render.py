#!/usr/bin/env python3
"""render.py beats.json voice.mp3 out.mp4 [--alignment alignment.json] [--ss 1.5] [--preview sheet.jpg] [--stills 1.5,6]
beats.json: {"script": "...", "settings": {...}, "shapes": {...}, "beats": [...]}"""
import sys, os, json, subprocess, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from dx_engine import *
from dx_scenes import SCENES, Ctx, find_cue, norm, ambient
import align as A

BG_DEFAULT = {'RIVER': 'river', 'STORY': 'studio', 'PROCESS': 'studio'}


def resolve(spec, al):
    """Return per-beat dict: words, t0 (first word), t1 (last word end), cut (boundary time to next), gap."""
    words = al['words']; beats = spec['beats']; idx = []; cur = 0
    for b in beats:
        f = b.get('from')
        if f is None or not idx: i = 0 if not idx else cur
        else:
            toks = [norm(w) for w in f.split() if norm(w)]; i = None
            for j in range(cur, len(words) - len(toks) + 1):
                if all(words[j + k]['norm'] == toks[k] for k in range(len(toks))): i = j; break
            if i is None: raise SystemExit(f"beat {b.get('id')}: 'from' text not found in narration after previous beat: {f!r}")
        idx.append(i); cur = i + 1
    idx.append(len(words)); out = []
    for k, b in enumerate(beats):
        ws = words[idx[k]:idx[k + 1]]
        if not ws: raise SystemExit(f"beat {b.get('id')} has no words")
        r = dict(beat=b, words=ws, t0=ws[0]['start'], t1=ws[-1]['end'])
        out.append(r)
    for k in range(len(out) - 1):
        gap = out[k + 1]['t0'] - out[k]['t1']; out[k]['gap'] = gap; out[k]['cut'] = (out[k]['t1'] + out[k + 1]['t0']) / 2
    out[-1]['gap'] = None; out[-1]['cut'] = 1e9
    return out


def fade_window(rs, k):
    """Cross-fade between beat k and k+1: 0.2-0.4 s, centred in the pause."""
    d = clamp(rs[k]['gap'], .2, .4); return rs[k]['cut'] - d / 2, d


def render_beat(r, t, s):
    b = r['beat']; kind = b.get('bg') or BG_DEFAULT.get(b['scene'], 'studio')
    im = bg_frame(kind, s, t); c = Canvas(im, s); ambient(c, kind, t)
    x = Ctx(b, t, r['words'], r['t0'], r['t1'], s, bg=kind)
    SCENES[b['scene']](c, x)
    # Slow camera drift: 1.2% zoom + subtle pan with high-quality BICUBIC resampling so black ink outlines stay razor-sharp
    p = clamp((t - r['t0']) / max(1., r['t1'] - r['t0'])); z = 1 + .012 * p; w, h = im.width, im.height
    cw, ch = w / z, h / z; ox = clamp((w - cw) / 2 + 10 * s * math.sin(p * 3), 0, w - cw); oy = (h - ch) / 2
    return im.resize((w, h), Image.BICUBIC, box=(ox, oy, ox + cw, oy + ch))


def frame_at(rs, t, s, wm, total):
    k = 0
    while k < len(rs) - 1 and t >= rs[k]['cut']: k += 1
    img = render_beat(rs[k], t, s)
    for j in (k - 1, k):
        if 0 <= j < len(rs) - 1:
            f0, d = fade_window(rs, j)
            if f0 <= t <= f0 + d:
                img = Image.blend(render_beat(rs[j], t, s), render_beat(rs[j + 1], t, s), inout_sine((t - f0) / d)); break
    if wm: Canvas(img, s).text(wm, W - 64, H - 48, 24, 'white', .28, 'rm', 'SemiBold')
    if s != 1: img = img.resize((W, H), Image.LANCZOS)
    return finish(img, int(round(t * FPS)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('beats'); ap.add_argument('voice'); ap.add_argument('out')
    ap.add_argument('--alignment'); ap.add_argument('--ss', type=float, default=1.5); ap.add_argument('--preview'); ap.add_argument('--stills')
    ap.add_argument('--crf', type=int, default=18); a = ap.parse_args()
    with open(a.beats, encoding='utf-8') as f:
        spec = json.load(f)
    for n, sh in spec.get('shapes', {}).items(): register_shape(n, **sh)
    if a.alignment and os.path.exists(a.alignment):
        with open(a.alignment, encoding='utf-8') as f: al = json.load(f)
    else:
        al = A.align(a.voice, spec['script'])
        with open('alignment.json', 'w', encoding='utf-8') as f: json.dump(al, f, indent=1)
    rs = resolve(spec, al); D = al['duration']; N = round((D + .3) * FPS); total = N / FPS
    wm = spec.get('settings', {}).get('watermark', ''); s = a.ss
    if a.stills:
        for tt in a.stills.split(','):
            Image.fromarray(np.clip(frame_at(rs, float(tt), s, wm, total), 0, 255).astype(np.uint8)).save(f"still_{float(tt):06.2f}.png")
    if a.preview:
        tiles = []
        for r in rs:
            tt = r['t0'] + .85 * (r['t1'] - r['t0'])
            tiles.append(Image.fromarray(np.clip(frame_at(rs, tt, 1, wm, total), 0, 255).astype(np.uint8)).resize((640, 360), Image.LANCZOS))
        cols = 3; rows = math.ceil(len(tiles) / cols); sheet = Image.new('RGB', (cols * 640, rows * 360))
        for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
        sheet.save(a.preview, quality=88); print('preview ->', a.preview)
    if a.stills or a.preview:
        return
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', a.voice,
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(a.crf), '-maxrate', '6M', '-bufsize', '12M',
           '-profile:v', 'high', '-level', '4.0', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '1',
           '-t', f'{total:.3f}', '-movflags', '+faststart', a.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS; arr = frame_at(rs, t, s, wm, total)
        fp = prog(t, total - .72, .68)
        if fp > 0: arr = arr * (1 - inout_sine(fp))
        enc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
        if i % 60 == 0: print(f'frame {i}/{N}', flush=True)
    enc.stdin.close(); enc.wait(); print('done ->', a.out)


if __name__ == '__main__': main()
