"""Align lines to a voice take by counting pauses: every punctuation group
inside a line and every line break yields one pause.  Pick the silence
duration threshold whose detected pause count matches the expected count."""
import json, re, subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(f'{ROOT}/src/cast_lines.json')); L = d['lines']

def internal_pauses(t):
    core = t.strip().lstrip('.').rstrip('.!?؟،»« ')
    return len(re.findall(r'(\.\.\.|[.!?؟،:])+\s*(?=\S)', core.strip('«» ')))

def silences(src, db=-40, dmin=0.05):
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    log = subprocess.run(['ffmpeg','-i',src,'-af',f'silencedetect=n={db}dB:d={dmin}','-f','null','-'],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    return dur, [(a, b) for a, b in zip(st, en) if a > 0.05 and b < dur - 0.05]

def align(src, idx):
    need = [internal_pauses(L[i]['txt']) for i in idx]
    total = sum(need) + len(idx) - 1
    dur, sil = silences(src)
    sil = sorted(sil, key=lambda s: s[1] - s[0], reverse=True)[:total]
    sil.sort()
    if len(sil) < total: return None, (len(sil), total)
    bounds = {}; k = 0; prev = 0.0
    for n, i in zip(need, idx):
        k += n
        if k < len(sil): end, nxt = sil[k][0], sil[k][1]
        else: end, nxt = dur, dur
        bounds[str(i)] = (prev, end); prev = nxt; k += 1
    return bounds, (len(sil), total)

if __name__ == '__main__':
    T = json.load(open(f'{ROOT}/src/vo_truth.json'))
    for c, m in T.items():
        idx = [int(i) for i in m]
        b, info = align(f'{ROOT}/assets/vo_raw/{c}.mp3', idx)
        err = [abs(b[i][0] - m[i][0]) for i in m]
        print(c, info, 'bad', sum(e > 0.25 for e in err), '/', len(err), 'max %.2f' % max(err))
