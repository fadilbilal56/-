const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/5665977d-9bee-4d18-b68a-f43a30f07d9d_af97efc4-9e7c-4bf2-8c89-7d1969241865/pptx/scripts/apply_theme.js");
const path = require("path");
const IMG = path.join(__dirname, "img");
const OUT = path.join(__dirname, "LV-Diastolic-Function-ASE2025.pptx");

const THEME = {
  name: "Echo Lab",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "111418", lt1: "FFFFFF", dk2: "0B0F14", lt2: "F2F4F7",
    accent1: "CF1D37", accent2: "1456D2", accent3: "C98500", accent4: "2BB673",
    accent5: "FFD23F", accent6: "5B6470", hlink: "1456D2", folHlink: "6B3FA0",
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "Cardiology & Echocardiography teaching";
pres.title = "LV Diastolic Function: the 2025 ASE approach";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const RED = C.accent1, BLUE = C.accent2, AMBER = C.accent3, YEL = C.accent5, GREY = C.accent6, INK = C.text1, DARK = C.text2, TINT = C.background2, WHITE = C.background1;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "Title dark",
  background: { color: DARK },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.45, w: 5.2, h: 1.5, fontSize: 44, bold: true, color: WHITE, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.15, w: 8.8, h: 1.0, fontSize: 18, color: YEL, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Section dark",
  background: { color: DARK },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.9, w: 8.8, h: 1.0, fontSize: 38, bold: true, color: WHITE, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.05, w: 8.8, h: 0.7, fontSize: 18, color: YEL, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.1, y: 5.2, w: 0.5, h: 0.25, fontSize: 10, color: GREY, align: "right" },
});
pres.defineSlideMaster({
  title: "Content",
  background: { color: WHITE },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.65, fontSize: 30, bold: true, color: INK, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "LV diastolic function · ASE 2025 update", options: { x: 0.5, y: 5.2, w: 6, h: 0.25, fontSize: 10, color: GREY, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.25, fontSize: 10, color: GREY, align: "right" },
});

// ---------- helpers ----------
let sec = "";
const slide = (master, title, sub) => {
  const s = pres.addSlide({ masterName: master, sectionTitle: sec });
  if (title) s.addText(title, { placeholder: "title" });
  if (sub) s.addText(sub, { placeholder: "body" });
  return s;
};
const section = (t) => { sec = t; pres.addSection({ title: t }); };
const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontSize: 14, color: INK, valign: "top", ...o });
const box = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: o.fill || TINT, transparency: o.tr || 0 }, line: o.line ? { color: o.line, width: o.lw || 1.25 } : { type: "none" }, objectName: o.name });
const tbox = (s, x, y, w, h, text, o = {}) => s.addText(text, { isTextBox: true, shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, x, y, w, h, fill: { color: o.fill || TINT, transparency: o.tr || 0 }, line: o.line ? { color: o.line, width: o.lw || 1.25 } : { type: "none" }, margin: o.margin ?? 6, fontSize: o.fs || 12, color: o.color || INK, bold: !!o.bold, align: o.align || "center", valign: "middle", objectName: o.name });
const arrow = (s, x, y, w, h) => s.addShape(pres.shapes.LINE, { x, y, w, h, line: { color: GREY, width: 1.25, endArrowType: "triangle" } });
const num = (s, x, y, n, col) => s.addText(String(n), { isTextBox: true, shape: pres.shapes.OVAL, x, y, w: 0.5, h: 0.5, fill: { color: DARK }, color: col || YEL, fontSize: 18, bold: true, align: "center", valign: "middle", margin: 0 });
const tile = (s, x, y, w, h, val, lab, bad) => {
  box(s, x, y, w, h, { fill: bad ? RED : TINT, tr: bad ? 88 : 0 });
  T(s, val, { x: x + 0.12, y: y + 0.08, w: w - 0.24, h: h * 0.55, fontSize: 20, bold: true, color: bad ? RED : INK, fontFace: THEME.headFontFace, valign: "middle" });
  T(s, lab, { x: x + 0.12, y: y + h * 0.58, w: w - 0.24, h: h * 0.36, fontSize: 11, color: GREY });
};
const IMGR = 622 / 374;

