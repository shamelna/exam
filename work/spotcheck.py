# -*- coding: utf-8 -*-
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
exec(open('work/validate.py', encoding='utf-8').read().split('seen = {}')[0].split("h = open('YBExam/index.html', encoding='utf-8').read()")[1])
h = open('YBExam/index.html', encoding='utf-8').read()
checks = ["Training is part of which phase?","Before and after comparison shows:",
"Solution selection criteria should include:","Implementation plan should include:",
"Communication during implementation should be:","Statistical process control focuses on:",
"Stakeholder analysis identifies:","In a Pareto analysis, the vital few are:",
"What does Kaizen mean?","Poka-Yoke means:","Cost-benefit analysis is used to:",
"The 5S methodology includes:","How many elements of waste"]
for s, e in find_arrays(h):
    for o in parse(h[s:e]):
        if o['q'] in checks:
            print(f"[{o['phase'][:1]}] {o['q']}")
            for i, opt in enumerate(o['options']):
                print(("   >" if i == o['correct'] else "    ") + opt[:75])
