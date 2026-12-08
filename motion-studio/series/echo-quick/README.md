# سلسلة «درس إيكو سريع» 🫀 — لزملاء الزمالة

كل حلقة ملف واحد هو `lesson.json`: فيه النص والمشاهد. الحركة والكابشن يتزامنان مع صوتك تلقائياً.

## الحلقات الجاهزة

| # | الموضوع | المشاهد | المرجع |
|---|---|---|---|
| 1 | الكسر القذفي LVEF | مؤشر يتحرك: طبيعي رجال/نساء ← HFrEF ← HFmrEF ← HFpEF | ASE/EACVI 2015 · ESC HF 2021 |
| 2 | تضيّق الأبهري AS | دوبلر CW يُرسم ← Vmax ← برنولي ← جدول الدرجات | ASE/EACVI 2017 |
| 3 | الوظيفة الانبساطية | 4 معايير تُعلَّم واحداً واحداً ← قاعدة الأغلبية | ASE/EACVI 2016 |

## سجّل صوتك وابنِ الحلقة

1. اقرأ `script` من `lesson.json` بصوتك. لا بأس أن تغيّر الصياغة، لكن عدّل النص في الملف ليطابق كلامك.
2. ضع التسجيل في مجلد الحلقة باسم `voice.m4a` (أو wav أو mp3).
3. شغّل:

```bash
./build.sh lessons/02-aortic-stenosis
```

الناتج: `lessons/02-aortic-stenosis/video.mp4`. بدون تسجيل يُولَّد صوت تجريبي آلي.

## أنواع المشاهد

كل مشهد يبدأ عند الكلمة المكتوبة في `cue`، وكل خطوة داخله عند كلمتها. الكلمات تُبحث بترتيب نطقها.

| النوع | الاستخدام | الحقول |
|---|---|---|
| `title` | شاشة العنوان | `title`, `en`, `icon` |
| `gauge` | مؤشر نسبة (EF، GLS…) | `heading`, `method`, `unit`, `max`, `steps[{cue, value, color, bg, label, shake}]` |
| `doppler` | منحنى دوبلر طيفي يُرسم | `vmax`, `scale`, `latePeak`, `formula`, `steps[{cue, show: peak/formula}]` |
| `grade` | جدول درجات الشدة | `columns`, `rows[{name, values}]`, `steps[{cue, row}]` |
| `checklist` | معايير تُعلَّم + قواعد القرار | `items`, `rules[{if, then, color}]`, `steps[{cue, tick}/{cue, rule}]` |
| `takeaway` | الخلاصة | `big`, `text`, `follow` |

## حلقة جديدة

انسخ مجلد حلقة، وعدّل `lesson.json`، ثم:

```bash
./build.sh lessons/04-mitral-regurgitation       # الفيديو كاملاً
node preview.js lessons/04-mitral-regurgitation 5 12   # صور سريعة عند الثانية 5 و12 للمراجعة
```

إذا لم تُوجد كلمة الـ `cue` في الصوت يظهر تحذير `cue not found` في المخرجات.

> ⚠️ راجع كل الأرقام قبل النشر. القيم مأخوذة من الإرشادات المذكورة في كل حلقة.
