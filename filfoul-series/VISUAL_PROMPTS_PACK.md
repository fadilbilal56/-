<div dir="rtl">

# 🎨 حزمة أوصاف التوليد البصري — Visual Prompts Pack
# «فلفول والعالم العجيب»

> **المرحلة 2 و3 من خطة الإنتاج:** رسومات المفهوم (Concept Art)، وأوراق النموذج (Model Sheets).
> هذه الحزمة **مكمّلة** لوثيقة الإنتاج [`PRODUCTION_BIBLE.md`](PRODUCTION_BIBLE.md)، ولا تحلّ محلها. عند أي تعارض، **الوثيقة الرئيسية هي المرجع**.

| البند | التفاصيل |
|---|---|
| المستخدمون | مصمم الشخصيات، فنان البيئات، مشغّل أدوات التوليد، مشرف الاستمرارية |
| لغة الأوصاف | الإنجليزية (أدق مع أدوات التوليد)، والشرح والتعليمات بالعربية |
| الأدوات | أي أداة توليد صور تدعم **الصورة المرجعية** (Character / Image Reference) و**تثبيت الـ Seed** |
| رقم النسخة | v1.0 |

---

## 📑 الفهرس
0. [كيف تعمل الحزمة: نظام الكتل الأربع](#0)
1. [الكتل الثابتة: الأسلوب والممنوعات](#1)
2. [سير العمل: من أول صورة إلى المرجع المعتمد](#2)
3. [ورقة الدوران (Turnaround) لكل شخصية](#3)
4. [ورقة التعبيرات (16 تعبيراً)](#4)
5. [ورقة الوضعيات وورقة الأيدي](#5)
6. [صورة المقاسات الجماعية (Lineup)](#6)
7. [رسومات المفهوم للبيئات](#7)
8. [ورقة الأدوات الثابتة (Props)](#8)
9. [الصورة الرئيسية للمسلسل (Key Art)](#9)
10. [فحص الانحراف وإصلاح الأخطاء الشائعة](#10)
11. [سجل التوليد](#11)

---

<a id="0"></a>
# 0️⃣ كيف تعمل الحزمة: نظام الكتل الأربع

كل وصف (Prompt) في هذه الحزمة يُبنى من **أربع كتل** بهذا الترتيب بالضبط:

```
[ SHEET ]  +  [ CHARACTER MASTER ]  +  [ STYLE ]  +  [ SCENE ]
 نوع الورقة      وصف الشخصية الثابت      الأسلوب الثابت    الزاوية/الوضعية/المكان
```

| الكتلة | من أين | هل تتغير؟ |
|---|---|---|
| **SHEET** | من هذه الحزمة (القسم 3 إلى 9) | تتغير حسب نوع الورقة |
| **CHARACTER MASTER** | **منسوخ حرفياً** من الوثيقة الرئيسية، القسم 4.5 | ❌ **لا تتغير أبداً، ولا يُعاد صياغتها** |
| **STYLE** | القسم 1 أدناه | ❌ ثابتة طوال الموسم |
| **SCENE** | تكتبها أنت لكل صورة | ✅ هي الجزء الوحيد الحر |

> **لماذا هذا النظام؟** لأن أكثر سبب لتغيّر شكل الشخصية بين اللقطات هو إعادة كتابة وصفها بكلمات مختلفة. هنا وصف الشخصية **نصّ مقفل** يُلصق كما هو، وكل الإبداع يذهب إلى كتلة المشهد فقط.

**أسماء الكتل الثابتة** (للصق السريع):
`{FILFOUL_MASTER}` · `{LULU_MASTER}` · `{BUNDUQ_MASTER}` · `{ZAQZOUQ_MASTER}` ← من القسم 4.5 في الوثيقة الرئيسية
`{STYLE_SHEET}` · `{STYLE_SCENE}` · `{NEGATIVE}` ← من القسم 1 هنا

---

<a id="1"></a>
# 1️⃣ الكتل الثابتة

## 1.1 كتلة أسلوب الأوراق المرجعية `{STYLE_SHEET}`
تُستخدم لكل أوراق النموذج (الدوران، التعبيرات، الوضعيات، الأيدي، المقاسات، الأدوات).
```
official character model sheet for a high-end stylized 3D animated family series,
clean neutral studio lighting, soft even key light, gentle fill, subtle rim light,
pure light-grey seamless background (#EDEDED), no cast shadows on background,
orthographic-like camera, consistent scale across all views, consistent colors across all views,
crisp readable silhouettes, physically based materials, 4K, ultra detailed, production-ready reference
```

## 1.2 كتلة أسلوب المشاهد `{STYLE_SCENE}`
تُستخدم لرسومات المفهوم والبيئات والصورة الرئيسية.
```
high-end cinematic stylized 3D animation, feature-film quality, warm and inviting family tone,
rounded friendly shapes with soft bevels, rich tactile textures,
warm soft key light, colored violet-blue shadows (#5B5A8C) never black, rim light on every character,
clear catchlights in every eye, light atmospheric haze for depth, raised shadows, no crushed blacks,
vibrant but not neon saturation, backgrounds 25 percent less saturated than characters,
clear foreground, midground and background layers, 16:9 cinematic composition
```

## 1.3 كتلة الممنوعات `{NEGATIVE}`
هي الـ Negative Prompt الموحّد من القسم 4.5 في الوثيقة الرئيسية، **مضافاً إليها** ممنوعات خاصة بالأوراق والبيئات:
```
realistic photo, uncanny, creepy, horror, scary, dark, violent, weapon, blood,
extra fingers, missing fingers, deformed hands, extra limbs, asymmetric eyes,
changed outfit, different clothes, different hair, wrong colors, logo, text, watermark,
brand, trademark, adult proportions, sexualized, heavy makeup, harsh shadows, low quality,
mirrored image, flipped image, swapped left and right markings,
inconsistent views, different character between views, cropped feet, cropped head,
pitch black night, menacing trees, faces in trees, claw-like branches, gloomy, desaturated,
real-world signage, latin letters on signs, neon, glitch, motion blur on reference sheets
```

## 1.4 جدول «يمين الشخصية ↔ يمين المشاهد» (الأهم في كل الحزمة)
أدوات التوليد تخلط بين يمين الشخصية ويمين المشاهد. لذلك **كل علامة مكتوبة بجهة المشاهد في الصورة الأمامية**:

| الشخصية | العلامة | جهة الشخصية | ✅ في الصورة الأمامية تظهر على |
|---|---|---|---|
| فلفول | السن الناقصة (القاطعة العلوية) | يسار فلفول | **يمين المشاهد** |
| فلفول | رقعة النجمة الصفراء | يسار الصدر | **يمين المشاهد** |
| فلفول | النمش | 3 + 2 | **3 يمين المشاهد، 2 يسار المشاهد** |
| لولو | الشامة تحت العين | العين اليسرى | **يمين المشاهد** |
| لولو | القلم خلف الأذن | الأذن اليمنى | **يسار المشاهد** |
| لولو | الدفتر | تحت الذراع اليسرى | **يمين المشاهد** |
| لولو | المسطرة في الجيب | الجيب الأيمن | **يسار المشاهد** |
| زقزوق | النجمة البيضاء على الخد | الخد الأيسر | **يمين المشاهد** |
| بندق | — | علاماته متناظرة؛ ركّز على **3 أزرار** و**4 أصابع** | — |

> عند كتابة كتلة المشهد، أضف هذه الجملة القصيرة لزيادة الدقة إذا ظهرت أخطاء في الجهة:
> `front view: [marking] appears on the viewer's right side of the image`

---

<a id="2"></a>
# 2️⃣ سير العمل: من أول صورة إلى المرجع المعتمد

```
 ① استكشاف  →  ② اختيار  →  ③ ورقة الدوران  →  ④ الاعتماد  →  ⑤ كل ما بعده بالمرجع
  (بدون مرجع)    (صورة واحدة)   (من الصورة المختارة)  (المدير الإبداعي)   (تعبيرات، وضعيات، مشاهد)
```

| الخطوة | ماذا تفعل | المخرج | قاعدة |
|---|---|---|---|
| ① استكشاف | ولّد 8–12 صورة أمامية لكل شخصية بـ `{SHEET: front hero}` | لوحة خيارات | مسموح فقط في هذه الخطوة التوليد **بدون** صورة مرجعية |
| ② اختيار | اختر صورة واحدة تطابق **كل** أقفال الشخصية (القسم 4.1 في الوثيقة) | `REF_Filfoul_Front_v001` | لا تقبل صورة «تقريباً صحيحة»: خطأ واحد في الأقفال = رفض |
| ③ الدوران | ولّد ورقة الدوران مستخدماً الصورة المختارة مرجعاً | `MS_Filfoul_Turnaround_v001` | ثبّت الـ Seed وسجّله |
| ④ الاعتماد | المدير الإبداعي يوقّع على الورقة | حالة: **معتمد** | من الآن، هذه الورقة هي «المرجع الإلزامي» |
| ⑤ ما بعده | كل توليد لاحق = مرجع الدوران + الكتل الأربع | باقي الأوراق والمشاهد | **لا توليد بدون مرجع بعد الخطوة ④** |

> **نصيحة إنتاج:** إذا كان الفريق يملك مصمماً ثلاثي الأبعاد، فالمسار الأقوى هو: صور الخطوة ② ← نحت النموذج 3D الفعلي ← تصبح لقطات الـ Turntable المعتمدة هي المرجع لكل التوليدات. أدوات التوليد هنا **لتسريع رسومات المفهوم**، لا لتعويض نموذج الـ 3D في الإنتاج النهائي.

### صيغة الاستكشاف (الخطوة ①)
```
[SHEET]  full-body front hero view, standing in a relaxed confident pose, arms slightly away from body,
         full figure visible from cap to shoes, centered
[CHARACTER] {FILFOUL_MASTER}
[STYLE]  {STYLE_SHEET}
[NEG]    {NEGATIVE}
```
استبدل `{FILFOUL_MASTER}` بالشخصية المطلوبة، وعدّل «from cap to shoes» حسب الشخصية:
بندق ← `from ear tufts to feet and tail tip` · زقزوق ← `from crest tips to feet and tail feathers`

---

<a id="3"></a>
# 3️⃣ ورقة الدوران (Turnaround) — 8 زوايا

## 3.1 كتلة الورقة (مشتركة للشخصيات الأربع)
```
[SHEET] character turnaround sheet, the same character shown 8 times in one row, equal spacing,
        identical height and scale in every view, neutral relaxed A-pose, neutral friendly expression,
        views from left to right: front, three-quarter front right, right side profile,
        three-quarter back right, back, three-quarter back left, left side profile, three-quarter front left,
        feet aligned on one ground line, small view labels are NOT drawn
```

## 3.2 إضافات إلزامية لكل شخصية (تُضاف في كتلة المشهد)

**🌶️ فلفول**
```
[SCENE] cap visible from all angles with its 15-degree backward tilt identical in every view,
        the single springy curl visible from the back opening of the cap in back and side views,
        star patch visible only in front and three-quarter front views, on the viewer's right in the front view,
        side pockets bulging in every view, green laces and red soles readable
```

**🔬 لولو**
```
[SCENE] two round side buns at identical height in every view, one pearl hair tie on each bun,
        goggles resting on the forehead in every view, pencil behind her right ear (viewer's left in front view),
        purple notebook under her left arm in every view, ruler peeking from the right pocket,
        dress hem at knee level in every view
```

**🌰 بندق**
```
[SCENE] huge fluffy tail visible in every view, curving up behind him like an inverted question mark,
        tail tip cream-colored, vest with exactly three wooden buttons visible in front views,
        knit texture visible on the back of the vest in back views, ear tufts visible in every view,
        two front teeth visible in front and three-quarter views
```

**🐦 زقزوق**
```
[SCENE] exactly three crest feathers in every view in the neutral backward-swept shape,
        white star marking on his left cheek (viewer's right in front view), visible only on that side in profile,
        wings folded at rest with three finger-like tip feathers, three fan-shaped tail feathers,
        round body, oversized head
```

## 3.3 مثال كامل مُجمّع (فلفول)
> هذا مثال لتوضيح طريقة اللصق. في الاستخدام الفعلي يُلصق نص `{FILFOUL_MASTER}` من الوثيقة الرئيسية كما هو.
```
character turnaround sheet, the same character shown 8 times in one row, equal spacing,
identical height and scale in every view, neutral relaxed A-pose, neutral friendly expression,
views from left to right: front, three-quarter front right, right side profile,
three-quarter back right, back, three-quarter back left, left side profile, three-quarter front left,
feet aligned on one ground line, small view labels are NOT drawn,

Filfoul, 8-year-old Arab boy, high-end stylized 3D animated feature film character,
3.5 heads tall, warm medium-tan skin, big amber-brown eyes, thick dark-brown curly hair
with one single springy curl sticking out of the back opening of his cap,
green baseball cap (#3FA34D) worn tilted back 15 degrees with a small pepper-stem loop on top,
chili-red short-sleeve crew-neck t-shirt (#E63B2E) with a small yellow star patch on his left chest,
navy knee-length shorts (#2B3A67) with two big bulging side pockets,
white sneakers with green laces and red soles, white socks with one red stripe,
missing upper front tooth (right side from viewer), 5 freckles (3 on viewer's right, 2 on viewer's left),
rosy cheeks, five-fingered hands, energetic expressive pose, soft cinematic lighting,
subsurface scattering skin, visible cotton fabric weave,

official character model sheet for a high-end stylized 3D animated family series,
clean neutral studio lighting, soft even key light, gentle fill, subtle rim light,
pure light-grey seamless background (#EDEDED), no cast shadows on background,
orthographic-like camera, consistent scale across all views, consistent colors across all views,
crisp readable silhouettes, physically based materials, 4K, ultra detailed, production-ready reference,

cap visible from all angles with its 15-degree backward tilt identical in every view,
the single springy curl visible from the back opening of the cap in back and side views,
star patch visible only in front and three-quarter front views, on the viewer's right in the front view,
side pockets bulging in every view, green laces and red soles readable
```
**الإعدادات المقترحة:** نسبة العرض 3:1 أو 21:9 · مرجع الشخصية: `REF_Filfoul_Front_v001` بقوة عالية · Seed مثبت.

> ⚠️ **ملاحظة:** الجملة `energetic expressive pose` داخل الـ Master تتعارض مع وضعية A-pose في الدوران. **لا تحذفها من الـ Master** (القاعدة: لا يُعدّل نص الشخصية)، بل كتلة الورقة تتقدّم عليها بالترتيب، وإن استمر التعارض أضف `neutral A-pose takes priority` في كتلة المشهد.

> 💡 **إذا عجزت الأداة عن 8 زوايا في صورة واحدة:** ولّد الزوايا على دفعتين (4 + 4) بنفس الـ Seed والمرجع، أو كل زاوية منفردة بجملة `single view: [angle]`، ثم ركّبها في ورقة واحدة يدوياً. **ممنوع** صنع الزاوية اليسرى بقلب اليمنى.

---

<a id="4"></a>
# 4️⃣ ورقة التعبيرات — 16 تعبيراً

## 4.1 كتلة الورقة
```
[SHEET] facial expression sheet, head and shoulders only, the same character 16 times in a 4 by 4 grid,
        identical head size, identical three-quarter front camera angle, identical lighting in every cell,
        outfit and hair exactly the same in every cell, only the facial expression changes
```

## 4.2 كتلة المشهد: التعبيرات الـ 16 بالترتيب
```
[SCENE] row 1: neutral, happy smile, big laugh, excited;
        row 2: curious, thinking, surprised, comic shock;
        row 3: confused, shy, guilty, slightly sad;
        row 4: frustrated (mild, not angry), determined, proud, tender and warm
```

## 4.3 إضافات خاصة بكل شخصية
| الشخصية | أضف في كتلة المشهد | لماذا |
|---|---|---|
| فلفول | `the missing front tooth is visible in every open-mouth expression; the curl stands straight up when excited and droops when guilty` | الخصلة جزء من التمثيل |
| لولو | `goggles stay on the forehead in every cell; in "thinking" she taps the pencil on her chin` | تعبيرها الأيقوني |
| بندق | `sleepy half-closed lids in neutral, eyes wide open only in surprised, comic shock and excited; two front teeth always visible` | عيونه المفتوحة حدث نادر = كوميديا |
| زقزوق | `crest shapes per expression: neutral = swept back; excited and surprised = straight up like an exclamation mark; confused and curious = curled like a question mark; guilty and sad = drooping forward over the eye; comic shock = puffed like a spark; tender = small heart shape` | نظام العُرف المقنّن (القسم 3.4 في الوثيقة) |

## 4.4 ممنوعات التعبيرات (أضفها إلى `{NEGATIVE}`)
```
angry, rage, furious, hateful, contempt, sneer, crying heavily, tears streaming, menacing grin
```

---

<a id="5"></a>
# 5️⃣ ورقة الوضعيات وورقة الأيدي

## 5.1 الوضعيات الـ 12 (Pose Sheet)
```
[SHEET] character pose sheet, the same character 12 times in a 4 by 3 grid, full body in every cell,
        identical scale, identical outfit, dynamic but readable silhouettes
```

**كتلة المشهد لكل شخصية:**

**🌶️ فلفول**
```
[SCENE] 1 signature pose: index finger raised high, curl standing straight up, big grin (the idea pose);
        2 running leaning forward 20 degrees, arms swinging; 3 comic skid stop with a little dust puff;
        4 jumping with joy; 5 scratching the back of his head with his right hand, cap tipped forward, curl drooping;
        6 pulling a random treasure out of his pocket; 7 sitting cross-legged; 8 pointing ahead bravely;
        9 hugging a friend (friend not shown); 10 peeking from behind a wall; 11 waving hello; 12 arms crossed proudly
```

**🔬 لولو**
```
[SCENE] 1 signature pose: one finger raised, goggles still on forehead, notebook open in her other hand ("wait, let me calculate");
        2 writing in her notebook; 3 pulling goggles down over her eyes for an experiment; 4 adjusting a gear with a small screwdriver;
        5 tapping the pencil on her chin while thinking; 6 walking briskly with neat posture; 7 pointing at a chalkboard (not shown);
        8 hands on hips, mildly unimpressed; 9 laughing with her hand over her mouth; 10 looking through a telescope;
        11 sitting and reading; 12 high-five pose
```

**🌰 بندق**
```
[SCENE] 1 signature pose: hand on his tummy, ears perked, eyes suddenly wide ("did someone say... food?");
        2 slow walk with tail swaying; 3 napping curled inside his own tail; 4 hugging a giant walnut;
        5 cheeks puffed full of nuts; 6 wise calm pose, one finger raised, eyes half closed;
        7 yawning big; 8 using his tail as a pillow for a friend; 9 slow wave; 10 surprised jump with tail puffed;
        11 sitting and sipping from a tiny tea cup; 12 gentle hug
```

**🐦 زقزوق**
```
[SCENE] 1 signature pose: wings spread wide, crest straight up like an exclamation mark, beak open ("breaking news!");
        2 fast flying with a speed arc; 3 hovering; 4 perched on a branch; 5 shouting through his acorn-cap megaphone;
        6 whispering a secret with wing cupped; 7 landing with a tiny bounce; 8 dizzy after a crash (cute, small stars);
        9 crest drooping, guilty; 10 sitting on top of a cap (cap not shown); 11 pointing with his wing feathers; 12 tiny happy dance
```

## 5.2 ورقة الأيدي (للشخصيات الثلاث ذات الأيدي)
```
[SHEET] hand pose sheet, close-up of the character's hand 12 times in a 4 by 3 grid, same hand size, same skin or fur in every cell
[SCENE] relaxed open, pointing, index finger raised, fist (gentle, not threatening), thumbs up, waving,
        holding a pencil, holding a cup, grabbing a rope, counting three fingers, palm up asking, high five
```
| الشخصية | تحذير في كتلة المشهد |
|---|---|
| فلفول ولولو | `exactly five fingers, child-sized soft hands` |
| بندق | `exactly four fingers: three fingers and a thumb, darker paw palms (#7A4A24)` · واستبدل `counting three fingers` بـ `counting two fingers` |
| زقزوق | لا ورقة أيدي — يُكتفى بـ **ورقة الأجنحة**: `wing poses: folded, spread, pointing with three tip feathers, wave, cupped whisper, covering eyes` |

---

<a id="6"></a>
# 6️⃣ صورة المقاسات الجماعية (Scale Lineup)

```
[SHEET] group scale lineup, four characters standing side by side on one ground line, full body, front view,
        horizontal height reference lines in the background, left to right: Filfoul, Lulu, Bunduq, Zaqzouq
[CHARACTER] {FILFOUL_MASTER} — {LULU_MASTER} — {BUNDUQ_MASTER} — {ZAQZOUQ_MASTER}
[STYLE] {STYLE_SHEET}
[SCENE] Lulu is slightly taller than Filfoul, her eye line visibly higher than his;
        Lulu's buns reach above the top of Filfoul's cap;
        Bunduq standing upright, the top of his head reaches the middle of Filfoul's chest,
        his tail tip rises a little higher than his head;
        Zaqzouq is a tiny bird about the size of Filfoul's head, perched on a small wooden post at Filfoul's head height
        so his size is comparable
[NEG] {NEGATIVE}, characters of equal height, giant bird, tiny boy
```

**مرجع الأرقام** (من القسم 3.5 في الوثيقة): لولو 130 سم (136 بالكعكتين) · فلفول 125 سم (131 بالكاب والخصلة) · بندق 60 سم (الذيل 105) · زقزوق 18 سم.

> **ملاحظة:** الصور الجماعية أصعب ما تتقنه أدوات التوليد. إن اختلطت ملامح الشخصيات، ولّد كل شخصية منفردة على نفس الخلفية بنفس الكاميرا، ثم ركّبها يدوياً على خطوط المقاس. **الصورة المركبة يدوياً مقبولة تماماً كمرجع.**

### الصورة الودية الجماعية (للعرض فقط، ليست مرجعاً تقنياً)
```
[SHEET] friendly group portrait, the four friends together in the courtyard of Filfoul's house under the big walnut tree,
        warm morning light
[SCENE] Filfoul in front doing his signature idea pose, Lulu beside him holding her notebook and smiling knowingly,
        Bunduq sitting on a low branch hugging a walnut, Zaqzouq perched on top of Filfoul's cap with crest straight up
[STYLE] {STYLE_SCENE}
```

---

<a id="7"></a>
# 7️⃣ رسومات المفهوم للبيئات (Environment Concepts)

## 7.1 كتلة ورقة البيئة
```
[SHEET] environment concept art, establishing wide shot, no characters, eye-level camera at about 1 meter height
        (child's eye level), 24mm lens feel
[STYLE] {STYLE_SCENE}
[NEG]   {NEGATIVE}
```
> **لماذا بدون شخصيات؟** لأن البيئة تُعتمد أولاً كمكان مستقل، ثم تُضاف الشخصيات لاحقاً بمراجعها. هذا يمنع أداة التوليد من «اختراع» شخصيات جديدة تشبه أبطالنا.

**لوحة ألوان القرية** (من القسم 5.2 في الوثيقة) تُضاف في نهاية أي وصف بيئة عند الحاجة:
```
palette: sandy gold walls (#E9C893), ivory walls (#F4E9D4), terracotta roofs (#C8693D),
indigo blue (#2F6DB5), mint green (#6CC4A1) and saffron yellow (#F2B134) doors and shutters,
honey-brown wood (#9C6B3F), spring-green grass (#8CC63F), warm olive foliage (#5E9A3A),
bright turquoise river water (#3CC6C0), clear day sky (#8FD3F4), violet-blue shadows (#5B5A8C)
```

## 7.2 البيئات الرئيسية — كتلة المشهد لكل بيئة

**🏘️ حارة البيوت الملونة — صباح باكر**
```
[SCENE] a winding cobblestone alley of rounded sandy stones in a warm pan-Arab village,
        two-story houses in warm pastel colors on both sides, arched wooden doors in indigo, mint and saffron,
        simplified wooden mashrabiya window screens, potted plants on every doorstep,
        colorful laundry lines strung between houses, a small zellige drinking fountain halfway down the alley,
        a sleeping cat on a low blue wall, stone steps climbing toward a hill in the background,
        early morning peach-gold light (#FFD7A8), soft light-blue shadows, gentle morning haze
```

**🏠 فناء بيت فلفول — نهار**
```
[SCENE] a square inner courtyard tiled with green and white zellige, a huge round-crowned walnut tree in the center
        with a small round green door in its trunk at adult shoulder height reached by a sloping branch like a stair,
        a small stone fountain, a long wooden bench, a rope swing hanging from a low branch,
        sandy gold walls (#E9C893), an indigo blue arched door (#2F6DB5), mint green window frames,
        jasmine climbing the wall, a small wind-catcher tower on the roof,
        warm white daylight (#FFF4E0), dappled leaf shadows in soft violet
```

**🔭 مختبر السطح (لولو) — عصر ذهبي**
```
[SCENE] a small glass rooftop room, half greenhouse half workshop, on top of an ivory house,
        a tidy wooden workbench with tools neatly arranged on a pegboard, a brass telescope pointing at the sky,
        a chalkboard with friendly invention sketches and simple diagrams (no readable text),
        shelves of labeled jars of screws and gears, potted plants in identical pots,
        a small wind wheel spinning on the roof, a short safe wooden rope bridge with railings
        leading to the window of the neighboring house, golden afternoon light (#FFB86B), violet shadows
```

**🌰 داخل شجرة الجوز (بندق) — ليل دافئ**
```
[SCENE] the cozy hollow inside a walnut tree, round organic wooden walls, a tiny glowing lantern,
        a giant pillow made of leaves, a pantry door bulging and barely holding back a pile of nuts,
        hand-drawn pictures of friends pinned to the wood, a tiny tea cup on a stump table,
        warm golden-orange interior light, a round window showing a starry blue-violet night sky
```

**⛲ الساحة الكبرى وبرج الساعة — صباح السوق**
```
[SCENE] a round village square paved with a large simplified eight-pointed star zellige pattern,
        a three-tiered stone fountain in the center, a stone clock tower with a small blue dome on one side,
        a round cozy nest decorated with colorful threads and a tiny bell sitting on top of the tower above the clock,
        a stone bakery front with a chimney puffing small cloud-shaped smoke, market stalls with striped fabric awnings,
        wooden benches, orange trees in large pots, hanging lanterns, signs only with simple Arabic shapes (no readable words),
        bright morning light, lively but uncluttered
```
**نسخة المساء:** استبدل السطر الأخير بـ `evening, lanterns glowing warm gold (#FFC56B), moonlit blue sky (#7A8CD6), cozy family gathering atmosphere`

**🌻 حديقة الجدة نعناعة — نهار**
```
[SCENE] a wide community garden behind the alley, neat wooden raised beds of mint, basil, tomatoes and peppers,
        pomegranate, fig and lemon trees, winding stone paths, a row of giant sunflowers all turned in one direction,
        a friendly smiling scarecrow with a straw hat standing still, a stone well with a locked wooden lid,
        a green tool shed, a bench under a grapevine arbor, a wooden beehive,
        the most saturated greens, yellows and natural reds in the series, warm white daylight
```

**🏫 مدرسة التلة — نهار**
```
[SCENE] a single-story stone school on a gentle hill, open arches along a shaded portico,
        a brass bell hanging at the entrance, a soft dirt playground with a wooden swing, a wooden slide
        and a big shade tree, the village rooftops visible below, inviting, bright and friendly, never gloomy
```

**🌲 غابة الفيروز — نهار**
```
[SCENE] a lush friendly forest beyond a wooden bridge over a turquoise river,
        huge round-crowned trees, green leaves with subtle turquoise accents, warm god rays through the canopy,
        round colorful mushrooms softly glowing in the shade, butterflies, small streams,
        a natural rock shaped like a smiling face, an old friendly oak tree, a small pond with frogs on lily pads
```
**نسخة الغسق (أقصى «ظلام» مسموح):** استبدل `warm god rays through the canopy` بـ `golden-violet dusk, glowing mushrooms and light-butterflies, sky still bright at the horizon, never dark`

**🌳 شجرة الحكايات — غروب**
```
[SCENE] an ancient giant olive tree on top of the northern hill, softly twisted trunk, a round stone bench beneath,
        silver-green leaves with a few golden leaves among them, each golden leaf bearing a tiny simple engraved symbol,
        one new golden leaf just beginning to glow with soft magical light particles,
        pink-orange sunset light (#FF9A76), deep violet shadows, the village visible far below
```

> **عدد الأوراق الذهبية في رسم المفهوم:** ارسم ورقة واحدة متوهجة فقط (حالة الحلقة 1). عدد الأوراق في كل حلقة يُتابَع في سجل الاستمرارية (القسم 5.11 في الوثيقة).

---

<a id="8"></a>
# 8️⃣ ورقة الأدوات الثابتة (Props Sheet)

```
[SHEET] prop design sheet, each object shown in front view and three-quarter view, light-grey background,
        consistent scale indicated by a small ruler, no characters
[STYLE] {STYLE_SHEET}
```

| الأداة | كتلة المشهد |
|---|---|
| دفتر الاختراعات (لولو) | `a hardcover notebook with a purple cover (#6A4C93) and an embossed golden gear emblem (#E0B13A), slightly worn corners, ribbon bookmark` |
| نظارة المختبر (لولو) | `vintage copper lab goggles (#B87333) with round amber lenses (#FFB347), soft leather strap` |
| بلوطة المذياع (زقزوق) | `a hollow acorn cap turned into a tiny megaphone, polished warm brown, sized for a small bird` |
| صدرية بندق | `a small mustard knitted vest (#E0A526), visible knit stitches, exactly three round wooden buttons (#7B4B2A)` |
| كاب فلفول | `a green baseball cap (#3FA34D) with a small pepper-stem-shaped loop on top and a back opening` |
| صندوق الكنوز (فلفول) | `a small wooden treasure box holding shiny pebbles, a blue feather, a brass gear, a marble and a seashell` |
| الورقة الذهبية | `a single golden olive leaf with a tiny engraved symbol, soft inner glow, magical light particles` |

> **قاعدة:** كل أداة معتمدة تُحفظ بكود ثابت (`PROP_LuluNotebook_v001`) ولا تُعاد تصميمها في الحلقات.

---

<a id="9"></a>
# 9️⃣ الصورة الرئيسية للمسلسل (Key Art)

```
[SHEET] series key art, cinematic poster composition, 16:9, with empty sky space at the top for the logo added later
[CHARACTER] {FILFOUL_MASTER} — {LULU_MASTER} — {BUNDUQ_MASTER} — {ZAQZOUQ_MASTER}
[STYLE] {STYLE_SCENE}
[SCENE] the four friends on top of the northern hill at golden hour beside the ancient olive Story Tree,
        Filfoul in the center mid-jump with his index finger raised and his curl standing straight up,
        Lulu beside him pulling her goggles down with a confident smile, holding her notebook,
        Bunduq sitting at the base of the tree hugging a walnut, eyes half closed, content,
        Zaqzouq flying just above Filfoul's cap with his crest straight up and wings spread,
        the colorful village, the clock tower and the turquoise river spread out below,
        a few golden leaves glowing in the tree, warm golden light (#FFB86B), violet shadows, sense of wonder and fun
[NEG] {NEGATIVE}
```

**نسخة 9:16 (للمقاطع القصيرة والغلاف العمودي):** أضف `vertical 9:16, characters stacked in the center safe zone, logo space at the top, nothing important in the bottom 20 percent`.

> **الشعار:** **لا يُولَّد نص الشعار بأداة التوليد** (تُخطئ في الحروف العربية). يُصمم الشعار «فلفول والعالم العجيب» يدوياً من مصمم خطوط، ويُضاف لاحقاً.

---

<a id="10"></a>
# 🔟 فحص الانحراف وإصلاح الأخطاء الشائعة

## 10.1 قائمة الفحص السريع لكل صورة مولّدة (30 ثانية)
| ✔ | البند |
|---|---|
| ☐ | الألوان الرئيسية صحيحة (قارن بقطّارة الألوان مع الـ HEX) |
| ☐ | عدد الأصابع: 5 لفلفول ولولو، **4** لبندق، **3** ريشات لأطراف أجنحة زقزوق |
| ☐ | العلامات في جهتها الصحيحة (جدول 1.4) |
| ☐ | زقزوق: **3** ريشات عُرف بالضبط · بندق: **3** أزرار بالضبط · فلفول: **5** نمشات |
| ☐ | الملابس كاملة ولم يُضَف أو يُحذف أي عنصر |
| ☐ | لا نصوص، لا شعارات، لا علامات مائية |
| ☐ | الإحساس العام ودود وآمن (لا ظلال سوداء، لا ملامح مخيفة) |

**أي بند غير محقق = الصورة مرفوضة.** تُؤرشف مع سبب الرفض ولا تُحذف.

## 10.2 الأخطاء الشائعة وطريقة إصلاحها
| الخطأ | السبب المرجّح | الإصلاح |
|---|---|---|
| النجمة/الشامة في الجهة الخطأ | خلط يمين الشخصية بيمين المشاهد | أضف `appears on the viewer's right side of the image`، وارفع قوة الصورة المرجعية |
| عُرف زقزوق 4 أو 5 ريشات | الأداة «تجمّل» الريش | أضف `exactly three crest feathers, no more` في المشهد و`extra crest feathers` في الممنوعات |
| بندق بخمسة أصابع | الأداة تفترض يد إنسان | `four-fingered paws, three fingers and a thumb` في المشهد + `five fingers` في الممنوعات |
| الكاب يتحول لقبعة عادية أو يُلبس للأمام | ضعف وصف الزاوية | `cap brim pointing slightly up and back, tilted back 15 degrees` |
| اختفاء الخصلة العنيدة | الكاب يغطي الشعر | `one curl clearly sticking out of the cap's back opening` |
| لولو بدون القلم أو النظارة | كثرة الإكسسوارات | ولّد بدقة أعلى، أو صحّح يدوياً بأداة التعديل الموضعي (Inpainting) |
| الشخصيات تبدو أكبر سناً | انجراف الأداة نحو نسب البالغين | `child proportions, big head, 3.5 heads tall` + `teenager, adult` في الممنوعات |
| الألوان باهتة أو «نيون» | التدرج اللوني للأداة | صحّح في مرحلة التلوين بعد التوليد، لا بإعادة صياغة وصف الشخصية |
| أداة التوليد تكتب نصاً على اللافتات | تفسير «sign» كنص | `blank signs with simple decorative shapes` |

> **القاعدة الذهبية للإصلاح:** نُصلح بإضافة جملة **في كتلة المشهد أو الممنوعات فقط**. لا نعدّل نص الـ Master أبداً. إن احتجنا لتعديل دائم في الـ Master فهذا **قرار من المدير الإبداعي** يُكتب في الوثيقة الرئيسية برقم نسخة جديد.

---

<a id="11"></a>
# 1️⃣1️⃣ سجل التوليد (Generation Log)

كل صورة معتمدة أو مرفوضة تُسجَّل بهذه الحقول (تكملة للقسم 8.4 في الوثيقة الرئيسية):

| الحقل | مثال |
|---|---|
| اسم الملف | `CA_Filfoul_Turnaround_v003.png` |
| نوع الورقة | Turnaround |
| الأداة وإصدار الموديل | (اسم الأداة) — (رقم الإصدار) |
| الـ Seed | 482913 |
| الصورة المرجعية وقوتها | `REF_Filfoul_Front_v001` — عالية |
| كتلة المشهد المستخدمة | (النص كاملاً) |
| النتيجة | ✅ معتمد / ❌ مرفوض |
| سبب الرفض | السن الناقصة في الجهة الخطأ |
| المراجِع | مشرف الاستمرارية |

**أكواد البادئات:** `CA_` رسم مفهوم · `MS_` ورقة نموذج · `REF_` مرجع معتمد · `ENV_` بيئة · `PROP_` أداة · `KA_` صورة رئيسية

---

## ✅ ترتيب التنفيذ المقترح لهذه المرحلة
| # | المهمة | يعتمد على |
|---|---|---|
| 1 | استكشاف الشخصيات الأربع (القسم 2) | — |
| 2 | اعتماد صورة أمامية لكل شخصية | 1 |
| 3 | أوراق الدوران الأربع (القسم 3) | 2 |
| 4 | صورة المقاسات (القسم 6) | 3 |
| 5 | البيئات الثلاث الأولى: الحارة، فناء فلفول، الساحة الكبرى (القسم 7) | يمكن بالتوازي مع 1–4 |
| 6 | التعبيرات والوضعيات والأيدي (القسمان 4 و5) | 3 |
| 7 | الأدوات (القسم 8) والبيئات الباقية | 3 |
| 8 | الصورة الرئيسية (القسم 9) | كل ما سبق |

بعد اعتماد هذه المرحلة، تنتقل الوثيقة الرئيسية إلى **المرحلة 7: غرفة الكتابة** (قائمة الحكايات الـ 26).

---

> **إقرار:** كل الأوصاف في هذه الحزمة تصف شخصيات وبيئات **أصلية** لمسلسل «فلفول والعالم العجيب». لا تُستخدم أسماء أعمال أو استوديوهات أو فنانين آخرين كمرجع أسلوبي في أي وصف، لتفادي تقليد أساليب محمية وضمان هوية بصرية خاصة بالمسلسل.

**🌶️ فلفول والعالم العجيب — كل مغامرة تعلّمنا شيئاً... وكل خطأ وراءه حكاية!**

</div>
