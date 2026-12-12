"""Turn the conversation text files in content-src/ into content/m1.json ... m7.json.

Run from anywhere:  python3 content-src/build.py
Level 7 is the University level. See README.md for the text format.
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = HERE
OUT = os.path.join(os.path.dirname(HERE), 'content')
THEMES = {'life', 'people', 'school', 'food', 'fun', 'shop', 'travel', 'health', 'nature', 'tech',
          'future', 'culture', 'talk', 'phone', 'sos', 'fix', 'feel', 'news', 'service', 'sport'}

for lv in range(1, 8):
    files = sorted(glob.glob(os.path.join(SRC, f'm{lv}.txt'))) + sorted(glob.glob(os.path.join(SRC, f'm{lv}-b*.txt')))
    if not files:
        continue
    topics = []
    t = None
    for raw in (line for f in files for line in open(f, encoding='utf-8')):
        line = raw.strip()
        if not line:
            continue
        if line.startswith('#'):
            th, en, tth = [x.strip() for x in line[1:].split('|')]
            assert th in THEMES, (lv, th)
            t = dict(id=f'm{lv}-b{len(topics) + 1:03d}', theme=th, en=en, th=tth, lines=[], words=[], talk=[])
            topics.append(t)
        elif line.startswith('='):
            t['words'] = [[y.strip() for y in x.split('|')] for x in line[1:].split(';')]
        elif line.startswith('?'):
            q = [x.strip() for x in line[1:].split('|')]
            assert len(q) == 3, (lv, line)
            t['talk'].append(q)
        else:
            sp, rest = line.split(':', 1)
            en, tth = [x.strip() for x in rest.split('|')]
            t['lines'].append([sp.strip(), en, tth])
    for t in topics:
        assert len(t['lines']) >= 4 and len(t['talk']) == 2 and all(len(w) == 2 for w in t['words']), t['id']
    titles = [t['en'] for t in topics]
    dupes = sorted({x for x in titles if titles.count(x) > 1})
    if dupes:
        print(f'  warning: level {lv} has repeated titles: {dupes}')
    with open(os.path.join(OUT, f'm{lv}.json'), 'w', encoding='utf-8') as fh:
        json.dump(topics, fh, ensure_ascii=False)
    print(lv, len(topics))
