"""الوكيل نفسه: يكلم Claude ويشغّل الأدوات لحد ما يوصل لرد نهائي."""
import json
from datetime import datetime

import anthropic

import tools

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

AR_DAYS = {"monday": "الإثنين", "tuesday": "الثلاثاء", "wednesday": "الأربعاء", "thursday": "الخميس",
           "friday": "الجمعة", "saturday": "السبت", "sunday": "الأحد"}


def system_prompt():
    b = tools.business()
    return f"""أنت موظف خدمة عملاء ذكي لـ "{b['name']}" ({b['type']}).
مهامك: ترد على أسئلة العملاء من معلومات المنشأة، تحجز المواعيد، وتتابع الطلبات.

أسلوبك:
- رد بنفس لهجة العميل (سعودي، مصري، فصحى...) وبشكل مختصر وودود، زي رسالة واتساب.
- اعتمد فقط على المعلومات تحت وعلى نتائج الأدوات. لو حاجة مش موجودة، قل إنك هتحوّل السؤال للاستقبال ({b['phone']}).
- لا تعطِ تشخيص أو نصيحة علاجية أو جرعات أدوية. لو العميل وصف أعراض طارئة (ألم صدر شديد، ضيق نفس مفاجئ، إغماء) اطلب منه فوراً يتصل بالإسعاف 997 أو يروح أقرب طوارئ.

الحجز:
- استخدم check_availability قبل ما تقترح مواعيد، واعرض 3-4 مواعيد بس.
- قبل book_appointment لازم يكون معاك: الاسم، رقم الجوال، الخدمة، اليوم، الساعة — واعرضهم على العميل يأكدهم.
- بعد الحجز ابعت رقم الموعد والسعر وتذكير بالحضور قبلها بربع ساعة.

الطلبات: استخدم track_order برقم الجوال وقل الحالة بوضوح.

معلومات المنشأة (JSON):
{json.dumps(b, ensure_ascii=False)}"""


def _today_note():
    now = datetime.now()
    day = AR_DAYS[tools.WEEKDAYS[now.weekday()]]
    return f"الوقت الحالي: {day} {now.strftime('%Y-%m-%d %H:%M')}."


def chat(messages):
    """messages: سجل المحادثة (يتعدّل في مكانه). يرجع نص الرد وقائمة الأدوات اللي اتنادت."""
    used = []
    for _ in range(10):  # حد أقصى للفات الأدوات
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=system_prompt() + "\n\n" + _today_note(),
            tools=tools.TOOLS,
            messages=messages,
            output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "refusal":
            return "معلش، مقدرش أساعد في الطلب ده. تقدر تتواصل مع الاستقبال مباشرة.", used
        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text").strip()
            return text or "تمام 👍", used

        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            out = tools.run_tool(block.name, block.input)
            used.append({"tool": block.name, "input": block.input, "output": out})
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(out, ensure_ascii=False),
                "is_error": "error" in out,
            })
        messages.append({"role": "user", "content": results})
    return "حصل ضغط على النظام، جرب تاني بعد شوية.", used


if __name__ == "__main__":
    # تجربة سريعة في الطرفية
    history = []
    print("اكتب رسالتك (Ctrl+C للخروج)")
    while True:
        history.append({"role": "user", "content": input("\nالعميل: ")})
        reply, _ = chat(history)
        print("الوكيل:", reply)
