#!/usr/bin/env python3
"""align.py voice.(mp3|wav|m4a) script.txt [-o alignment.json]
Offline aligner: FFmpeg silencedetect finds sentence boundaries; words are timed proportionally inside each sentence
(interior pauses used as anchors). Accuracy about +-0.2 s. Needs the EXACT spoken text."""
import sys, re, json, subprocess, argparse


def duration(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip())


def silences(path, noise=-35, d=.2):
    r = subprocess.run(['ffmpeg', '-i', path, '-af', f'silencedetect=noise={noise}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(m) for m in re.findall(r'silence_start: (-?[\d.]+)', r)]; en = [float(m) for m in re.findall(r'silence_end: ([\d.]+)', r)]
    out = []
    for i, s in enumerate(st): out.append((max(0, s), en[i] if i < len(en) else None))
    return out


def sentences(text):
    parts = []
    for line in text.strip().splitlines():
        parts += re.split(r'(?<=[.!?…])\s+', line.strip())
    return [p for p in parts if p.strip()]


def nrm(w): return re.sub(r"[^\w']", '', w.lower().replace('’', "'"))


def align(voice, text, noise=-35, mind=.2):
    D = duration(voice); sil = silences(voice, noise, mind)
    sents = sentences(text); K = len(sents)
    sil = [(s, e if e is not None else D) for s, e in sil]
    s0 = sil[0][1] if sil and sil[0][0] < .05 else 0.0
    e0 = sil[-1][0] if sil and sil[-1][1] >= D - .05 else D
    inner = [(s, e) for s, e in sil if s > s0 + .05 and e < e0 - .05]
    weights = [sum(len(nrm(w)) + 2 for w in s.split()) for s in sents]
    tot = sum(weights) or 1; cum = 0; exp = []
    for w in weights[:-1]: cum += w; exp.append(s0 + (e0 - s0) * cum / tot)
    chosen = []; conf = 'high'
    if K > 1:
        n = len(inner); INF = 1e9
        if n >= K - 1:
            cost = [[INF] * n for _ in range(K - 1)]; back = [[-1] * n for _ in range(K - 1)]
            for j in range(n): cost[0][j] = abs((inner[j][0] + inner[j][1]) / 2 - exp[0]) - 4 * (inner[j][1] - inner[j][0])
            for k in range(1, K - 1):
                for j in range(n):
                    c0 = abs((inner[j][0] + inner[j][1]) / 2 - exp[k]) - 4 * (inner[j][1] - inner[j][0]); best, bi = INF, -1
                    for i in range(j):
                        if cost[k - 1][i] < best: best, bi = cost[k - 1][i], i
                    if bi >= 0: cost[k][j] = best + c0; back[k][j] = bi
            j = min(range(n), key=lambda j: cost[K - 2][j]); seq = [j]
            for k in range(K - 2, 0, -1): j = back[k][j]; seq.append(j)
            chosen = [inner[j] for j in reversed(seq)]
        else:
            conf = 'low'; chosen = [(m - .06, m + .06) for m in exp]
    used = set(chosen); out_s = []; words = []
    for i, sen in enumerate(sents):
        a = s0 if i == 0 else chosen[i - 1][1]; b = e0 if i == K - 1 else chosen[i][0]
        inside = [(s, e) for s, e in inner if a < s and e < b and (s, e) not in used]
        toks = sen.split(); wts = []
        for tk in toks:
            wt = len(nrm(tk)) + 2
            if re.search(r'[,;:—-]$', tk): wt += 2
            wts.append(wt)
        segs = []; cur = a
        for s, e in inside: segs.append((cur, s)); cur = e
        segs.append((cur, b)); sp = sum(e - s for s, e in segs)
        def to_abs(u):
            for s, e in segs:
                if u <= e - s + 1e-9: return s + u
                u -= e - s
            return segs[-1][1]
        tw = sum(wts) or 1; acc = 0
        for tk, wt in zip(toks, wts):
            w0 = to_abs(sp * acc / tw); acc += wt; w1 = to_abs(sp * acc / tw)
            wd = {'w': tk, 'norm': nrm(tk), 'start': round(w0, 3), 'end': round(w1, 3), 's': i}
            if wd['norm']: words.append(wd)
        out_s.append({'text': sen, 'start': round(a, 3), 'end': round(b, 3)})
    return {'duration': D, 'confidence': conf, 'sentences': out_s, 'words': words, 'silences': sil}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('voice'); ap.add_argument('script'); ap.add_argument('-o', default='alignment.json')
    ap.add_argument('--noise', type=float, default=-35); ap.add_argument('--min-pause', type=float, default=.2)
    a = ap.parse_args()
    with open(a.script, encoding='utf-8') as f: script_txt = f.read()
    r = align(a.voice, script_txt, a.noise, a.min_pause)
    with open(a.o, 'w', encoding='utf-8') as f: json.dump(r, f, indent=1)
    print(f"{len(r['sentences'])} sentences, {len(r['words'])} words, confidence={r['confidence']} -> {a.o}")
    for s in r['sentences']: print(f"  {s['start']:6.2f}-{s['end']:6.2f}  {s['text'][:70]}")
