"""Locate UI labels in source frames via tesseract TSV (Output/onboarding/build/ocr/<name>.tsv).
Coordinates are in SOURCE pixels (before chrome crop / scaling)."""
import csv, os, re

OCR = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'Output', 'onboarding', 'build', 'ocr')
_cache = {}


def words(name):
    if name not in _cache:
        rows = []
        with open(os.path.join(OCR, name + '.tsv')) as fh:
            for r in csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE):
                t = (r.get('text') or '').strip()
                if t and float(r['conf']) > 20:
                    rows.append(dict(t=t, x=int(r['left']), y=int(r['top']), w=int(r['width']), h=int(r['height']),
                                     line=(r['block_num'], r['par_num'], r['line_num'])))
        _cache[name] = rows
    return _cache[name]


def norm(s):
    return re.sub(r'[^a-z0-9@.]', '', s.lower())


def find_all(name, phrase):
    """All occurrences of a (multi-word) phrase; returns list of (x, y, w, h)."""
    ws = words(name); toks = [norm(t) for t in phrase.split()]
    out = []
    for i in range(len(ws)):
        ok = True; j = i
        for k, tok in enumerate(toks):
            if j >= len(ws): ok = False; break
            if k == len(toks) - 1 and len(toks) > 1:
                if not norm(ws[j]['t']).startswith(tok): ok = False; break
            elif norm(ws[j]['t']) != tok and not (len(toks) == 1 and tok in norm(ws[j]['t'])): ok = False; break
            j += 1
        if ok:
            grp = ws[i:j]
            x0 = min(g['x'] for g in grp); y0 = min(g['y'] for g in grp)
            x1 = max(g['x'] + g['w'] for g in grp); y1 = max(g['y'] + g['h'] for g in grp)
            out.append((x0, y0, x1 - x0, y1 - y0))
    return out


def find(name, phrase, n=0):
    a = find_all(name, phrase)
    if not a:
        raise KeyError(f'{phrase!r} not found in {name}')
    return a[n]


def emails(name):
    return [(w['x'], w['y'], w['w'], w['h'], w['t']) for w in words(name) if '@' in w['t'] or 'gmail' in w['t'].lower()]
