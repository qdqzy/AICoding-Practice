"""Verify change 2 (add-ticket-workflow): status transitions.

Runs against a live backend on http://localhost:8000.
"""

import json
import os
import urllib.request
import urllib.error

BASE = "http://localhost:8000/api/tickets"

results = []


def record(label, ok, detail=""):
    results.append(ok)
    mark = "PASS" if ok else "FAIL"
    suffix = f"  -> {detail}" if detail else ""
    print(f"  {mark}  {label}{suffix}")


def request(method, path, body=None):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            detail = json.loads(raw)
        except Exception:
            detail = raw
        return e.code, detail


def make_ticket(title):
    status, ticket = request(
        "POST",
        "",
        {
            "title": title,
            "description": "Verify workflow",
            "priority": "medium",
            "assignee": "Alex",
        },
    )
    assert status == 201, f"create failed: {status} {ticket}"
    return ticket


def change_status(code, target):
    return request("POST", f"/{code}/status", {"status": target})


def get_ticket(code):
    return request("GET", f"/{code}")


print("== Clean slate ==")
# Delete all existing tickets for predictable seed.
status, listing = request("GET", "")
if listing and isinstance(listing, list):
    for t in listing:
        request("DELETE", f"/{t['code']}")

if os.environ.get("ALLOW_DESTRUCTIVE") != "1":
    print("Refusing to run: this script DELETES EVERY TICKET in the target database.")
    print("Start the backend against a throwaway database first, then allow it:")
    print('  $env:TICKET_DB="$env:TEMP\\ticket-test.db"')
    print('  $env:ALLOW_DESTRUCTIVE="1"')
    raise SystemExit(2)

print("== Legal transitions ==")
t = make_ticket("Legal path")
status, _ = change_status(t["code"], "in-progress")
record("open -> in-progress (200)", status == 200, f"status={status}")
status, _ = change_status(t["code"], "resolved")
record("in-progress -> resolved (200)", status == 200, f"status={status}")
status, _ = change_status(t["code"], "closed")
record("resolved -> closed (200)", status == 200, f"status={status}")

print("\n== Closed is terminal ==")
status, _ = change_status(t["code"], "in-progress")
record("closed -> in-progress rejected (400)", status == 400, f"status={status}")
status, _ = change_status(t["code"], "open")
record("closed -> open rejected (400)", status == 400, f"status={status}")

print("\n== Illegal transitions ==")
t2 = make_ticket("Illegal path")
status, _ = change_status(t2["code"], "resolved")
record("open -> resolved rejected (400)", status == 400, f"status={status}")
status, _ = change_status(t2["code"], "closed")
record("open -> closed rejected (400)", status == 400, f"status={status}")
status, _ = change_status(t2["code"], "open")
record("open -> open rejected (400)", status == 400, f"status={status}")
status, got = get_ticket(t2["code"])
record("ticket still open after illegal attempts", got and got["status"] == "open", str(got))

status, _ = change_status(t2["code"], "in-progress")
status, _ = change_status(t2["code"], "closed")
record("in-progress -> closed rejected (400)", status == 400, f"status={status}")

print("\n== Reopen ==")
t3 = make_ticket("Reopen path")
change_status(t3["code"], "in-progress")
change_status(t3["code"], "resolved")
status, got = change_status(t3["code"], "in-progress")
record("resolved -> in-progress (reopen) succeeds", status == 200 and got and got["status"] == "in-progress", str(got))

print("\n== Status change preserves other fields ==")
t4 = make_ticket("Preserve fields")
original = dict(t4)
change_status(t4["code"], "in-progress")
status, got = get_ticket(t4["code"])
record("code unchanged", got and got["code"] == original["code"])
record("title unchanged", got and got["title"] == original["title"])
record("description unchanged", got and got["description"] == original["description"])
record("priority unchanged", got and got["priority"] == original["priority"])
record("assignee unchanged", got and got["assignee"] == original["assignee"])
record("updated_at changed", got and got["updated_at"] != original["updated_at"])

print("\n== Unknown code ==")
status, _ = change_status("TKT-9999", "in-progress")
record("unknown code -> 404", status == 404, f"status={status}")

passed = sum(results)
failed = len(results) - passed
print(f"\nResult: PASS={passed} FAIL={failed}")
raise SystemExit(1 if failed else 0)