// ---------- 1 title ----------
section("Opening");
let s = slide("Title dark", "LV diastolic function", "Reading it the 2025 ASE way · teaching session for cardiology fellows");
s.addImage({ path: path.join(IMG, "g2.png"), x: 6.2, y: 1.0, w: 3.3, h: 3.3 / IMGR, transparency: 10, altText: "Schematic Doppler screen of a grade 2 filling pattern" });
s.addNotes("Welcome. Today: how to grade diastolic function with the 2025 ASE update, why each step exists, where the algorithm fails, and then we grade five cases together. The interactive workbench version of this lecture is available to practise afterwards.");

// ---------- 2 what changed ----------
s = slide("Content", "What changed in 2025");
[
  ["Two questions, two figures", "Figure 2 asks whether diastolic dysfunction is present. Figure 3 asks whether mean LAP is raised, and only then assigns a grade."],
  ["Three primary variables", "e′, E/e′ and TR velocity (or PASP) are read together. E/A moves to the grading step and to special populations."],
  ["LA reservoir strain joins", "LARS ≤ 18% supports elevated LAP. It sits in Figure 2, in the supplementary step of Figure 3, and in the AF and PH pathways."],
].forEach(([h, b], i) => {
  const x = 0.5 + i * 3.07;
  box(s, x, 1.2, 2.86, 3.6);
  num(s, x + 0.25, 1.45, i + 1);
  T(s, h, { x: x + 0.25, y: 2.15, w: 2.4, h: 0.7, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
  T(s, b, { x: x + 0.25, y: 2.9, w: 2.4, h: 1.8, fontSize: 14, color: INK });
});
s.addNotes("The 2016 guideline had two algorithms, one for normal and one for reduced EF. The 2025 update uses one LAP algorithm irrespective of LVEF, separates diagnosis from LAP estimation, drops E/A from the first step, and promotes LA reservoir strain.");

// ---------- 3 physiology ----------
s = slide("Content", "What echo is actually estimating");
[
  ["Relaxation", "Impaired when the time constant tau is > 48 ms. Captured best by e′."],
  ["Chamber stiffness", "Increased when the stiffness constant is > 0.015. Shows up as a steep pressure rise for a small volume."],
  ["Filling pressure", "Invasive HFpEF criteria: mean PCWP > 15 mmHg or LVEDP > 16 mmHg at rest, or PCWP ≥ 25 mmHg with exercise."],
].forEach(([h, b], i) => {
  const y = 1.15 + i * 1.25;
  num(s, 0.5, y + 0.05, i + 1, i === 2 ? YEL : WHITE);
  T(s, h, { x: 1.2, y, w: 4.0, h: 0.4, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
  T(s, b, { x: 1.2, y: y + 0.42, w: 4.0, h: 0.75, fontSize: 14 });
});
box(s, 5.6, 1.15, 3.9, 3.7, { fill: DARK });
T(s, "LAP ≠ LVEDP", { x: 5.9, y: 1.4, w: 3.3, h: 0.6, fontSize: 28, bold: true, color: YEL, fontFace: THEME.headFontFace });
T(s, [
  { text: "Echo grading estimates mean LAP.", options: { bold: true, breakLine: true } },
  { text: "E, E/A and E/e′ track mean LAP or PCWP.", options: { bullet: true, breakLine: true } },
  { text: "A velocity, Ar–A duration and LA pump strain track LVEDP.", options: { bullet: true, breakLine: true } },
  { text: "Grade 1 can hide a raised LVEDP with a normal mean LAP.", options: { bullet: true } },
], { x: 5.9, y: 2.15, w: 3.35, h: 2.5, fontSize: 14, color: WHITE, paraSpaceAfter: 6 });
s.addNotes("Make the fellows say this out loud: the algorithm estimates mean LAP. Raised LAP always implies raised LVEDP in diastolic dysfunction, but LVEDP can be raised while mean LAP is normal, typically grade 1. Ar–A over 30 ms is the clue.");

// ---------- 4 cut-offs ----------
s = slide("Content", "The numbers to know");
const H = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: DARK } } });
const rows = [
  [H("Variable"), H("Abnormal"), H("Meaning")],
  ["e′ velocity", "Septal ≤ 6, lateral ≤ 7 or average ≤ 6.5 cm/s", "Impaired relaxation (age-adjusted values optional)"],
  ["E/e′", "Septal ≥ 15, lateral ≥ 13 or average ≥ 14", "Raised LAP; 8–14 is a grey zone"],
  ["TR velocity / PASP", "≥ 2.8 m/s, or PASP ≥ 35 mmHg if RAP known", "Raised LAP, if no lung or pulmonary vascular disease"],
  ["LA reservoir strain", "≤ 18%", "Raised LAP: specific, not sensitive"],
  ["LAVi", "> 34 mL/m²", "Long-term exposure to raised pressure"],
  ["Pulmonary vein S/D", "≤ 0.67", "Raised LAP; most reliable when LVEF is low"],
  ["IVRT", "≤ 70 ms", "Raised LAP (alternative supplementary)"],
  ["E/A", "≤ 0.8 or ≥ 2", "≤ 0.8 impaired relaxation; ≥ 2 grade 3 once LAP is raised"],
];
s.addTable(rows, { x: 0.5, y: 1.1, w: 9.0, colW: [2.0, 3.4, 3.6], fontSize: 12, color: INK, border: { type: "solid", pt: 0.5, color: "D9DDE2" }, rowH: 0.4, valign: "middle", margin: 0.06 });
s.addNotes("Fixed e′ cut-offs anchor both figures. In younger patients consider age: at 20–39 years septal e′ under 7, lateral under 10 or average under 9 is abnormal. Use PASP when RA pressure can be estimated; otherwise TR velocity.");

