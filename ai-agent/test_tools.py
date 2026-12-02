"""اختبارات للأدوات (بدون Claude). شغّل: python test_tools.py"""
import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import tools

tmp = Path(tempfile.mkdtemp())
shutil.copytree(tools.DATA, tmp, dirs_exist_ok=True)
tools.DATA = tmp
(tmp / "appointments.json").write_text("[]", encoding="utf-8")

NOW = datetime(2026, 12, 6, 12, 0)  # الأحد ظهراً
SUN, FRI = "2026-12-06", "2026-12-04"

a = tools.check_availability(SUN, NOW)
assert a["available"][0] == "16:00" and a["available"][-1] == "20:30", a
assert tools.check_availability("2026-12-11", NOW)["available"] == []  # جمعة
assert tools.check_availability("2020-01-01", NOW)["available"] == []  # ماضي
assert "error" in tools.check_availability("بكرة", NOW)

b = tools.book_appointment("سارة", "0501234567", "echo", SUN, "17:00", NOW)
assert b["ok"] and b["appointment"]["price"] == 450, b
assert "17:00" not in tools.check_availability(SUN, NOW)["available"]
assert "error" in tools.book_appointment("علي", "0509999999", "echo", SUN, "17:00", NOW)  # محجوز
assert "error" in tools.book_appointment("علي", "0509999999", "xray", SUN, "18:00", NOW)  # خدمة غلط

apid = b["appointment"]["id"]
assert len(tools.find_appointments("+966501234567")["appointments"]) == 1
assert "error" in tools.cancel_appointment(apid, "0500000001")
assert tools.cancel_appointment(apid, "0501234567")["ok"]
assert "17:00" in tools.check_availability(SUN, NOW)["available"]

o = tools.track_order("0553334444")
assert o["orders"][0]["status_ar"] == "قيد التنفيذ"
assert tools.track_order("0500000009")["orders"] == []
assert "error" in tools.run_tool("book_appointment", {"name": "x"})
json.dumps(tools.TOOLS)
print("كل الاختبارات نجحت ✅")
