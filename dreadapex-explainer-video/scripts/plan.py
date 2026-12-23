#!/usr/bin/env python3
"""plan.py beats.json voice [--alignment alignment.json] -> validates cues, low text density, spoken numbers, visuals, pauses."""
import sys, os, json, re, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dx_scenes import find_cue
import align as A, render as R

NUMW = {
    'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
    'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16,
    'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
    'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000,
    'million': 1e6, 'billion': 1e9, 'half': .5,
}
TEXT_KEYS = {'word', 'amber', 'kicker', 'label', 'title', 'pill', 'text', 'tag', 'icon_label', 'serrated_label', 'caps', 'caption'}


def walk(o, path, f):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, path + [k], f); f(k, v, path)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, path + [i], f)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('beats'); ap.add_argument('voice'); ap.add_argument('--alignment'); a = ap.parse_args()
    with open(a.beats, encoding='utf-8') as f: spec = json.load(f)
    if a.alignment and os.path.exists(a.alignment):
        with open(a.alignment, encoding='utf-8') as f: al = json.load(f)
    else:
        al = A.align(a.voice, spec['script'])
    rs = R.resolve(spec, al); bad = 0
    print(f"audio {al['duration']:.2f}s  alignment confidence: {al['confidence']}")
    for k, r in enumerate(rs):
        b = r['beat']; p = b.get('params', {}); msgs = []; raw = ' '.join(w['w'] for w in r['words']).lower()
        text_items = []

        def chk(key, v, path):
            if key.endswith('cue') or key == 'cue' or key in ('serrated_cue', 'icon_cue', 'talk_cue'):
                if isinstance(v, str) and not find_cue(r['words'], v):
                    msgs.append(f"cue not in beat narration: {key}={v!r}")
            if key in TEXT_KEYS and isinstance(v, str) and v.strip():
                wc = len(v.split())
                text_items.append(wc)
                if wc > 4:
                    msgs.append(f"on-screen text > 4 words ({wc}): {v!r} (keep labels ultra-short so it doesn't look like slides)")
            if key == 'value' and isinstance(v, (int, float)):
                s = f'{v:g}'; ok = s in raw.replace(',', '') or any(NUMW.get(w) == v for w in re.findall(r'[a-z]+', raw)) or str(int(v)) in raw.replace(',', '')
                if not ok: msgs.append(f"number {v} is not spoken in this beat (spoken numbers only)")

        walk(p, [], chk)
        if len(text_items) > 4 or sum(text_items) > 10:
            msgs.append(f"too much text in beat ({sum(text_items)} words across {len(text_items)} elements) — replace text with characters/objects")
        if b['scene'] in ('KEYWORD', 'STAT') and not any(p.get(x) for x in ('icon', 'character', 'subject', 'legs')):
            msgs.append(f"slide-like text-only {b['scene']} beat — add 'character' or 'icon' so visuals carry the frame")
        gap = r['gap']
        if gap is not None and gap < .2:
            msgs.append(f"pause before next beat is only {gap:.2f}s (cut should sit in a >=0.2s silence)")
        print(f"[{b.get('id', k)}] {b['scene']:8s} {r['t0']:6.2f}-{r['t1']:6.2f}  gap->next {gap if gap is None else round(gap,2)}  {raw[:60]}")
        for m in msgs: print('    !', m); bad += 1
    print('OK' if not bad else f'{bad} warning(s)')


if __name__ == '__main__': main()