// ---------- 5 figure 2 ----------
s = slide("Content", "Step 1: is diastolic dysfunction present?");
tbox(s, 0.5, 1.25, 3.0, 0.8, "Is e′ reduced?", { fill: DARK, color: WHITE, fs: 18, bold: true });
arrow(s, 2.0, 2.05, 0, 0.45);
tbox(s, 0.5, 2.55, 1.4, 1.0, "Yes: need 1 marker", { fill: RED, tr: 85, color: RED, fs: 14, bold: true });
tbox(s, 2.1, 2.55, 1.4, 1.0, "No: need 2 markers", { fill: BLUE, tr: 85, color: BLUE, fs: 14, bold: true });
T(s, "e′ is first because it depends directly on LV relaxation.", { x: 0.5, y: 3.8, w: 3.0, h: 0.9, fontSize: 14, color: GREY, italic: true });
box(s, 4.0, 1.25, 5.5, 3.5);
T(s, "Step 2 markers", { x: 4.3, y: 1.45, w: 5, h: 0.4, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
T(s, [
  { text: "Functional (raised LAP): ", options: { bold: true } }, { text: "E/A ≥ 2, average E/e′ > 14, LARS < 18%", options: { breakLine: true } },
  { text: "Relaxation: ", options: { bold: true } }, { text: "E/A reduced for age", options: { breakLine: true } },
  { text: "Structural: ", options: { bold: true } }, { text: "LAVi > 34 mL/m², LV mass index > 115 g/m² (men) or > 95 g/m² (women)", options: { breakLine: true } },
  { text: "TR and PASP belong to the LAP algorithm, not to this step.", options: { italic: true, color: GREY } },
], { x: 4.3, y: 1.95, w: 4.9, h: 2.7, fontSize: 14, paraSpaceAfter: 10 });
s.addNotes("Figure 2 answers yes or no. Reduced e′ plus any one marker means dysfunction. Preserved e′ needs two markers. Then go to Figure 3 for pressure and grade.");

// ---------- 6 section ----------
section("Figure 3: estimating LAP");
s = slide("Section dark", "Figure 3: estimating LAP", "Sinus rhythm, no significant mitral disease");
s.addNotes("Now the main algorithm.");

// ---------- 7 figure 3 flowchart ----------
s = slide("Content", "Figure 3 at a glance");
tbox(s, 0.5, 1.05, 9.0, 0.5, "Reduced e′   ·   Raised E/e′   ·   TR ≥ 2.8 m/s or PASP ≥ 35 mmHg", { fill: DARK, color: WHITE, fs: 14, bold: true });
const cx = [0.5, 2.8, 5.1, 7.4], cw = 2.1;
["All normal", "Reduced e′ only", "E/e′ only, TR only or any 2", "All 3 abnormal"].forEach((t, i) => { arrow(s, cx[i] + cw / 2, 1.55, 0, 0.2); tbox(s, cx[i], 1.75, cw, 0.55, t, { fs: 13, bold: true, line: GREY, lw: 0.75, fill: WHITE }); arrow(s, cx[i] + cw / 2, 2.3, 0, 0.2); });
tbox(s, cx[0], 2.5, cw, 0.9, "Normal diastolic function", { fill: BLUE, tr: 85, color: BLUE, fs: 13, bold: true });
tbox(s, cx[1], 2.5, cw, 0.4, "E/A ≤ 0.8 → Grade 1", { fill: BLUE, tr: 85, color: BLUE, fs: 12, bold: true });
tbox(s, cx[1], 3.0, cw, 0.4, "E/A > 0.8", { fill: AMBER, tr: 85, color: INK, fs: 12, bold: true });
arrow(s, cx[1] + cw, 3.2, 0.2, 0);
tbox(s, cx[2], 2.5, cw, 0.9, "Supplementary: PV S/D ≤ 0.67 · LARS ≤ 18% · LAVi > 34 · or IVRT ≤ 70 ms", { fill: AMBER, tr: 85, fs: 11 });
tbox(s, cx[3], 2.5, cw, 0.9, "Elevated LAP", { fill: RED, tr: 85, color: RED, fs: 14, bold: true });
arrow(s, cx[2] + cw / 2, 3.4, 0, 0.25);
arrow(s, cx[3] + cw / 2, 3.4, 0, 0.25);
tbox(s, cx[2], 3.65, cw, 0.5, "None → normal LAP (normal DF, or grade 1 if e′ low)", { fill: BLUE, tr: 85, color: BLUE, fs: 10.5, bold: true });
tbox(s, cx[2], 4.2, cw, 0.5, "≥ 1 → elevated LAP", { fill: RED, tr: 85, color: RED, fs: 12, bold: true });
arrow(s, cx[2] + cw, 4.45, 0.2, 0);
tbox(s, cx[3], 3.65, cw, 0.5, "E/A < 2 → Grade 2", { fill: RED, tr: 85, color: RED, fs: 12, bold: true });
tbox(s, cx[3], 4.2, cw, 0.5, "E/A ≥ 2 → Grade 3", { fill: RED, color: WHITE, fs: 12, bold: true });
T(s, "Not for AF, moderate–severe MAC, MS, significant MR, mitral repair/replacement/TEER, transplant, non-cardiac PH, constriction or LVAD.", { x: 0.5, y: 4.8, w: 9, h: 0.3, fontSize: 10, color: GREY, italic: true });
s.addNotes("Walk the four branches. All normal: stop. Reduced e′ only with E/A ≤ 0.8: grade 1. Reduced e′ with E/A above 0.8, or any discordant pair: supplementary variables. Any one positive means elevated LAP. All three abnormal: elevated LAP straight away. Once LAP is elevated, E/A under 2 is grade 2 and 2 or more is grade 3. If no supplementary variable is available, LAP is indeterminate.");

// ---------- 8 supplementary ----------
s = slide("Content", "When the primary variables disagree");
const col = (x, head, items, fill) => {
  box(s, x, 1.15, 4.35, 3.7, { fill, tr: fill === TINT ? 0 : 88 });
  T(s, head, { x: x + 0.3, y: 1.35, w: 3.8, h: 0.45, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
  T(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })), { x: x + 0.3, y: 1.9, w: 3.8, h: 2.8, fontSize: 14, paraSpaceAfter: 8 });
};
col(0.5, "Supplementary (Figure 3)", ["LA reservoir strain ≤ 18%", "Pulmonary vein S/D ≤ 0.67 (best when LVEF is low; can be ≤ 0.67 in healthy young people)", "LAVi > 34 mL/m²", "Alternatively IVRT ≤ 70 ms", "Any one positive: elevated LAP"], AMBER);
col(5.15, "If none is available", ["PR end-diastolic velocity ≥ 2 m/s or PA diastolic pressure ≥ 16 mmHg", "Mitral L wave ≥ 50 cm/s", "Ar–A duration > 30 ms", "E/A falls ≥ 50% with Valsalva", "Still nothing: report LAP as indeterminate"], TINT);
s.addNotes("Supplementary first, supplemental methods only if the supplementary measures are missing. Indeterminate is a legitimate report.");

// ---------- 9 four patterns ----------
s = slide("Content", "Four filling patterns");
const pats = [
  ["normal", "Normal", ["E/A > 1 (≈ 1 with age)", "e′ brisk", "E/e′ low", "LAP normal"], BLUE],
  ["g1", "Grade 1", ["E/A ≤ 0.8, long DT", "e′ reduced", "E/e′ normal", "LAP normal at rest"], BLUE],
  ["g2", "Grade 2", ["E/A 0.8–2 (pseudonormal)", "e′ reduced", "E/e′ or LARS abnormal", "LAP mildly–moderately raised"], RED],
  ["g3", "Grade 3", ["E/A ≥ 2, short DT", "e′ reduced", "E/e′ high", "LAP markedly raised"], RED],
];
pats.forEach(([k, h, lines, c], i) => {
  const x = 0.5 + i * 2.28, w = 2.15;
  s.addImage({ path: path.join(IMG, k + ".png"), x, y: 1.1, w, h: w / IMGR, altText: h + " schematic Doppler pattern" });
  T(s, h, { x, y: 2.5, w, h: 0.4, fontSize: 18, bold: true, color: c, fontFace: THEME.headFontFace });
  T(s, lines.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < 3 } })), { x, y: 2.95, w, h: 1.9, fontSize: 13, paraSpaceAfter: 4 });
});
s.addNotes("Point at the TDI row on each screen. Normal and grade 2 inflow can look identical; e′ separates them. Grade 3 with Valsalva: if E/A falls by 50% or more it is reversible (3a); fixed restrictive filling (3b) carries the worst prognosis.");

