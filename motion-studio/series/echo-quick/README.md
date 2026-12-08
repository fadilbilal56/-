# Quick Echo Lesson 🫀 — for cardiology fellows

Each episode is a single `lesson.json` file containing the script and the scenes. Animations and captions sync to your voice automatically.

## Ready episodes

| # | Topic | Scenes | Reference |
|---|---|---|---|
| 1 | Ejection fraction (LVEF) | Gauge: normal men/women → HFrEF → HFmrEF → HFpEF | ASE/EACVI 2015 · ESC HF 2021 |
| 2 | Aortic stenosis | CW Doppler trace → Vmax → Bernoulli → severity table → low-flow low-gradient pearl | ASE/EACVI 2017 |
| 3 | Diastolic function (normal LVEF) | 4 criteria ticked one by one → majority rule | ASE/EACVI 2016 |

## Record your voice and build

1. Read the `script` from `lesson.json` aloud. You can change the wording, but then update the script in the file to match what you said.
2. Save the recording in the episode folder as `voice.m4a` (or `.wav` / `.mp3`). A phone recording is fine.
3. Run:

```bash
./build.sh lessons/02-aortic-stenosis
```

Output: `lessons/02-aortic-stenosis/video.mp4` (vertical 1080×1920). Without a recording, a synthetic test voice is generated.

## Scene types

Each scene starts on the word in its `cue`, and each step inside it starts on its own cue word. Cue words are searched in spoken order.

| Type | Use | Fields |
|---|---|---|
| `title` | Title screen | `title`, `en` (subtitle), `icon` |
| `gauge` | Percentage gauge (EF, GLS…) | `heading`, `method`, `unit`, `max`, `steps[{cue, value, color, bg, label, shake}]` |
| `doppler` | Spectral Doppler trace drawn live | `vmax`, `scale`, `latePeak`, `formula`, `steps[{cue, show: peak/formula}]` |
| `grade` | Severity grading table | `columns`, `rows[{name, values}]`, `steps[{cue, row}]` |
| `checklist` | Criteria ticked + decision rules | `items`, `rules[{if, then, color}]`, `steps[{cue, tick}/{cue, rule}]` |
| `takeaway` | Key takeaway | `big`, `text`, `follow` |

## New episode

Copy an episode folder, edit `lesson.json`, then:

```bash
./build.sh lessons/04-mitral-regurgitation              # full video
node preview.js lessons/04-mitral-regurgitation 5 12    # quick PNG frames at 5 s and 12 s
```

If a `cue` word is not found in the audio, the build prints `cue not found`.

> ⚠️ Review every number before publishing. Values follow the guidelines cited in each episode.
