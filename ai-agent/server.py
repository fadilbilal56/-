"""سيرفر بسيط: صفحة شات + API. شغّله بـ: python server.py ثم افتح http://localhost:8000"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import anthropic

import agent
import tools

STATIC = Path(__file__).parent / "static"
SESSIONS: dict[str, list] = {}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/state":
            return self._send(200, {
                "business": tools.business(),
                "appointments": tools._load("appointments.json"),
                "orders": tools._load("orders.json"),
            })
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/chat":
            return self._send(404, {"error": "not found"})
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except json.JSONDecodeError:
            return self._send(400, {"error": "bad json"})
        sid, msg = str(body.get("session_id", "default")), str(body.get("message", "")).strip()
        if not msg:
            return self._send(400, {"error": "empty message"})
        history = SESSIONS.setdefault(sid, [])
        checkpoint = len(history)
        history.append({"role": "user", "content": msg})
        try:
            reply, used = agent.chat(history)
        except (anthropic.AuthenticationError, TypeError):  # TypeError = مفيش مفتاح خالص
            del history[checkpoint:]
            return self._send(500, {"error": "مفتاح ANTHROPIC_API_KEY غير صحيح أو غير موجود"})
        except anthropic.RateLimitError:
            del history[checkpoint:]
            return self._send(429, {"error": "ضغط على الخدمة، جرب بعد ثواني"})
        except (anthropic.APIStatusError, anthropic.APIConnectionError) as e:
            del history[checkpoint:]
            return self._send(502, {"error": f"خطأ في الاتصال بـ Claude: {e}"})
        self._send(200, {"reply": reply, "tools": used})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"الوكيل شغال على http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