// ---------- 10 LARS ----------
s = slide("Content", "LA reservoir strain: two numbers");
[["≥ 23%", "lower limit of normal", BLUE], ["19–22%", "abnormal mechanics, not specific for raised LAP", AMBER], ["≤ 18%", "supports elevated LAP in the algorithm", RED]].forEach(([v, l, c], i) => {
  const y = 1.15 + i * 1.25;
  T(s, v, { x: 0.5, y, w: 2.6, h: 0.8, fontSize: 44, bold: true, color: c, fontFace: THEME.headFontFace, valign: "middle" });
  T(s, l, { x: 3.1, y: y + 0.1, w: 2.4, h: 0.7, fontSize: 14, valign: "middle" });
});
box(s, 5.8, 1.15, 3.7, 3.7);
T(s, "Measure it right", { x: 6.05, y: 1.35, w: 3.2, h: 0.4, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
T(s, ["LA-focused, non-foreshortened A4C and A2C", "R-wave (QRS) gating", "50–70 frames/s", "Global strain only, not segmental", "Not with significant MR or after ablation"].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })), { x: 6.05, y: 1.85, w: 3.25, h: 2.9, fontSize: 14, paraSpaceAfter: 6 });
s.addNotes("Pooled normal LARS is about 39%. 23% is the lower limit of normal; 18% is a decision threshold validated against invasive pressures. A LARS of 21% is abnormal, but it does not meet the algorithm's criterion for elevated LAP: report the number, not just yes or no.");

