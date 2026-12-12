# -*- coding: utf-8 -*-
"""Rescope YBExam question bank to IASSC YB BOK (Define/Measure/Control only).
Retags mis-phased in-BOK questions, drops out-of-BOK items, adds new questions.
Target per form: 20 Define / 26 Measure / 14 Control = 60.
"""
import re, json, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
PATH = 'YBExam/index.html'
h = open(PATH, encoding='utf-8').read()

# ── 1. Extract each exam's questions array by bracket matching ───────────────
def find_questions_arrays(html):
    """Return list of (start,end) spans covering [...] contents of each questions:[...]"""
    spans = []
    for m in re.finditer(r'questions:\s*\[', html):
        i = m.end() - 1  # at '['
        depth = 0
        j = i
        while j < len(html):
            c = html[j]
            if c == '[': depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    spans.append((m.start(), j + 1))
                    break
            elif c == '"':
                # skip string literal
                j += 1
                while j < len(html) and html[j] != '"':
                    if html[j] == '\\': j += 1
                    j += 1
            j += 1
    return spans

spans = find_questions_arrays(h)
assert len(spans) == 3, f"expected 3 question arrays, found {len(spans)}"

def parse_questions(seg):
    """Parse question objects from an array segment; handles both field orders."""
    out = []
    # each object starts with { q:
    for m in re.finditer(r'\{\s*q\s*:', seg):
        start = m.end()
        # find end of this object: next '}' that closes the object
        # scan from start for ' }' at depth 0 of brackets
        j = start; depth = 0; instr = False; k = start
        while k < len(seg):
            c = seg[k]
            if instr:
                if c == '\\': k += 1
                elif c == '"': instr = False
            else:
                if c == '"': instr = True
                elif c == '[': depth += 1
                elif c == ']': depth -= 1
                elif c == '}' and depth == 0:
                    break
            k += 1
        body = seg[start:k]
        qm = re.match(r'\s*"(.*?)"\s*,', body, re.S)
        q = qm.group(1)
        rest = body[qm.end():]
        pm = re.search(r'phase\s*:\s*"([^"]+)"', rest)
        om = re.search(r'options\s*:\s*\[(.*?)\]', rest, re.S)
        cm = re.search(r'correct\s*:\s*(\d+)', rest)
        opts = re.findall(r'"((?:[^"\\]|\\.)*)"', om.group(1))
        out.append(dict(q=q, phase=pm.group(1), options=opts, correct=int(cm.group(1))))
    return out

exams = [parse_questions(h[s:e]) for s, e in spans]
for i, ex in enumerate(exams, 1):
    print(f"exam {i}: parsed {len(ex)}")
assert all(len(e) == 60 for e in exams)

# ── 2. Retag + drop maps ─────────────────────────────────────────────────────
RETAG = {
  # exam 1 (Analyze->Measure/Define, Improve->Control, Control->Define lean defs)
  "A Fishbone diagram is also known as:": "Measure",
  "The main categories in a Fishbone diagram typically include:": "Measure",
  "What does the Pareto Principle state?": "Define",
  "A Pareto chart is:": "Define",
  "The mean is:": "Measure",
  "The median is:": "Measure",
  "The mode is:": "Measure",
  "Standard deviation measures:": "Measure",
  "A histogram displays:": "Measure",
  "A scatter diagram is used to:": "Measure",
  "Correlation measures:": "Measure",
  "A correlation coefficient of +1 indicates:": "Measure",
  "Brainstorming is used to:": "Measure",
  "What does Kaizen mean?": "Control",
  "Poka-Yoke means:": "Control",
  "Cost-benefit analysis is used to:": "Control",
  "How many elements of waste does Lean identify?": "Define",
  "The 7 wastes of Lean include:": "Define",
  "The 5S methodology includes:": "Define",
  # exam 2
  "Root cause analysis aims to:": "Measure",
  "The 5 Whys technique is used to:": "Measure",
  "Range is calculated as:": "Measure",
  "Variance is:": "Measure",
  "A box plot displays:": "Measure",
  "Normal distribution is:": "Measure",
  "Stratification is used to:": "Measure",
  "A correlation coefficient of −0.9 indicates:": "Measure",
  "Correlation does NOT imply:": "Measure",
  "Impact-Effort Matrix is used to:": "Control",
  "Change management is important because:": "Control",
  "Training is part of which phase?": "Control",
  "Stakeholder analysis identifies:": "Define",
  "Standard Work means:": "Control",
  # exam 3
  "Data stratification helps:": "Measure",
  "Multi-vari analysis examines:": "Measure",
  "Positional variation refers to:": "Measure",
  "Cyclical variation refers to:": "Measure",
  "Temporal variation refers to:": "Measure",
  "Confidence interval provides:": "Measure",
  "Sample size affects:": "Measure",
  "Outliers are:": "Measure",
  "A run chart displays:": "Measure",
  "In a Pareto analysis, the vital few are:": "Define",
  "Statistical process control focuses on:": "Control",
  "Data collection should be:": "Measure",
  "Solution selection criteria should include:": "Control",
  "Implementation plan should include:": "Control",
  "Communication during implementation should be:": "Control",
  "Resistance to change can be reduced by:": "Control",
  "Process documentation should:": "Control",
  "Before and after comparison shows:": "Control",
}

