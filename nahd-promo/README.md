# نَهْض الجزيرة — إعلان ترويجي 60 ثانية (عمودي 1080×1920)

- الفيديو العمودي (ريلز/واتساب): `out/nahd-promo.mp4`
- نسخة اليوتيوب 16:9 (1920×1080): `out/nahd-promo-youtube.mp4` + الصورة المصغّرة `out/youtube-thumbnail.jpg`
- المشاهد: `src/Scene1.tsx` (0–10ث) · `Scene2.tsx` (10–25ث) · `Scene3.tsx` (25–42ث) · `Scene45.tsx` (42–60ث)
- الصوت مُولَّد برمجياً: `python3 scripts/soundtrack.py public/soundtrack.wav`
- الصور مقتطعة من الصفحة الأولى للعدد الأول.

إعادة الإخراج:
```
npm install
npx remotion render src/index.ts NahdPromo out/nahd-promo.mp4
npx remotion render src/index.ts NahdPromoYouTube out/nahd-promo-youtube.mp4
```