// ---------- 11 section ----------
section("Special populations");
s = slide("Section dark", "Special populations", "Find what breaks the physiology, then use what still works");
s.addNotes("The standard variables fail when atrial contraction is absent, the annulus is rigid, the chambers are surgically altered or the RV is pressure loaded.");

// ---------- 12 AF ----------
s = slide("Content", "Atrial fibrillation: estimate LAP, do not grade");
[["E ≥ 100", "cm/s"], ["E/e′ > 11", "septal"], ["TR > 2.8", "m/s, or PASP > 35"], ["DT ≤ 160", "ms"]].forEach(([v, l], i) => tile(s, 0.5 + (i % 2) * 2.2, 1.15 + Math.floor(i / 2) * 1.35, 2.05, 1.2, v, l, true));
box(s, 5.1, 1.15, 4.4, 2.55, { fill: DARK });
T(s, [
  { text: "≥ 3 abnormal: elevated LAP", options: { bold: true, color: YEL, breakLine: true } },
  { text: "≤ 1 abnormal: normal LAP", options: { bold: true, color: WHITE, breakLine: true } },
  { text: "Exactly 2: secondary criteria", options: { bold: true, color: WHITE, breakLine: true } },
  { text: "LARS < 18%, PV S/D < 1, BMI > 30. Two or more: elevated; none: normal; one: indeterminate.", options: { color: WHITE } },
], { x: 5.4, y: 1.35, w: 3.9, h: 2.2, fontSize: 15, paraSpaceAfter: 8 });
T(s, "Average at least five beats near the mean heart rate. E/A, PV Ar and LARS alone are not usable.", { x: 5.1, y: 3.9, w: 4.4, h: 0.8, fontSize: 14, color: GREY, italic: true });
s.addNotes("No single beat and no single variable. In AF we estimate LAP but do not assign a grade.");