DROP = {
  "The primary goal of the Analyze phase is to:",
  "Statistical significance is typically determined using:",
  "A p-value less than 0.05 typically indicates:",
  "The Improve phase focuses on:",
  "Pilot testing is important because it:",
  "A solution that eliminates the root cause is:",
  "Quick wins are:",
  "In hypothesis testing, the null hypothesis typically states:",
  "Type I error occurs when:",
  "Type II error occurs when:",
  "The Central Limit Theorem states that:",
  "ANOVA is used to:",
  "Chi-square test is used for:",
  "Design of Experiments (DOE) is used to:",
  "Benchmarking involves:",
  "Force Field Analysis examines:",
  "Regression analysis is used to:",
  "R-squared in regression indicates:",
  "Residual analysis examines:",
  "What is the purpose of a pilot test?",
  "Failure Mode Effects Analysis (FMEA) in Improve phase:",
}

NEW = {
 1: [  # exam 1 needs Control +7
  ("Kanban is best described as:",
   ["A statistical control test","A visual signal that triggers the movement or production of work","An inspection checklist","A section of the project charter"], 1, "Control"),
  ("Which of the following is an example of poka-yoke (mistake proofing)?",
   ["Increasing inspection staff","A form that cannot be submitted until all required fields are completed","Running larger batches","Adding a final check at the end of the line"], 1, "Control"),
  ("In a Control Plan, the Response Plan defines:",
   ["The project's business case","Actions to take when a monitored measure signals an out-of-control condition","The training schedule for new belts","The list of project stakeholders"], 1, "Control"),
  ("The best way to prevent an improved process from drifting back to old performance is to:",
   ["Remove all process documentation","Monitor key metrics against control limits and follow the Control Plan","Audit the process once a year","Stop collecting data"], 1, "Control"),
  ("Documented standard work in the Control phase ensures:",
   ["Operators choose their own preferred methods","Everyone performs the process the same, agreed best-known way","The process no longer needs measurement","Variation disappears from the data"], 1, "Control"),
  ("After a project closes, the Control Plan is owned and maintained by:",
   ["The project Champion","The Process Owner","The Master Black Belt","The external customer"], 1, "Control"),
  ("Sustaining 5S gains (the Sustain step) typically relies on:",
   ["Occasional one-off clean-up events","Scheduled audits, visual checks and making the standards habitual","Buying new equipment","Removing the work instructions"], 1, "Control"),
 ],
 2: [  # exam 2 needs Define +4, Measure +2, Control +3
  ("FTY (First Time Yield) is calculated as:",
   ["Units shipped / units ordered","Units passing a step without rework / units entering the step","Total defects / total units","Cycle time / takt time"], 1, "Define"),
  ("Rolled Throughput Yield (RTY) is:",
   ["The sum of all defects in the process","The product of the first-time yields of all process steps","The yield of the final process step only","1 minus the DPMO"], 1, "Define"),
  ("Which of the seven wastes is often considered the most serious because it generates the other wastes?",
   ["Waiting","Overproduction","Motion","Correction"], 1, "Define"),
  ("Lean thinking originated primarily from:",
   ["General Electric in the 1980s","The Toyota Production System","The ISO 9000 quality standards","The Motorola reliability labs"], 1, "Define"),
  ("The Anderson-Darling test is used in Measure to check whether:",
   ["Two process means are equal","The data follow a normal distribution","The gauges are repeatable","The process is lean"], 1, "Measure"),
  ("A Gage R&R result is generally considered acceptable when the measurement system contributes:",
   ["Less than 10% of total variation","Between 30% and 50% of total variation","More than 50% of total variation","Exactly 25% of total variation"], 0, "Measure"),
  ("Kanban supports a pull system by:",
   ["Producing large batches ahead of demand","Signalling upstream to produce or move items only when downstream needs them","Locking the work schedule a year ahead","Replacing standardised work"], 1, "Control"),
  ("The Response Plan in a Control Plan is triggered when:",
   ["The project charter is signed","A monitored characteristic goes out of control or outside specification","The fiscal year ends","A belt is reassigned"], 1, "Control"),
  ("In the Control phase, cost-benefit analysis is used to:",
   ["Select the project team","Confirm the improvement's ongoing benefits justify the cost of sustaining it","Choose the measurement sample size","Write the problem statement"], 1, "Control"),
 ],
 3: [  # exam 3 needs Define +4, Measure +1
  ("DPU (Defects Per Unit) is calculated as:",
   ["Total units / total defects","Total defects / total units","Defects / opportunities x 1,000,000","Units passed / units entered"], 1, "Define"),
  ("DPMO is calculated as:",
   ["Defects / units x 100","(Defects / (units x opportunities)) x 1,000,000","Units / defects x 1,000,000","DPU x cycle time"], 1, "Define"),
  ("A Yellow Belt's typical role in a Six Sigma project is:",
   ["Leading enterprise-wide deployments","Serving as a team member and supporting or leading limited-scope improvements","Approving all project budgets","Designing experiments"], 1, "Define"),
  ("Which of the seven wastes describes unnecessary movement of materials or products between locations?",
   ["Motion","Conveyance (transportation)","Overprocessing","Inventory"], 1, "Define"),
  ("In an FMEA, a high Severity score means:",
   ["The failure occurs frequently","The effect of the failure on the customer is serious","The failure is easy to detect","The process is stable"], 1, "Measure"),
 ],
}

