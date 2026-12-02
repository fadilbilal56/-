# وكيل ذكاء اصطناعي لخدمة العملاء (نسخة تجريبية)

وكيل مبني على Claude بيعمل 3 مهام:

| المهمة | الأداة | مربوطة بـ |
|---|---|---|
| يرد على العملاء (أسعار، خدمات، مواعيد عمل، أسئلة شائعة) | معلومات المنشأة في البرومبت | `data/business.json` |
| يحجز / يعرض / يلغي المواعيد | `check_availability`, `book_appointment`, `find_appointments`, `cancel_appointment` | `data/appointments.json` |
| يتابع الطلبات (تقارير، أجهزة، شحنات...) | `track_order` | `data/orders.json` |

البيانات الحالية لعيادة قلب تجريبية. غيّر ملفات `data/` لأي نشاط تاني (مطعم، صالون، متجر...).

## التشغيل

```bash
cd ai-agent
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...     # من console.anthropic.com
python server.py                        # افتح http://localhost:8000
```

أو تجربة في الطرفية: `python agent.py`
اختبارات الأدوات (من غير مفتاح): `python test_tools.py`

## الملفات

- `agent.py`: حلقة الوكيل (Claude + الأدوات) والتعليمات (system prompt)
- `tools.py`: الأدوات والمنطق (المواعيد الفاضية، منع الحجز المكرر...)
- `server.py`: سيرفر بسيط + API (`POST /api/chat`, `GET /api/state`)
- `static/index.html`: صفحة الشات + لوحة جانبية بالمواعيد والطلبات

## الخطوات الجاية للإنتاج

1. **واتساب**: ربط `POST /api/chat` بـ WhatsApp Cloud API (webhook)، و`session_id` = رقم العميل.
2. **تقويم حقيقي**: استبدال `check_availability`/`book_appointment` بـ Google Calendar أو نظام العيادة.
3. **نظام الطلبات**: استبدال `track_order` باستعلام من قاعدة بيانات أو API.
4. **حفظ المحادثات** في قاعدة بيانات بدل الذاكرة، وتحويل للموظف البشري عند الحاجة.