// ---------- 13 other phenotypes ----------
s = slide("Content", "Other phenotypes: MAC, PH, transplant, LBBB");
[
  ["Moderate–severe MAC", "e′ and E/e′ are falsely abnormal.", "E/A < 0.8 normal · > 1.8 elevated · 0.8–1.8: IVRT < 80 ms elevated, ≥ 80 ms normal"],
  ["Pulmonary hypertension", "Septal e′ and TR are unreliable.", "E/A ≤ 0.8 with E ≤ 50: pre-capillary · E/A ≥ 2 with low e′: post-capillary · in between: LARS ≤ 18% elevated, or lateral E/e′ > 13"],
  ["Heart transplant", "E/A and PV S/D are unreliable.", "Average E/e′ < 7 normal · > 14 elevated · 7–14: E/SRIVR > 200 cm elevated, else TR > 2.8"],
  ["LBBB or RV pacing", "Septal e′ is low from dyssynchrony.", "Use lateral e′ and lateral E/e′, TR, LA volume and strain"],
].forEach(([h, why, rule], i) => {
  const x = 0.5 + (i % 2) * 4.6, y = 1.1 + Math.floor(i / 2) * 1.95;
  box(s, x, y, 4.4, 1.8);
  T(s, h, { x: x + 0.25, y: y + 0.15, w: 3.9, h: 0.4, fontSize: 17, bold: true, fontFace: THEME.headFontFace });
  T(s, why, { x: x + 0.25, y: y + 0.55, w: 3.9, h: 0.3, fontSize: 13, color: RED, bold: true });
  T(s, rule, { x: x + 0.25, y: y + 0.88, w: 3.9, h: 0.85, fontSize: 13 });
});
s.addNotes("Mitral stenosis and MR have their own indicators: in MS, IVRT under 60 ms, A over 1.5 m/s or IVRT/TE–e′ under 4.2; in MR, IVRT under 60 ms, Ar–A 30 ms or more, or IVRT/TE–e′ under 5.6. In constriction, look for annulus reversus and annulus paradoxus.");

// ---------- 14 stress ----------
s = slide("Content", "Grade 1 and breathless? Stress it");
T(s, "≥ 14", { x: 0.5, y: 1.2, w: 2.4, h: 1.0, fontSize: 54, bold: true, color: RED, fontFace: THEME.headFontFace });
T(s, "average E/e′ (or septal ≥ 15) at peak exercise", { x: 0.5, y: 2.25, w: 2.4, h: 0.7, fontSize: 14 });
T(s, "+", { x: 2.9, y: 1.2, w: 0.6, h: 1.0, fontSize: 54, bold: true, color: GREY, align: "center" });
T(s, "≥ 3.2", { x: 3.6, y: 1.2, w: 2.4, h: 1.0, fontSize: 54, bold: true, color: RED, fontFace: THEME.headFontFace });
T(s, "m/s peak TR velocity", { x: 3.5, y: 2.25, w: 2.4, h: 0.7, fontSize: 14 });
T(s, "Both are needed: E/e′ alone rises with exercise in healthy people.", { x: 0.5, y: 3.3, w: 5.4, h: 0.6, fontSize: 14, italic: true, color: GREY });
box(s, 6.3, 1.15, 3.2, 3.7);
T(s, "Ask for it when", { x: 6.55, y: 1.35, w: 2.8, h: 0.4, fontSize: 18, bold: true, fontFace: THEME.headFontFace });
T(s, ["Exertional dyspnoea with grade 1", "Resting LAP indeterminate", "HFpEF suspected despite a normal rest study", "Isolated raised LVEDP"].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })), { x: 6.55, y: 1.85, w: 2.8, h: 2.9, fontSize: 14, paraSpaceAfter: 8 });
s.addNotes("Grade 1 means normal resting LAP by definition, so the resting study cannot explain an exertional symptom. If non-invasive testing stays inconclusive, invasive exercise haemodynamics is the reference.");