# ── 3. Apply retag/drop, then rebuild each exam grouped by phase ─────────────
def rebuild(idx, qs):
    kept = []
    for o in qs:
        if o["q"] in DROP:
            continue
        o["phase"] = RETAG.get(o["q"], o["phase"])
        assert o["phase"] in ("Define", "Measure", "Control"), o["q"]
        kept.append(o)
    # group by phase, preserving original order
    groups = {"Define": [], "Measure": [], "Control": []}
    for o in kept:
        groups[o["phase"]].append(o)
    for q, opts, c, ph in NEW[idx]:
        groups[ph].append(dict(q=q, options=opts, correct=c, phase=ph))
    counts = {k: len(v) for k, v in groups.items()}
    print(f"exam {idx}: {counts} total {sum(counts.values())}")
    assert counts == {"Define": 20, "Measure": 26, "Control": 14}, counts
    ordered = groups["Define"] + groups["Measure"] + groups["Control"]
    return ordered

new_exams = [rebuild(i, ex) for i, ex in enumerate(exams, 1)]

# ── 4. Emit JS, preserving each exam's field-order style ─────────────────────
def js(s):
    return json.dumps(s, ensure_ascii=False)

def emit(idx, qs):
    lines = ['          // Define (1–20)']
    for n, o in enumerate(qs, 1):
        if n == 21: lines.append('          // Measure (21–46)')
        if n == 47: lines.append('          // Control (47–60)')
        opts = '[' + ','.join(js(x) for x in o["options"]) + ']'
        if idx == 1:
            lines.append(f'          {{ q:{js(o["q"])}, options:{opts}, correct:{o["correct"]}, phase:"{o["phase"]}" }},')
        else:
            lines.append(f'          {{ q:{js(o["q"])}, phase:"{o["phase"]}", options:{opts}, correct:{o["correct"]} }},')
    return '\n'.join(lines)

# rebuild from last span backwards so offsets stay valid
for idx in (3, 2, 1):
    s, e = spans[idx - 1]
    seg = h[s:e]
    open_bracket = seg.index('[')
    body = emit(idx, new_exams[idx - 1])
    h = h[:s] + 'questions: [\n' + body + '\n        ]' + h[e:]

# ── 5. Copy + code fixes ─────────────────────────────────────────────────────
h = h.replace(
 '"60 questions covering all five DMAIC phases — a complete simulation of the IASSC Yellow Belt exam format."',
 '"60 questions covering Define, Measure and Control — aligned to the IASSC Yellow Belt Body of Knowledge."')
h = h.replace(
 '"60 additional questions exploring edge cases, applied concepts, and deeper DMAIC knowledge across all phases."',
 '"60 additional questions covering Define, Measure and Control — aligned to the IASSC Yellow Belt Body of Knowledge."')
h = h.replace(
 '"The final set of 60 questions rounding out comprehensive preparation across all DMAIC phases and Lean concepts."',
 '"The final set of 60 questions covering Define, Measure and Control — complete IASSC Yellow Belt exam preparation."')
h = h.replace(
 'const phases = { Define:{ c:0,t:0 }, Measure:{ c:0,t:0 }, Analyze:{ c:0,t:0 }, Improve:{ c:0,t:0 }, Control:{ c:0,t:0 } };',
 'const phases = { Define:{ c:0,t:0 }, Measure:{ c:0,t:0 }, Control:{ c:0,t:0 } };')
h = h.replace(
 'if (q.phase) { phases[q.phase].t++; }',
 'if (q.phase && phases[q.phase]) { phases[q.phase].t++; }')
h = h.replace(
 'if (q.phase) phases[q.phase].c++;',
 'if (q.phase && phases[q.phase]) phases[q.phase].c++;')
h = h.replace('setTimeLeft(3600)', 'setTimeLeft(7200)')
h = h.replace(
 '180 questions across three full-length practice exams — 60 minutes each, covering all five DMAIC phases.',
 '180 questions across three full-length practice exams — 120 minutes each, covering the full IASSC Yellow Belt Body of Knowledge: Define, Measure and Control.')

open(PATH, 'w', encoding='utf-8').write(h)
print("written", len(h))
