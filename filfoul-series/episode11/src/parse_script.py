import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md = open(sys.argv[1]).read()
M = {'فلفول': 'filfoul', 'لولو': 'lulu', 'بندق': 'bunduq', 'زقزوق': 'zaq', 'العم كعكة': 'kaka', 'سليم': 'salim',
     'الجدة نعناعة': 'nanaa', 'الأستاذ فهمان': 'fahman', 'العم سعيد': 'saeed', 'الجميع': 'filfoul'}
lines = []; sc = 0; chorus = {}
for ln in md.splitlines():
    m = re.match(r'### المشهد (\d+)', ln)
    if m: sc = int(m[1]); continue
    m = re.match(r'\d+\. \*\*(.+?):\*\* (.+)', ln)
    if m:
        if m[1] == 'الجميع': chorus[str(len(lines))] = 'all'
        lines.append(dict(sc=sc, who=M[m[1]], txt=m[2].strip()))
per = {}
for i, l in enumerate(lines): per.setdefault(l['who'], []).append(i)
json.dump(dict(lines=lines, per=per, chorus=chorus), open(f'{ROOT}/src/cast_lines.json', 'w'), ensure_ascii=False, indent=0)
def tts(t): return t.replace('«', '').replace('»', '')
for c, idx in per.items():
    open(f'{ROOT}/src/script_{c}.txt', 'w').write('\n\n'.join(tts(lines[i]['txt']) for i in idx))
print(len(lines), chorus, {c: v for c, v in per.items()})
