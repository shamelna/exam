# -*- coding: utf-8 -*-
import re, sys, io, json
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
h = open('YBExam/index.html', encoding='utf-8').read()

def find_arrays(html):
    spans = []
    for m in re.finditer(r'questions:\s*\[', html):
        i = m.end()-1; depth = 0; j = i
        while j < len(html):
            c = html[j]
            if c == '[': depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0: spans.append((m.start(), j+1)); break
            elif c == '"':
                j += 1
                while j < len(html) and html[j] != '"':
                    if html[j] == '\\': j += 1
                    j += 1
            j += 1
    return spans

def parse(seg):
    out = []
    for m in re.finditer(r'\{\s*q\s*:', seg):
        start = m.end(); depth = 0; instr = False; k = start
        while k < len(seg):
            c = seg[k]
            if instr:
                if c == '\\': k += 1
                elif c == '"': instr = False
            else:
                if c == '"': instr = True
                elif c == '[': depth += 1
                elif c == ']': depth -= 1
                elif c == '}' and depth == 0: break
            k += 1
        body = seg[start:k]
        qm = re.match(r'\s*"(.*?)"\s*,', body, re.S)
        q = qm.group(1); rest = body[qm.end():]
        pm = re.search(r'phase\s*:\s*"([^"]+)"', rest)
        om = re.search(r'options\s*:\s*\[(.*?)\]', rest, re.S)
        cm = re.search(r'correct\s*:\s*(\d+)', rest)
        opts = re.findall(r'"((?:[^"\\]|\\.)*)"', om.group(1))
        out.append(dict(q=q, phase=pm.group(1), options=opts, correct=int(cm.group(1))))
    return out

seen = {}; ok = True; total = 0
for idx, (s, e) in enumerate(find_arrays(h), 1):
    qs = parse(h[s:e]); total += len(qs)
    c = Counter(o['phase'] for o in qs)
    print(f"exam {idx}: n={len(qs)} {dict(c)}")
    assert set(c) <= {"Define", "Measure", "Control"}, c
    for o in qs:
        if not (0 <= o['correct'] < len(o['options'])):
            print("  BAD idx:", o['q'][:60]); ok = False
        if len(o['options']) != 4:
            print("  OPTS!=4:", o['q'][:60]); ok = False
        k = o['q'].lower().strip()
        if k in seen:
            print(f"  DUP exam{seen[k]}:", o['q'][:60]); ok = False
        seen[k] = idx
print("total:", total, "|", "VALID" if ok else "PROBLEMS")

m = re.search(r'const exams = (\[.*?\]);', h, re.S)
open('work/exams.js', 'w', encoding='utf-8').write('module.exports=' + m.group(1))
print("exams.js:", len(m.group(1)))
