"""Verify change 1 (add-ticket-core): CRUD + code + validation.

Runs against a live backend on http://localhost:8000. Uses only the standard
library so it needs no extra dependencies.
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


VALID = {
    "title": "Restart core router",
    "description": "Router in rack 3 stopped responding after the change window.",
    "priority": "high",
    "assignee": "Alex",
}

if os.environ.get("ALLOW_DESTRUCTIVE") != "1":
    print("Refusing to run: this script DELETES EVERY TICKET in the target database.")
    print("Start the backend against a throwaway database first, then allow it:")
    print('  $env:TICKET_DB="$env:TEMP\\ticket-test.db"')
    print('  $env:ALLOW_DESTRUCTIVE="1"')
    raise SystemExit(2)

print("== Clean slate ==")
# Delete all existing tickets so seed data is predictable.
status, listing = request("GET", "")
if listing and isinstance(listing, list):
    for t in listing:
        request("DELETE", f"/{t['code']}")

print("== 1. Create ==")
status, t1 = request("POST", "", VALID)
record("create returns 201", status == 201, f"status={status}")
c1 = t1 and t1.get("code")
seq1 = int(c1[4:]) if c1 else 0
record("first code starts with TKT-", bool(c1 and c1.startswith("TKT-")), str(t1))
record("new ticket status is open", t1 and t1.get("status") == "open")
record("timestamps present", bool(t1 and t1.get("created_at") and t1.get("updated_at")))

status, t2 = request("POST", "", {**VALID, "title": "Second ticket"})
c2 = t2 and t2.get("code")
record("second code is sequential", bool(c2) and int(c2[4:]) == seq1 + 1, str(t2))

status, t3 = request("POST", "", {**VALID, "title": "Third ticket", "priority": None})
c3 = t3 and t3.get("code")
record("missing priority defaults to medium", t3 and t3.get("priority") == "medium", str(t3))

print("\n== 2. List ==")
status, listing = request("GET", "")
record("list returns 3 tickets", status == 200 and len(listing) == 3, f"len={len(listing) if listing else '?'}")
record(f"newest first ({c3} before {c1})", listing and listing[0].get("code") == c3 and listing[-1].get("code") == c1, str(listing[0] if listing else None) if listing else "")

print("\n== 3. Get by code ==")
status, got = request("GET", f"/{c1}")
record(f"get {c1} returns 200", status == 200 and got and got.get("title") == "Restart core router")
status, _ = request("GET", "/TKT-9999")
record("get unknown returns 404", status == 404, f"status={status}")
status, _ = request("GET", "/TKT-1")
record("malformed code returns 404", status == 404, f"status={status}")

print("\n== 4. Update ==")
status, updated = request("PUT", f"/{c1}", {**VALID, "title": "Restart core router (done)"})
record(f"update {c1} returns 200 with new title", status == 200 and updated and updated.get("title") == "Restart core router (done)")
record(f"update keeps code {c1}", updated and updated.get("code") == c1)
record("update keeps status open", updated and updated.get("status") == "open")
status, _ = request("PUT", "/TKT-9999", VALID)
record("update unknown returns 404", status == 404, f"status={status}")

print("\n== 5. Delete ==")
status, _ = request("DELETE", f"/{c2}")
record(f"delete {c2} returns 204", status == 204, f"status={status}")
status, _ = request("GET", f"/{c2}")
record(f"deleted ticket gone (404)", status == 404, f"status={status}")
status, listing = request("GET", "")
record("list now has 2 tickets", len(listing) == 2, f"len={len(listing)}")

print("\n== 6. Deleted code not reused ==")
status, t4 = request("POST", "", {**VALID, "title": "After delete"})
c4 = t4 and t4.get("code")
record(f"next code is not {c2} (deleted code not reused)", c4 != c2, f"got {c4}, deleted was {c2}")

print("\n== 7. Validation ==")
status, _ = request("POST", "", {**VALID, "title": ""})
record("empty title -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "title": "x" * 101})
record("title 101 chars -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "description": ""})
record("empty description -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "description": "x" * 501})
record("description 501 chars -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "priority": "urgent"})
record("invalid priority -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "assignee": "Stranger"})
record("invalid assignee -> 400", status == 400, f"status={status}")
status, _ = request("POST", "", {**VALID, "assignee": ""})
record("empty assignee -> 400", status == 400, f"status={status}")

passed = sum(results)
failed = len(results) - passed
print(f"\nResult: PASS={passed} FAIL={failed}")
raise SystemExit(1 if failed else 0)