// ---------- 15 pitfalls ----------
s = slide("Content", "Six pitfalls that change the grade");
[
  ["Wrong annulus", "A wall-motion defect at the sample site lowers e′. Sample both sides."],
  ["Constriction", "Annulus reversus and paradoxus: low E/e′ despite high LAP."],
  ["Incomplete TR jet", "Use several windows and agitated saline; ignore blooming."],
  ["Big LA, normal LAP", "Athletes, anaemia, high output, AF and mitral disease."],
  ["E/A fusion", "If E at the start of A is > 20 cm/s, E/A is unreliable."],
  ["Forcing a grade", "Indeterminate is a valid answer. Report LAP separately."],
].forEach(([h, b], i) => {
  const x = 0.5 + (i % 3) * 3.07, y = 1.1 + Math.floor(i / 3) * 1.95;
  box(s, x, y, 2.86, 1.8);
  num(s, x + 0.2, y + 0.2, i + 1);
  T(s, h, { x: x + 0.85, y: y + 0.22, w: 1.85, h: 0.5, fontSize: 16, bold: true, fontFace: THEME.headFontFace, valign: "middle" });
  T(s, b, { x: x + 0.2, y: y + 0.85, w: 2.5, h: 0.85, fontSize: 13 });
});
s.addNotes("Ask the fellows for an example of each from their own lists.");

