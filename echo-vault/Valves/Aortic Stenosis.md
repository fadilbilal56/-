---
title: Aortic Stenosis
tags: [echo, valve]
system: valves
status: ready
guideline: ASE/EACVI 2017; ACC/AHA 2020; ESC/EACTS 2021
---

# Aortic Stenosis

> [!abstract] Key message
> Grade AS by ==Vmax, mean gradient and AVA together==. When they disagree, check flow (SVi) before calling it "moderate".

## Views & measurements
- **Vmax / mean gradient:** CW Doppler from apical 5/3-chamber, ==right parasternal==, suprasternal — report the highest.
- **LVOT diameter:** PLAX, mid-systole, inner edge to inner edge, within ~0.5–1 cm of the annulus.
- **LVOT VTI:** PW, apical 5-chamber, sample just below the valve.
- **Continuity equation:**

$$
AVA = \frac{\pi (D_{LVOT}/2)^2 \times VTI_{LVOT}}{VTI_{AV}}
$$

- **DVI (dimensionless index)** = VTI_LVOT / VTI_AV — independent of LVOT diameter.

## Severity grading

| Parameter | Sclerosis | Mild | Moderate | Severe |
|---|---|---|---|---|
| Vmax (m/s) | ≤2.5 | 2.6–2.9 | 3.0–3.9 | ≥4.0 |
| Mean gradient (mmHg) | — | <20 | 20–39 | ≥40 |
| AVA (cm²) | — | >1.5 | 1.0–1.5 | <1.0 |
| AVAi (cm²/m²) | — | >0.85 | 0.60–0.85 | <0.6 |
| DVI | — | >0.50 | 0.25–0.50 | <0.25 |

Very severe: Vmax ≥5 m/s (or MG ≥60 mmHg).

## Discordant grading

```mermaid
graph TD
    A[AVA <1.0 cm², MG <40] --> B{Measurement error?<br/>LVOT, alignment, all windows}
    B -->|Corrected| Z[Regrade]
    B -->|No| C{SVi <35 mL/m²?}
    C -->|No| D[Normal-flow low-gradient<br/>usually moderate]
    C -->|Yes| E{LVEF <50%?}
    E -->|Yes| F[Classical LFLG<br/>→ Low-dose DSE]
    E -->|No| G[Paradoxical LFLG<br/>→ CT calcium score]
```

- **Low-dose DSE:** true severe if Vmax ≥4 m/s or MG ≥40 with AVA ≤1.0 at any stage. ==Flow (contractile) reserve== = SV rise ≥20%.
- **CT calcium score (Agatston AU)** — severe likely: women ≥1200, men ≥2000; highly likely: women ≥1600, men ≥3000.

## Pitfalls

> [!warning] Common errors
> - LVOT diameter is **squared** — a 1 mm error ≈ 10% AVA error.
> - Missing the right parasternal window underestimates Vmax.
> - MR jet mistaken for AS jet (MR is longer, starts at isovolumic contraction).
> - Pressure recovery in a small aorta (<3 cm) overestimates the gradient.
> - AF: average 3–5 beats (≥5 if irregular).

## Teaching pearls
- Hypertension raises afterload and can **mask** gradient — re-measure once BP is controlled.
- Ask fellows: "Which number would you trust if only one were right?" → DVI is the most reproducible.

## Related
- [[Diastolic Function]] — LV hypertrophy and raised filling pressure are common in severe AS.
- [[Fellows Quiz#Aortic stenosis]]
