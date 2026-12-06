"""Verify change 3 (add-ticket-query): filtering and search.

Runs against a live backend on http://localhost:8000.
"""

import json
import os
import urllib.request
import urllib.error
import urllib.parse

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


def make_ticket(title, priority="medium", description="Seed data"):
    status, ticket = request(
        "POST", "", {"title": title, "description": description, "priority": priority, "assignee": "Alex"}
    )
    assert status == 201, f"create failed: {status} {ticket}"
    return ticket


def get_list(params=None):
    qs = urllib.parse.urlencode(params) if params else ""
    return request("GET", ("?" + qs) if qs else "")


def codes(tickets):
    return {t["code"] for t in tickets}


if os.environ.get("ALLOW_DESTRUCTIVE") != "1":
    print("Refusing to run: this script DELETES EVERY TICKET in the target database.")
    print("Start the backend against a throwaway database first, then allow it:")
    print('  $env:TICKET_DB="$env:TEMP\\ticket-test.db"')
    print('  $env:ALLOW_DESTRUCTIVE="1"')
    raise SystemExit(2)

print("== Clean slate ==")
# Delete all existing tickets so this script's seed expectations are reliable.
status, listing = request("GET", "")
if listing and isinstance(listing, list):
    for t in listing:
        request("DELETE", f"/{t['code']}")

print("== Seed ==")
t1 = make_ticket("Restart Core Router", "high", "Core router hung")
t2 = make_ticket("Check firewall", "low", "Review firewall rules")
t3 = make_ticket("Backup config", "medium", "router configuration backup")
request("POST", f"/{t3['code']}/status", {"status": "in-progress"})  # t3 -> in-progress

print("\n== Filter by status ==")
status, listing = get_list({"status": "open"})
record("status=open returns only open", codes(listing) == {t1["code"], t2["code"]}, str(codes(listing)))
status, listing = get_list({"status": "in-progress"})
record("status=in-progress returns only in-progress", codes(listing) == {t3["code"]}, str(codes(listing)))

print("\n== Invalid status ignored ==")
status, listing = get_list({"status": "bogus"})
record("invalid status ignored (returns all)", len(listing) == 3, f"len={len(listing)}")

print("\n== Filter by priority ==")
status, listing = get_list({"priority": "high"})
record("priority=high returns only high", codes(listing) == {t1["code"]}, str(codes(listing)))
status, listing = get_list({"priority": "bogus"})
record("invalid priority ignored", len(listing) == 3, f"len={len(listing)}")

print("\n== Keyword search ==")
status, listing = get_list({"q": "router"})
record("q=router matches title and description", codes(listing) == {t1["code"], t3["code"]}, str(codes(listing)))
status, listing = get_list({"q": "ROUTER"})
record("search is case-insensitive", codes(listing) == {t1["code"], t3["code"]}, str(codes(listing)))
status, listing = get_list({"q": "firewall"})
record("q=firewall matches title", codes(listing) == {t2["code"]}, str(codes(listing)))
status, listing = get_list({"q": ""})
record("empty q matches everything", len(listing) == 3, f"len={len(listing)}")

print("\n== Combined filters ==")
status, listing = get_list({"status": "open", "priority": "high", "q": "router"})
record("status+priority+q combine (AND)", codes(listing) == {t1["code"]}, str(codes(listing)))
status, listing = get_list({"status": "open", "priority": "low"})
record("status+priority combine", codes(listing) == {t2["code"]}, str(codes(listing)))
status, listing = get_list({"status": "closed", "q": "router"})
record("combined with no match returns empty", listing == [], str(listing))

passed = sum(results)
failed = len(results) - passed
print(f"\nResult: PASS={passed} FAIL={failed}")
raise SystemExit(1 if failed else 0)
