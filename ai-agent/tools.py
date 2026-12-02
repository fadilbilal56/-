"""أدوات الوكيل: معلومات المنشأة، المواعيد، الطلبات.

كل البيانات في ملفات JSON داخل مجلد data/ — غيّرها لتناسب نشاطك.
لاحقاً تقدر تستبدل الدوال دي بربط حقيقي (Google Calendar، نظام الطلبات...).
"""
import json
import threading
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).parent / "data"
_lock = threading.Lock()

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
STATUS_AR = {"waiting": "بالانتظار", "in_progress": "قيد التنفيذ", "ready": "جاهز", "delivered": "تم التسليم"}


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _save(name, obj):
    (DATA / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def business():
    return _load("business.json")


def _norm_phone(p):
    digits = "".join(ch for ch in str(p) if ch.isdigit())
    return digits[-9:]  # آخر 9 أرقام تكفي للمطابقة (05xxxxxxxx أو 9665xxxxxxxx)


def _all_slots(day: date):
    wh = business()["working_hours"]
    if WEEKDAYS[day.weekday()] not in wh["days"]:
        return []
    start = datetime.combine(day, datetime.strptime(wh["start"], "%H:%M").time())
    end = datetime.combine(day, datetime.strptime(wh["end"], "%H:%M").time())
    step = timedelta(minutes=wh["slot_minutes"])
    out, t = [], start
    while t + step <= end:
        out.append(t.strftime("%H:%M"))
        t += step
    return out


def check_availability(date_str: str, now: datetime | None = None):
    now = now or datetime.now()
    try:
        day = date.fromisoformat(date_str)
    except ValueError:
        return {"error": "صيغة التاريخ لازم تكون YYYY-MM-DD"}
    if day < now.date():
        return {"date": date_str, "available": [], "note": "التاريخ ده عدى."}
    slots = _all_slots(day)
    if not slots:
        return {"date": date_str, "available": [], "note": business()["working_hours"]["note"]}
    booked = {a["time"] for a in _load("appointments.json") if a["date"] == date_str and a["status"] == "confirmed"}
    free = [s for s in slots if s not in booked]
    if day == now.date():
        free = [s for s in free if s > now.strftime("%H:%M")]
    return {"date": date_str, "weekday": WEEKDAYS[day.weekday()], "available": free}


def book_appointment(name, phone, service_id, date_str, time, now: datetime | None = None):
    services = {s["id"]: s for s in business()["services"]}
    if service_id not in services:
        return {"error": f"خدمة غير معروفة. المتاح: {', '.join(services)}"}
    with _lock:
        avail = check_availability(date_str, now)
        if "error" in avail:
            return avail
        if time not in avail["available"]:
            return {"error": "الموعد ده مش متاح", "available": avail["available"]}
        appts = _load("appointments.json")
        appt = {
            "id": "A-" + uuid.uuid4().hex[:6].upper(),
            "name": name,
            "phone": phone,
            "service_id": service_id,
            "service": services[service_id]["name"],
            "price": services[service_id]["price"],
            "date": date_str,
            "time": time,
            "status": "confirmed",
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        appts.append(appt)
        _save("appointments.json", appts)
    return {"ok": True, "appointment": appt}


def find_appointments(phone):
    p = _norm_phone(phone)
    return {"appointments": [a for a in _load("appointments.json") if _norm_phone(a["phone"]) == p and a["status"] == "confirmed"]}


def cancel_appointment(appointment_id, phone):
    with _lock:
        appts = _load("appointments.json")
        for a in appts:
            if a["id"] == appointment_id and _norm_phone(a["phone"]) == _norm_phone(phone):
                if a["status"] != "confirmed":
                    return {"error": "الموعد ملغي بالفعل"}
                a["status"] = "cancelled"
                _save("appointments.json", appts)
                return {"ok": True, "appointment": a}
    return {"error": "مافيش موعد بالرقم ده مسجل على رقم الجوال ده"}


def track_order(phone, order_id=None):
    p = _norm_phone(phone)
    found = [o for o in _load("orders.json") if _norm_phone(o["phone"]) == p and (not order_id or o["id"] == order_id)]
    if not found:
        return {"orders": [], "note": "مافيش طلبات على الرقم ده"}
    for o in found:
        o["status_ar"] = STATUS_AR.get(o["status"], o["status"])
    return {"orders": found}


# ---------- تعريف الأدوات لـ Claude ----------
def _schema(props, required):
    return {"type": "object", "properties": props, "required": required, "additionalProperties": False}


TOOLS = [
    {
        "name": "check_availability",
        "description": "يرجع المواعيد الفاضية في يوم معين. استخدمها قبل اقتراح أو حجز أي موعد.",
        "input_schema": _schema({"date": {"type": "string", "description": "YYYY-MM-DD"}}, ["date"]),
        "strict": True,
    },
    {
        "name": "book_appointment",
        "description": "يحجز موعد مؤكد. لا تستخدمها إلا بعد ما العميل يأكد الاسم والجوال والخدمة واليوم والساعة.",
        "input_schema": _schema(
            {
                "name": {"type": "string"},
                "phone": {"type": "string"},
                "service_id": {"type": "string", "description": "id الخدمة من قائمة الخدمات"},
                "date": {"type": "string", "description": "YYYY-MM-DD"},
                "time": {"type": "string", "description": "HH:MM بنظام 24 ساعة"},
            },
            ["name", "phone", "service_id", "date", "time"],
        ),
        "strict": True,
    },
    {
        "name": "find_appointments",
        "description": "يعرض مواعيد العميل المؤكدة برقم جواله.",
        "input_schema": _schema({"phone": {"type": "string"}}, ["phone"]),
        "strict": True,
    },
    {
        "name": "cancel_appointment",
        "description": "يلغي موعد. يحتاج رقم الموعد ورقم الجوال المسجل. أكد مع العميل قبل الإلغاء.",
        "input_schema": _schema({"appointment_id": {"type": "string"}, "phone": {"type": "string"}}, ["appointment_id", "phone"]),
        "strict": True,
    },
    {
        "name": "track_order",
        "description": "يتابع حالة طلبات العميل (تقارير، أجهزة...) برقم الجوال، ورقم الطلب اختياري.",
        "input_schema": _schema({"phone": {"type": "string"}, "order_id": {"type": ["string", "null"]}}, ["phone", "order_id"]),
        "strict": True,
    },
]


def run_tool(name, args):
    try:
        if name == "check_availability":
            return check_availability(args["date"])
        if name == "book_appointment":
            return book_appointment(args["name"], args["phone"], args["service_id"], args["date"], args["time"])
        if name == "find_appointments":
            return find_appointments(args["phone"])
        if name == "cancel_appointment":
            return cancel_appointment(args["appointment_id"], args["phone"])
        if name == "track_order":
            return track_order(args["phone"], args.get("order_id"))
        return {"error": f"أداة غير معروفة: {name}"}
    except (KeyError, TypeError) as e:
        return {"error": f"مدخلات ناقصة: {e}"}
