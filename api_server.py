"""Web interface for the Hospital Queue System. Run:  py api_server.py

Keep hospital_queue.py and index.html in the same folder. No installs needed."""
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import hospital_queue as hq          # all data structures and algorithms live here

HERE = os.path.dirname(os.path.abspath(__file__))
hospital = hq.load()
lock = threading.Lock()              # one request changes the data at a time


def info(p):
    return {"pid": p.pid, "name": p.name, "age": p.age, "severity": p.severity,
            "problem": p.problem, "token": p.token, "waiting": p.waiting,
            "history": list(p.history)}


def state():
    return {"waiting": [info(p) for p in hospital.waiting_list()],
            "patients": [info(p) for p in hospital.all_patients()],
            "places": hospital.map.places, "canUndo": hospital.undo_stack.size > 0}


def number(value, low, high, label):
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a whole number.")
    if not low <= n <= high:
        raise ValueError(f"{label} must be from {low} to {high}.")
    return n


def text(value, label):
    value = str(value or "").strip()
    if not value:
        raise ValueError(f"{label} cannot be empty.")
    return value


def act(action, d):
    """Returns (reply, data_changed)."""
    if action == "register":
        p = hospital.register(text(d.get("name"), "Name"), number(d.get("age"), 0, 120, "Age"),
                              number(d.get("severity"), 1, 3, "Severity"),
                              text(d.get("problem"), "Problem"))
        return {"message": f"Registered {p.name}: token {p.token}, go to "
                           f"{hq.DEPARTMENTS[p.severity]}."}, True
    if action == "serve":
        p = hospital.serve()
        if p is None:
            raise ValueError("No one is waiting.")
        return {"message": f"Now treating {p.name}.", "served": info(p)}, True
    if action == "revisit":
        p = hospital.revisit(number(d.get("pid"), 1, 10**9, "ID"),
                             number(d.get("severity"), 1, 3, "Severity"),
                             text(d.get("problem"), "Problem"))
        if p is None:
            raise ValueError("Patient not found, or already waiting.")
        return {"message": f"{p.name} is back in the queue with token {p.token}."}, True
    if action == "undo":
        return {"message": hospital.undo()}, True
    if action == "find":
        query = str(d.get("query") or "").strip().lower()
        age = number(d.get("age") or 0, 0, 120, "Minimum age")
        found = hospital.patients_aged_at_least(age) if age else hospital.all_patients()
        if query.isdigit():                              # hash table lookup by ID
            p = hospital.records.get(int(query))
            found = [p] if p and p.age >= age else []
        elif query:
            found = [p for p in found if p.name.lower().startswith(query)]
        return {"found": [info(p) for p in found]}, False
    if action == "route":
        if d.get("to") not in hospital.map.places:
            raise ValueError("Choose a department.")
        path, metres = hospital.map.shortest_path("Reception", d["to"])
        return {"path": path, "metres": metres}, False
    raise ValueError("Unknown action.")


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, code=200, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            with open(os.path.join(HERE, "index.html"), "rb") as f:
                self.reply(f.read(), kind="text/html")
        elif self.path == "/api/state":
            with lock:
                self.reply(state())
        else:
            self.reply({"error": "Not found."}, 404)

    def do_POST(self):
        # Requiring JSON stops other websites from silently sending actions here
        if self.headers.get("Content-Type") != "application/json":
            return self.reply({"error": "JSON only."}, 415)
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            with lock:
                result, changed = act(self.path.removeprefix("/api/"), d)
                if changed:
                    try:
                        hq.save(hospital)
                    except OSError:
                        result["message"] += " Warning: could not save to file."
                result["state"] = state()
            self.reply(result)
        except ValueError as error:
            self.reply({"error": str(error)}, 400)

    def log_message(self, *args):
        pass                                             # keep the terminal quiet


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Open http://127.0.0.1:8000  (press Ctrl+C to stop)")
    webbrowser.open("http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