// ---------- cases ----------
section("Cases");
s = slide("Section dark", "Five cases", "Grade each one before the answer slide");
s.addNotes("Give them 60 seconds per case. Ask for a show of hands for each option before revealing.");
const OPTS = ["Normal DF", "Grade 1", "Grade 2", "Grade 3", "Elevated LAP, no grade"];
const CASES = [
  { t: "68-year-old woman, hypertension, breathless climbing stairs. LVEF 62%.", m: [["60", "E, cm/s"], ["90", "A, cm/s"], ["5", "septal e′, cm/s"], ["7", "lateral e′, cm/s"], ["2.4", "TR, m/s"], ["27%", "LARS"]], a: 1, img: "case0", c: BLUE,
    steps: ["Average e′ 6: reduced. E/e′ 10 (septal 12, lateral 8.6) and TR 2.4: normal.", "Reduced e′ only, and E/A 0.67 ≤ 0.8.", "Grade 1, normal resting LAP. She is symptomatic: diastolic exercise echo."] },
  { t: "61-year-old woman with diabetes, LVEF 58%. The inflow \"looks normal\".", m: [["88", "E, cm/s"], ["78", "A, cm/s"], ["5.5", "septal e′, cm/s"], ["8.5", "lateral e′, cm/s"], ["2.6", "TR, m/s"], ["16%", "LARS"], ["38", "LAVi, mL/m²"]], a: 2, img: "case2", c: RED,
    steps: ["Septal e′ 5.5: reduced. Septal E/e′ 16: raised. TR normal. Two abnormal.", "Supplementary: LARS 16% and LAVi 38 are positive, so LAP is elevated.", "E/A 1.13 < 2: grade 2. The pseudonormal inflow is the trap."] },
  { t: "34-year-old competitive rower, screening echo.", m: [["92", "E, cm/s"], ["44", "A, cm/s"], ["12", "septal e′, cm/s"], ["16", "lateral e′, cm/s"], ["2.4", "TR, m/s"], ["37", "LAVi, mL/m²"]], a: 0, img: "case3", c: BLUE,
    steps: ["e′, E/e′ (6.6) and TR are all normal: the algorithm stops.", "E/A 2.1 grades only once LAP is shown to be raised.", "Normal diastolic function. The large LA is athletic remodelling."] },
  { t: "70-year-old woman in atrial fibrillation, rate 82, breathless. Five-beat averages.", m: [["112", "E, cm/s"], ["7", "septal e′, cm/s"], ["16", "septal E/e′"], ["3.0", "TR, m/s"], ["150", "DT, ms"]], a: 4, img: null, c: RED,
    steps: ["Use the AF pathway, not Figure 3.", "E ≥ 100, septal E/e′ > 11, TR > 2.8 and DT ≤ 160: four of four abnormal.", "Elevated LAP. Diastolic function is not graded in AF."] },
  { t: "58-year-old man with COPD, LVEF 60%.", m: [["70", "E, cm/s"], ["60", "A, cm/s"], ["7", "septal e′, cm/s"], ["9", "lateral e′, cm/s"], ["3.0", "TR, m/s"], ["31%", "LARS"], ["1.4", "PV S/D"], ["27", "LAVi, mL/m²"]], a: 0, img: "case5", c: BLUE,
    steps: ["Only TR is raised; e′ and E/e′ are normal.", "Supplementary: none positive, so LAP is normal.", "Normal diastolic function. Isolated high TR suggests pre-capillary PH from lung disease: use the PH pathway."] },
];
CASES.forEach((k, i) => {
  // question
  s = slide("Content", `Case ${i + 1}`);
  T(s, k.t, { x: 0.5, y: 1.1, w: 5.6, h: 0.75, fontSize: 18 });
  k.m.forEach(([v, l], j) => tile(s, 0.5 + (j % 4) * 1.42, 2.05 + Math.floor(j / 4) * 1.3, 1.3, 1.15, v, l, false));
  box(s, 6.5, 1.1, 3.0, 3.75, { fill: DARK });
  T(s, "Your call?", { x: 6.75, y: 1.3, w: 2.5, h: 0.45, fontSize: 18, bold: true, color: YEL, fontFace: THEME.headFontFace });
  OPTS.forEach((o, j) => tbox(s, 6.75, 1.9 + j * 0.56, 2.5, 0.45, o, { fill: WHITE, tr: 88, color: WHITE, fs: 13, align: "left", margin: 8 }));
  s.addNotes("Poll the room before moving on. Ask: which branch of Figure 3 are we in?");
  // answer
  s = slide("Content", `Case ${i + 1}: ${OPTS[k.a]}`);
  if (k.img) {
    s.addImage({ path: path.join(IMG, k.img + ".png"), x: 0.5, y: 1.15, w: 4.5, h: 4.5 / IMGR, altText: `Schematic Doppler screen for case ${i + 1}` });
  } else {
    [["E ≥ 100", "112 cm/s"], ["E/e′ > 11", "16"], ["TR > 2.8", "3.0 m/s"], ["DT ≤ 160", "150 ms"]].forEach(([v, l], j) => tile(s, 0.5 + (j % 2) * 2.3, 1.15 + Math.floor(j / 2) * 1.4, 2.15, 1.25, v, l, true));
  }
  T(s, OPTS[k.a], { x: 5.4, y: 1.1, w: 4.1, h: 0.7, fontSize: OPTS[k.a].length > 14 ? 22 : 30, bold: true, color: k.c, fontFace: THEME.headFontFace, valign: "middle" });
  k.steps.forEach((t, j) => { num(s, 5.4, 2.0 + j * 1.0, j + 1); T(s, t, { x: 6.05, y: 1.95 + j * 1.0, w: 3.45, h: 0.9, fontSize: 14, valign: "middle" }); });
  s.addNotes("Load this case into the interactive workbench to show the lit path through Figure 3. " + k.steps.join(" "));
});

// ---------- close ----------
section("Close");
s = slide("Title dark", "Take home", "");
T(s, ["Start with e′, E/e′ and TR together, not with E/A", "E/A grades only after LAP is shown to be raised", "Discordant? Use LARS, PV S/D, LAVi or IVRT before guessing", "Pick the right pathway: AF, MAC, PH, transplant, mitral disease", "Grade 1 with symptoms deserves a diastolic stress echo"].map((t, i, a) => ({ text: t, options: { bullet: true, breakLine: i < a.length - 1 } })), { x: 0.6, y: 3.1, w: 8.8, h: 1.7, fontSize: 16, color: WHITE, paraSpaceAfter: 6 });
T(s, "Nagueh SF, et al. Recommendations for the Evaluation of LV Diastolic Function by Echocardiography and for HFpEF Diagnosis: An Update From the ASE. J Am Soc Echocardiogr. July 2025. Doppler images are schematic.", { x: 0.6, y: 4.95, w: 8.8, h: 0.4, fontSize: 10, color: "9AA4B1" });
s.addNotes("Five messages. Then hand out the workbench link for practice.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
