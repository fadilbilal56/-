---
title: Diastolic Function
tags: [echo, lv]
system: lv
status: ready
guideline: ASE/EACVI 2016
---

# Diastolic Function & Filling Pressure

> [!abstract] Key message
> Two questions, two algorithms: (1) is there diastolic dysfunction? (normal EF) (2) is LA pressure raised? (reduced EF or myocardial disease).

> [!warning] Guideline version
> These criteria are from **ASE/EACVI 2016**. ASE published an updated diastolic guideline in 2025 (adds LA strain and other refinements) — check it before teaching.

## Four key variables
| Variable | Abnormal cut-off |
|---|---|
| e′ | septal <7 cm/s **or** lateral <10 cm/s |
| Average E/e′ | >14 |
| LA volume index | >34 mL/m² |
| Peak TR velocity | >2.8 m/s |

## Algorithm A — normal LVEF, no myocardial disease
- <50% abnormal → **normal** diastolic function
- 50% abnormal → **indeterminate**
- >50% abnormal → **diastolic dysfunction**

## Algorithm B — reduced LVEF or myocardial disease
```mermaid
graph TD
    A[Mitral inflow] --> B{E/A ≤0.8 and E ≤50 cm/s}
    A --> C{E/A ≥2}
    A --> D[Otherwise:<br/>E/A ≤0.8 with E >50, or E/A 0.8–2]
    B --> G1[Grade I — normal LAP]
    C --> G3[Grade III — raised LAP]
    D --> E{3 criteria:<br/>E/e′ >14, TR >2.8, LAVI >34}
    E -->|2–3 positive| G2[Grade II — raised LAP]
    E -->|0–1 positive| G1b[Grade I — normal LAP]
```

## Pitfalls

> [!warning] Common errors
> - Algorithm does not apply in: significant MR/MS, mitral annular calcification, prosthetic mitral valve, heart transplant, AF, LBBB/paced rhythm.
> - Lateral e′ is higher than septal — always say which one you used.
> - TR velocity reflects PASP, not LAP alone: exclude pulmonary disease.

## Teaching pearls
- Use an "athlete vs. elderly hypertensive" pair to show why e′ beats E/A alone.

## Related
- [[Aortic Stenosis]]
- [[Fellows Quiz#Diastolic function]]
