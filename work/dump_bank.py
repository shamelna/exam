import re, json, collections
src = open(r'C:\Users\eng_a\Documents\Windsurf\kaizen academy\iassc-exam\YBExam\index.html', encoding='utf-8').read()
i = src.find('const exams')
j = src.find('\n];', i)
block = src[i:j]
qs = re.findall(r'q:\s*"((?:[^"\\]|\\.)*)"', block)
ph = re.findall(r'phase:\s*"([A-Za-z]+)"', block)
print('questions:', len(qs), 'phases:', len(ph))
assert len(qs) == len(ph) == 180
res = []
for fi in range(3):
    seg_q = qs[fi*60:(fi+1)*60]; seg_p = ph[fi*60:(fi+1)*60]
    res.append({'form': fi+1, 'phases': dict(collections.Counter(seg_p)), 'questions': seg_q})
    print('form', fi+1, dict(collections.Counter(seg_p)))
json.dump(res, open(r'C:\Users\eng_a\Documents\Windsurf\kaizen academy\iassc-exam\work\bank_dump.json','w',encoding='utf-8'), indent=1)
print('dumped')
