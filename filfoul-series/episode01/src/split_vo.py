"""Split each character's voice take into one clip per line.
Where ElevenLabs returned word timings (vo_truth.json), use them. Otherwise
choose cuts among detected silences by dynamic programming against a duration
model fitted on the timed voices.  `--eval` measures the DP on timed voices."""
import json, re, subprocess, sys, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(f'{ROOT}/src/cast_lines.json')); L, per = d['lines'], d['per']
T = json.load(open(f'{ROOT}/src/vo_truth.json'))

def feats(t): return [len(re.sub(r'[^\w]', '', t)), t.count('...'), len(re.findall(r'[.!?؟،:]', t)), 1]
X = []; Y = []
for c, m in T.items():
    for i, (a, b) in m.items(): X.append(feats(L[int(i)]['txt'])); Y.append(b - a)
COEF = np.linalg.lstsq(np.array(X, float), np.array(Y), rcond=None)[0]

def probe(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))

def dp_split(c, idx, src):
    dur = probe(src)
    log = subprocess.run(['ffmpeg','-i',src,'-af','silencedetect=n=-40dB:d=0.06','-f','null','-'],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    sil = [(a, b) for a, b in zip(st, en) if a > 0.05 and b < dur - 0.05]
    exp = np.array([max(0.4, np.dot(feats(L[i]['txt']), COEF)) for i in idx])
    gaps = 0.4 * (len(idx) - 1)
    exp = exp * (dur - gaps) / exp.sum()
    cum = np.cumsum(exp + 0.4)[:-1]  # predicted cut times
    pos = [s for s in sil]; m = len(pos); n = len(idx)
    INF = 1e18
    dp = np.full((n, m + 1), INF); bk = np.zeros((n, m + 1), int)
    # choose n-1 increasing silences; cost = (silence centre - predicted)^2 scaled - bonus for gap length
    for k in range(n - 1):
        for j in range(m):
            cen = (pos[j][0] + pos[j][1]) / 2; g = pos[j][1] - pos[j][0]
            local = ((cen - cum[k]) / 1.6) ** 2 - 0.8 * min(g, 0.8)
            if k == 0: dp[k][j] = local; continue
            best = INF; arg = -1
            for p in range(j):
                if dp[k-1][p] < best: best, arg = dp[k-1][p], p
            if arg >= 0: dp[k][j] = best + local; bk[k][j] = arg
    j = int(np.argmin(dp[n-2][:m])); ch = []
    for k in range(n - 2, -1, -1): ch.append(j); j = bk[k][j]
    ch = ch[::-1]
    bounds = []; prev = 0.0
    for k, i in enumerate(idx):
        if k < n - 1: a_end = pos[ch[k]][0]; nxt = pos[ch[k]][1]
        else: a_end = dur; nxt = dur
        bounds.append((prev, a_end)); prev = nxt
    return {str(i): b for i, b in zip(idx, bounds)}

if '--eval' in sys.argv:
    for c, m in T.items():
        idx = [int(i) for i in m]; got = dp_split(c, idx, f'{ROOT}/assets/vo_raw/{c}.mp3')
        err = [abs(got[i][0] - m[i][0]) for i in m]
        print(c, 'max start err %.2f' % max(err), 'bad', sum(e > 0.3 for e in err), '/', len(err))
    sys.exit()

out = {}
os.makedirs(f'{ROOT}/assets/vo', exist_ok=True)
for c, idx in per.items():
    src = f'{ROOT}/assets/vo_raw/{c}.mp3'
    B = T.get(c) or dp_split(c, idx, src)
    for i in idx:
        a, b = B[str(i)]
        a = max(0, a - 0.05); b = b + 0.12
        f = f'{ROOT}/assets/vo/L{i:02d}_{c}.wav'
        subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-ss',f'{a:.3f}','-to',f'{b:.3f}','-af','afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse,aresample=48000','-ac','1',f], check=True)
        out[i] = {'char': c, 'file': os.path.basename(f), 'dur': round(probe(f), 3)}
        print(f'{c:8s} L{i:02d} {a:7.2f}-{b:7.2f} {out[i]["dur"]:5.2f}s | {L[i]["txt"][:45]}')
json.dump(out, open(f'{ROOT}/src/vo_index.json', 'w'), indent=0)
