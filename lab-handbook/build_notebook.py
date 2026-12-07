"""Build the AI Coding lab handbook notebook.

The handbook teaches SDD (OpenSpec) and grill-me on top of the ticket
management system. Run this script to regenerate the notebook.

The cell bodies below mirror AI_Coding_Lab_Handbook.ipynb; edit this file
first when changing the handbook content, then run it.
"""
import json
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent / "AI_Coding_Lab_Handbook.ipynb"

cells: list[dict] = []


def _emit(cell_type: str, text: str) -> None:
    # nbformat 4.5 requires a unique id per cell; generate one so the file
    # validates cleanly on current and future Jupyter versions.
    cells.append({
        "cell_type": cell_type,
        "id": uuid.uuid4().hex[:8],
        "metadata": {},
        "source": text.splitlines(keepends=True),
    })


def md(text: str) -> None:
    _emit("markdown", text)


def code(text: str) -> None:
    _emit("code", text)
    cells[-1]["execution_count"] = None
    cells[-1]["outputs"] = []


# ---------------------------------------------------------------------------
# Cells
# ---------------------------------------------------------------------------

md(r"""# AI Coding Lab Handbook — SDD & Grill-Me on a Ticket System

**Duration:** 3 hours  
**Format:** hands-on lab. Every chapter ends with something you ran and saw.  
**Prototype:** a ticket management system (Vite + React + TypeScript, FastAPI, SQLite).

## What you will be able to do afterwards

1. Install an AI coding agent and give it two extra skills: **OpenSpec** (spec-driven development) and **grill-me** (a relentless design interview).
2. Take an existing code base you have never seen, and get it running with the agent's help.
3. Add a feature the **spec-driven** way: explore → propose → apply → archive.
4. Add a feature the **interview-driven** way: let the agent grill you until the design has no silent assumptions.
5. Keep a log of what went wrong, and turn each item into a better prompt.

## How the lab is organised

| Chapter | Topic | Time budget |
|---|---|---|
| 1 | Environment setup & skill installation | 20 min |
| 2 | Get the ticket system and run it | 20 min |
| 3.1 | Calling a skill in your agent | 10 min |
| 3.2 | The OpenSpec workflow, step by step | 20 min |
| 3.3 | OpenSpec in practice: reopen a closed ticket | 40 min |
| 3.4 | grill-me in practice: connect two tickets by interview | 40 min |
| 4 | Extension work: export and dashboard charts | 15 min |
| 5 | Extension: combine both paradigms | 15 min + demo |

## Three ideas to hold onto for the whole lab

**Idea 1 — Vibe coding vs. spec-driven coding.**  
*Vibe coding* is "describe, generate, hope". It works for a throwaway script and falls apart on a system that has to keep working. *Spec-driven development* (SDD) writes down **what the system must do** before writing **how it does it**, and keeps that document true as the code changes.

**Idea 2 — Two different jobs.**  
OpenSpec answers *"what are we building, and did we build it?"*  
grill-me answers *"have we actually thought this through?"*  
They are complementary; chapter 5 has you use them together.

**Idea 3 — The agent is a very fast junior engineer.**  
It never gets tired, but it will confidently guess when it lacks facts. Your job in this lab is to learn where to **feed it facts**, where to **make the decisions**, and where to **verify** its work.
""")

md(r"""## 0. Meet the prototype: the ticket system

You will spend three hours inside this application, so take two minutes to understand its shape.

```
ticket-system/
├── backend/                 FastAPI + SQLite (Python standard library, no ORM)
│   └── app/
│       ├── db.py            schema, seed data, lightweight migrations
│       └── main.py          the HTTP API: tickets, status changes, people
├── frontend/                Vite + React + TypeScript
│   └── src/
│       ├── App.tsx          the screens: Dashboard, Tickets, Create, People
│       ├── api.ts           every call to the backend, in one place
│       ├── types.ts         the Ticket shape and the status machine
│       └── components/      TicketForm, DateField, ComboBox, ColorSelect, Toast
└── openspec/                ← this is what chapter 3 is about
    ├── specs/               how the system behaves TODAY (the source of truth)
    └── changes/             one folder per planned change
        └── archive/         changes that have been built and merged
```

### The status machine

A ticket moves through four states and only along these arrows:

```
open ──Start──▶ in-progress ──Resolve──▶ resolved ──Close──▶ closed
                   ▲                  │
                   └────Reopen────────┘
```

Anything else (`open → closed`, or any move out of `closed`) is rejected by the backend with an error. This is a *rule*, and in chapter 3 you will see exactly where that rule is written down — both in the spec and in the code.

### What the system already does

- Create, edit and delete tickets.
- Move tickets through the status machine (illegal moves are refused).
- Filter by status, priority and assignee; search by keyword; sort urgent-first.
- Each ticket has a **closure deadline**; overdue and due-soon tickets are highlighted.
- A history timeline records every status change.
- A dashboard shows counts and the tickets that need attention.

### What it does *not* do (yet)

- A **closed** ticket cannot be reopened — once the status reaches `closed`, it is a dead end. ← you will change that in chapter 3.3.
- It has no **comments / collaboration** on a ticket. ← a candidate feature for chapter 5.

The next cell prints the API surface so you can see the backend's contract for yourself.
""")

code(r"""# Explore the backend's API surface without starting it.
# We import the FastAPI app object and list every route it declares.
# (The database is NOT touched by importing the module.)
from pathlib import Path

import sys
from pathlib import Path

backend_dir = Path("../ticket-system/backend").resolve()
sys.path.insert(0, str(backend_dir))

from app.main import app  # noqa: E402

for route in app.routes:
    methods = ",".join(sorted(getattr(route, "methods", []) or []))
    path = getattr(route, "path", "")
    if methods and path.startswith("/api"):
        print(f"{methods:7s} {path}")""")

md(r"""**What you should see.** Fourteen API routes: `GET/POST /api/tickets`, `GET/PUT/DELETE /api/tickets/{code}`, `POST /api/tickets/{code}/status`, `GET /api/tickets/{code}/history`, `GET /api/stats`, and `GET/POST /api/assignees`, `DELETE /api/assignees/{name}`, `GET/POST /api/reporters`, `DELETE /api/reporters/{name}`.

**Why this matters.** A REST API is a *contract*. The frontend may only call what is listed here, and each call has a defined shape. When you change the status machine in chapter 3.3, the route list stays the same — but the set of legal transitions widens, and in SDD you write that change down *before* the code.
""")

md(r"""---

# Chapter 1 — Environment setup and skill installation

**Goal:** by the end of this chapter your agent can run two commands it could not run before: `/opsx:propose` (from OpenSpec) and `/grill-me`.

## 1.1 Prerequisites

The lab needs these tools. You do not have to check them by hand — the agent will do it in the next step.

| Tool | Version |
|---|---|
| Node.js | 20 or newer |
| npm | comes with Node |
| Python | 3.10 or newer |
| Git | any recent |
| An AI coding agent | Codex CLI, Claude Code, Cursor, DeepSeek Harness, … |""")

md(r"""## 1.2 Open the lab folder in your agent

The agent needs to see **both** the notebook and the project, so open the **lab root folder** — the one that contains `lab-handbook/` and `ticket-system/` — as the working folder in your agent. Do not open `ticket-system/` on its own.

| Agent | How to open it |
|---|---|
| Claude desktop app | Open the folder picker and choose `AI Coding 4 IOH`; use *Add folder* if your version supports several folders |
| Codex | click "Project" and then "add a folder from this computer", choose `AI Coding 4 IOH` |
| Cursor / VS Code | File → Open Folder → `AI Coding 4 IOH` |
| DeepSeek Harness | Choose `AI Coding 4 IOH` as the working folder |
| Any other agent | Open `AI Coding 4 IOH` as the workspace |

In this workspace:

- the handbook is `lab-handbook/AI_Coding_Lab_Handbook.ipynb`;
- the project is `ticket-system/`. When a prompt mentions project files (`backend/...`, `frontend/...`, `openspec/...`), it means the path inside `ticket-system/`, and project commands (`npm`, `openspec`, `uvicorn`) are run from that folder;
- the OpenSpec skills live in `ticket-system/.agents/skills/`. If your agent only loads skills from the folder that is open, add `ticket-system/` as an additional folder so `/opsx` appears.""")

md(r"""## 1.3 Configure the environment with the agent

With the lab folder open (see 1.2), paste this prompt and read its report:""")

code(r"""Check my development environment for this lab. Verify that Node.js (20 or newer),
npm, Python (3.10 or newer) and Git are installed, and print the version of each.
If something is missing or too old, install it with the appropriate package manager
(or tell me the exact command to install it) and verify again.
Do not modify any project files.""")

md(r"""The agent reports what it found and fixes what is missing. If it asks before installing anything, confirm — installing the prerequisites is exactly what this step is for.

## 1.4 Install the skills with the agent

The two skills are also installed by talking to the agent. Give it one prompt at a time and read the output. Install them **globally**, so you can invoke them from any project with `/`, `$`, or `@`.

**OpenSpec** — the CLI plus global skills for your agent:""")

code(r"""Install OpenSpec globally for this AI coding agent (the project root is `ticket-system/`):
1. Run `npm install -g @fission-ai/openspec`.
2. Run `openspec init --scope global --tools claude,codex` inside `ticket-system/`
   so the OpenSpec skills are written to this agent's global skills directory.
   Replace `claude,codex` with your agent's tool names, or use `--tools all`.
3. If OpenSpec reports that the project is already initialized, run
   `openspec update`, then copy `ticket-system/.agents/skills/openspec*` into the
   global skills directory (for example `~/.claude/skills/` or `~/.codex/skills/`).
Report which global directory contains the skills.""")

md(r"""**What success looks like.** After the OpenSpec steps, type `/open` (Claude Code), `$open` (older Codex), or `@open` (current Codex) — the OpenSpec skills appear in the menu:

![OpenSpec skills in the skill menu](images/openspec-installed-menu.png)

![OpenSpec skill list with descriptions](images/openspec-skills-popup.png)""")

md(r"""**grill-me** — from Matt Pocock's public skill collection:""")

code(r"""Install the grill-me skill: run `npx skills@latest add mattpocock/skills`.
When the installer asks, choose this agent and select the `grill-me` and `grilling` skills.""")

md(r"""**What success looks like.** Type `/grill` (Claude Code) or `@grill` (current Codex) in your agent — both `grill-me` and `grilling` are available:

![grill-me and grilling in the skill menu](images/grill-me-skills-popup.png)""")

md(r"""**Codex `@` menu.** Current Codex versions invoke skills with `@` rather than `/` or `$`. Typing `@grill` lists both skills:

![Codex skill menu opened with @grill](images/codex-at-skill-menu.png)""")

md(r"""This copies `grill-me` and `grilling` into your agent's global skills directory (for example `~/.claude/skills/` or `~/.codex/skills/`). The OpenSpec skills are installed globally too, so they are available from any project. The project also keeps its own copy under `ticket-system/.agents/skills/`, so the same workflow is versioned with the code.

## 1.5 Verification

With the lab folder open, type `/` (Claude Code), `$` (older Codex), or `@` (current Codex) in your agent — the available skills are pulled up automatically. You should see:

- `/opsx:propose` — the OpenSpec propose step
- `/grill-me` — the design-interview skill

> 📸 **Screenshot checkpoint 1** — capture the skill menu in your agent showing both skills, and paste it into your lab report.

Typing `$g` in older Codex, or `@grill` in current Codex, lists the installed `Grill Me` / `Grilling` skills alongside the OpenSpec commands:

![Installed skills in the agent menu](images/grill-me-installed-menu.png)
""")

md(r"""---

# Chapter 2 — Get the ticket system and run it

**Goal:** the application running in your browser, started *with the agent's help*, and you understand what each piece does.

## 2.1 Obtain the project

Copy the `ticket-system` folder your instructor hands out into your working directory. (If you receive a Git URL instead: `git clone <url>`.) Confirm the structure:""")

code(r"""from pathlib import Path
from pathlib import Path
root = Path("../ticket-system")
for p in sorted(root.rglob("*")):
    if any(part in {"node_modules", "dist", "__pycache__", ".git"} for part in p.parts):
        continue
    depth = len(p.relative_to(root).parts) - 1
    if depth <= 2:
        print("  " * depth + p.name + ("/" if p.is_dir() else ""))""")

md(r"""## 2.2 Two processes, one system

The application is **two programs that talk over HTTP**:

```
browser ──HTTP──▶ frontend (Vite dev server, port 5173)
                        │  /api/* is proxied
                        ▼
                   backend (FastAPI + uvicorn, port 8000) ──▶ ticket-system/backend/ticket.db (SQLite)
```

- The **frontend** serves the React app and forwards any `/api/...` request to the backend (this is configured in `frontend/vite.config.ts`).
- The **backend** owns the database. Nothing else touches `ticket.db`.

Both must be running at the same time, each in its own terminal.

## 2.3 Let the agent do the setup — the right way

This is your first exercise in **directing an agent**. A poor prompt is *"run the project"*. A good prompt gives the agent **facts**, a **goal**, and a **verification step**. Paste this into your agent:""")

code(r"""Read `frontend/README.md` and the backend files in `backend/` inside the
`ticket-system/` project, start the backend on port
8000 and  start the frontend on port 5173.""")

md(r"""The agent will read the files and come back with something like this:""")

code(r"""# Backend                                  | Frontend (second terminal)
# -----------------------------------------|-------------------------------------------
cd ticket-system/backend                   # cd ticket-system/frontend
python -m pip install -r requirements.txt  # npm install
python -m uvicorn app.main:app --port 8000 # npm run dev""")

md(r"""Now ask the agent to **start them for you**, but protect your data first:""")

code(r"""Start the backend and the frontend as background processes.
Then verify both are up: GET http://localhost:8000/api/stats must return JSON,
and http://localhost:5173/ must return 200.
Do NOT delete or modify `ticket-system/backend/ticket.db`.""")

md(r"""> 🛡️ **Why the last line matters.**  
> Agents love a "clean state". An agent asked to "reset the app" may delete the database file. In the real project behind this lab, that exact thing happened: every verification run wiped the tickets. The fix was twofold — tell the agent explicitly not to touch data, and (in the backend) give tests a separate throwaway database via the `TICKET_DB` environment variable. You will see that variable in `backend/app/db.py`.

## 2.4 Understand what just started

Open <http://localhost:5173>. You should see the **Tickets** screen with a few tickets. Open <http://localhost:8000/docs> — FastAPI auto-generates an interactive page for every route.

You do not need to read the code yourself — ask your agent to explain how the running system fits together:""")

code(r"""Explain the running ticket system to me in plain language, using the code base
in `ticket-system/`. Cover:
1. How a ticket moves between statuses, and where that rule is written.
2. How the database is created, and how an existing database is upgraded when
   a column is added.
3. How the frontend calls the backend — which file is the single entry point.
4. Which rule exists in more than one place.
Keep it under 300 words, name the files, quote the key lines, and change nothing.""")

md(r"""The agent reads the files and answers. Check two claims yourself when it is done:

- the status rule exists **twice** — `backend/app/main.py` (Python) and `frontend/src/types.ts` (TypeScript). That is a deliberate trade-off: the UI stays fast, but every rule change must be made in two places *and* in the spec. Chapter 3 shows how SDD makes that hard to forget.
- `backend/app/db.py` reads the `TICKET_DB` environment variable — the safety valve introduced after the incident in 2.3.

If the answer sounds generic, push back: *"quote the exact lines you found."* Facts first, then conclusions — the same habit as 2.3.

## 2.5 Verify by calling the API yourself

Before you change anything, prove the contract works end to end — straight from Python:""")

code(r"""import urllib.request, urllib.error
import json, urllib.request

def get(path):
    with urllib.request.urlopen("http://localhost:8000/api" + path, timeout=5) as r:
        return json.loads(r.read().decode())

stats = get("/stats")
print("stats:", stats)



tickets = get("/tickets")
print(f"\n{len(tickets)} ticket(s):")
for t in tickets:
    print(f"  {t['code']}  {t['status']:<12} {t['priority']:<7} due={t['due_date']}  {t['title']}")""")

md(r"""**Expected output:** a `stats` dictionary with counts per status, and a list of tickets.

**If you see `ConnectionError` / `URLError`:** the backend is not running. Go back to 2.3.  
**If `stats` works but the browser shows nothing:** the frontend is not running, or it was started before the backend — refresh the page.

> 📸 **Screenshot checkpoint 2** — the Tickets screen in the browser and the output of the cell above.""")

md(r"""---

# Chapter 3 — Add features with skills

This is the heart of the lab. You will add **two** features:

- in **3.3**, with **OpenSpec**: *reopen a closed ticket*.
- in **3.4**, with **grill-me**: connect two tickets as *related*, with the design pulled out of you in three interview rounds.

3.4 is guided so you see the whole loop once. **Chapter 5** is where you run the same loop on a feature of your choice.

Before that, 3.1 explains *how to call a skill at all*, and 3.2 walks through the OpenSpec workflow so that 3.3 is execution rather than discovery.

## 3.1 Calling a skill in your agent

A skill is invoked by **name**. The exact keystroke differs per tool, but the pattern is the same everywhere.

| Agent | How to call a skill | Example |
|---|---|---|
| Codex CLI | type `@` and pick a skill (older versions use `/` or `$`) | `@grill` |
| Claude Code | type `/` and the skill name | `/grill-me` |
| Cursor | `@agent`-style mention, or just name the skill in the prompt | `use the openspec-propose skill to …` |
| DeepSeek Harness | name the skill in your message; the agent loads it with its `skill` tool | `Use the grilling skill on this idea: …` |
| Any agent | describe it; a well-written skill description lets the agent pick it itself | *"stress-test this plan"* → the agent picks `grilling` |

Two things to notice:

1. **The skill's `description` is how the agent decides to use it.** Open the file `grill-me/SKILL.md` and look at the front matter: `description: Grill the user relentlessly about a plan…`. When your message matches that description, an agent that supports auto-invocation will load the skill *without being told its name*. Writing a good description is most of writing a good skill.
2. **A skill can chain to another skill.** `grill-me` is literally seven lines: *"Call the Skill tool with `grilling`."* It is a short alias. This is a common pattern — a memorable name in front of a longer procedure.

> 🔍 **Try it now.** Open `.agents/skills/openspec-propose/SKILL.md` in the project and skim it. You will see the exact steps the agent will follow in 3.3: read the project, choose a change name, create `proposal.md`, `design.md`, `specs/`, `tasks.md`. Nothing magical — just instructions the agent reads.

## 3.1.1 The vocabulary you need

| Term | Meaning |
|---|---|
| **spec** | a statement of *what* the system must do, written as testable requirements. Lives in `openspec/specs/<capability>/spec.md`. |
| **capability** | one area of behaviour, e.g. `ticket-query`, `ticket-workflow`. A spec folder per capability. |
| **change** | one planned piece of work: a folder under `openspec/changes/<name>/` holding `proposal.md`, `design.md`, `specs/` (the *delta*), and `tasks.md`. |
| **delta spec** | the *change* to the spec: `## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED Requirements`. |
| **archive** | when a change is built, its delta is merged into the main specs and the folder moves to `changes/archive/`. |

## 3.1.2 Reading a spec requirement

Open `openspec/specs/ticket-workflow/spec.md`. Every requirement looks like this:
""")

code(r"""from pathlib import Path
spec = Path("../ticket-system/openspec/specs/ticket-workflow/spec.md").read_text(encoding="utf-8")
# Print the first requirement block so we can look at its anatomy.
blocks = [b for b in spec.split("### Requirement:") if b.strip()]
print("### Requirement:" + blocks[1].strip()[:900])""")

md(r"""**Anatomy of a requirement**

```
### Requirement: <short name>
The system shall <behaviour>...                ← WHAT, not HOW

#### Scenario: <a concrete case>
- **WHEN** <something happens>
- **THEN** <observable result>
```

This format matters for two reasons. It is **testable** (every `THEN` is something you can check), and it is **mergeable** (a change's delta uses the same headers, so archiving can splice it into the main spec). Keep this shape in mind — you will write one in 3.3.""")

md(r"""---

## 3.2 The OpenSpec workflow, step by step

OpenSpec's own summary is one line:

> A change usually goes: **explore** (optional), **propose**, **apply**, **verify** (optional), **archive**. Archiving updates the specs and moves the change to `openspec/changes/archive/`.

Here is the same thing as a picture, with the artifact each step produces:

```
   /opsx:explore      /opsx:propose            /opsx:apply                 /opsx:archive
  (optional)              │                        │                           │
  ┌───────────┐      ┌─────▼──────────┐      ┌─────▼──────────┐       ┌───────▼────────┐
  │ think,    │      │ proposal.md    │      │ write code     │       │ merge delta    │
  │ no files  │ ───▶ │ design.md      │ ───▶ │ run tasks.md   │ ───▶  │into specs/     │
  │ written   │      │ specs/ (delta) │      │ tick tasks     │       │move to archive/│
  └───────────┘      │ tasks.md       │      └────────────────┘       └────────────────┘
                     └────────────────┘
                            │  ^                                       ▲
                            └──┘ /opsx:update-change                   │
                     (revise the plan when you learn something)   /opsx:sync
                                                                       (merge specs, keep
                                                                        the change open)
```

### What each step is for

| Step | Skill | Question it answers | What you do | What the agent does |
|---|---|---|---|---|
| **Explore** *(optional)* | `openspec-explore` | *"Is this even the right thing to build?"* | Think out loud with the agent | Asks questions, reads the code, writes **no** files |
| **Propose** | `openspec-propose` | *"What exactly are we building?"* | Review the plan | Writes `proposal.md`, `design.md`, delta `specs/`, `tasks.md` |
| **Apply** | `openspec-apply-change` | *"Build it."* | Answer questions, review diffs | Implements `tasks.md` one task at a time, ticks them off |
| **Verify** *(optional)* | `openspec-verify-change` | *"Did we build what the spec says?"* | Read the report | Checks code against the delta spec |
| **Sync** *(optional)* | `openspec-sync-specs` | *"Merge the spec now, but keep working on the change"* | — | Merges the delta into `specs/`, change stays open |
| **Archive** | `openspec-archive-change` | *"Finish it."* | Confirm | Merges the delta into `specs/`, moves the folder to `archive/` |

### The default path

```
/opsx:explore  →  /opsx:propose  →  /opsx:apply  →  /opsx:archive
 (optional)                                        (sync is optional in between)
```

**Why this order?** Each artifact constrains the next:

- The **proposal** says *why* and *what*, and — just as important — **what is out of scope**.
- The **delta spec** turns that into testable requirements. Mistakes are cheapest to fix here: it is text.
- The **design** records the technical decisions so `apply` does not have to re-invent them (or invent them differently every time).
- **tasks.md** is the bridge to code: a checklist the agent executes and ticks off. You can watch progress.

### Extended paths — when to use which skill

| Situation | Use |
|---|---|
| The idea is vague or risky; you want to think before committing to files | `openspec-explore` first |
| You want to write the plan **one artifact at a time**, reviewing each | `openspec-new-change` → `openspec-continue-change` |
| You trust the proposal and want **all artifacts at once** | `openspec-ff-change` ("fast-forward") |
| During `apply` you discover the plan is wrong | stop, `/opsx:update-change`, then resume `apply` |
| You want an independent check before archiving | `openspec-verify-change` |
| Several changes are done | `openspec-bulk-archive-change` |
| You only want the skills that match your tooling | `openspec config profile` → `openspec update` |
| You do not know where a change stands | just ask *"where are we?"* — the `openspec` skill routes you |

**Extended order (thorough):**

```
explore → propose → (update-change)* → apply → verify → sync → archive
```

**Extended order (one artifact at a time):**

```
explore → new-change → continue-change (× N) → apply → verify → archive
```

### Where the five archived changes came from

The project you are holding was built with exactly this workflow. Look at the archive:""")

code(r"""from pathlib import Path
archive = Path("../ticket-system/openspec/changes/archive")
for change in sorted(archive.iterdir()):
    if change.is_dir():
        files = sorted(p.name for p in change.rglob("*") if p.is_file() and p.name != ".openspec.yaml")
        specs = sorted(p.parent.name for p in change.rglob("spec.md"))
        print(f"{change.name}")
        print(f"    artifacts : {', '.join(files)}")
        print(f"    capabilities touched: {', '.join(specs)}")""")

md(r"""Six changes, six complete sets of artifacts. The order of the folder names is the order they were archived in — the system grew one spec-driven change at a time: core CRUD → status workflow → query → theme → dashboard and history → reopen.

**That is the whole idea.** A code base is not one big generation; it is a sequence of small, reviewed, archived changes, each of which left the specs a little more complete than before.
""")

md(r"""---

## 3.3 OpenSpec in practice: Reopen a closed ticket

**Feature:** a `closed` ticket can be reopened back to `open`, so the team can resume work on a problem that was closed too early — without creating a duplicate ticket.

**Time:** 40 minutes. You will walk the default path — `propose → apply → archive` — and see every artifact that each step produces.

### Task 1 — Propose the reopen feature

Closing a ticket used to be a one-way door: once a ticket reached `closed`, the backend rejected every further status change and the UI offered no status action. In practice some faults need follow-up after they were thought finished — the remaining issue is tied to the original problem — so the ticket has to be reopened rather than duplicated.

### Input the following prompt to your agent(Claude):
""")

code(r"""Use openspec-propose to create a change named "add-ticket-reopen".

Why: closing a ticket is currently a one-way door. When a closed ticket turns
out to need more work, the only option is a duplicate ticket, which loses the
original code, description and history.

What changes:
- ticket-workflow: `closed` -> `open` becomes the only new legal transition.
  Every other transition out of `closed` stays rejected with 400.
- ticket-workflow: a closed ticket shows a `Reopen` action in the tickets list
  and in the detail view; the action moves it to `open`.
- Every reopen writes a history entry (old `closed`, new `open`, the assignee
  at that moment, a timestamp) and updates the ticket's updated time.

Out of scope: reopening straight to `in-progress`, reopen reasons or comments,
confirmation dialogs, bulk reopen, notifications, and roles/permissions.

Design constraints: reuse the existing status endpoint and the default-deny
transition map; no schema change and no new dependencies.""")

md(r"""#### If you use Codex: type `@` and choose the OpenSpec propose skill (older Codex versions use `$openspec-propose`)""")

md(r"""![Typing the reopen request with /openspec-propose](images/reopen-propose-prompt.png)""")

md(r"""Review what the agent wrote under `openspec/changes/add-ticket-reopen/`. The delta spec for `ticket-workflow` must make `closed` → `open` legal and require a `Reopen` action for closed tickets, while every other transition out of `closed` still returns 400. Open the delta and confirm its scenarios with:
""")

md(r"""#### What the agent produces

Four artifacts appear under `openspec/changes/add-ticket-reopen/`:

```
add-ticket-reopen/
├── proposal.md     WHY, WHAT, capabilities, impact, out of scope
├── design.md       technical decisions (here: reopen target, default-deny transitions, UI source of truth)
├── specs/ticket-workflow/spec.md     the delta: ## MODIFIED (or ## REMOVED + ## ADDED) Requirements
└── tasks.md        numbered checklist the agent will execute
```

**Review before you apply.** Read `proposal.md` first — it is one screen. Check that **Out of Scope** rules out `closed` → `in-progress` and any reopen reason or comment field, and that the delta spec replaces the old closed-is-terminal rule instead of quietly leaving it in place. Here is the kind of requirement you should insist on:

```markdown
## MODIFIED Requirements

### Requirement: Legal status transitions
The system SHALL allow exactly these status transitions: `open` to `in-progress`,
`in-progress` to `resolved`, `resolved` to `closed`, `resolved` to `in-progress`
(reopen), and `closed` to `open` (reopen). Every other transition SHALL be rejected.

#### Scenario: closed to open (reopen) succeeds
- **WHEN** a ticket in `closed` status is changed to `open`
- **THEN** the ticket's status becomes `open`

#### Scenario: closed to in-progress rejected
- **WHEN** a ticket in `closed` status is changed to `in-progress`
- **THEN** the system rejects the change with 400 and the ticket stays `closed`
```
""")

md(r"""### use code to check what's inside the delta spec""")

code(r"""from pathlib import Path

changes = Path("../ticket-system/openspec/changes")
paths = sorted(changes.glob("add-ticket-reopen/specs/ticket-workflow/spec.md"))
paths += sorted(changes.glob("archive/*add-ticket-reopen*/specs/ticket-workflow/spec.md"))
spec_path = paths[0] if paths else None
print("delta spec:", spec_path)

if spec_path is None:
    print("No add-ticket-reopen delta found — check the change name in the cell above.")
else:
    spec = spec_path.read_text(encoding="utf-8")
    print(spec[:900])
    print("...")
    print("adds closed -> open:", "closed to open (reopen) succeeds" in spec)
    print("still rejects closed -> in-progress:", "closed to in-progress rejected" in spec)
    print("still rejects closed -> resolved:", "closed to resolved rejected" in spec)
    print("closed tickets get a reopen action:", "closed ticket shows reopen action" in spec)
""")

md(r"""#### The AI agent will apply the change, but before archiving the delta spec, we need to review it. Once reviewed, we can give the command of archiving for this change.""")

md(r"""**Why the second scenario matters.** It is easy to make reopen "work" by opening the floodgates — accepting every status change once a ticket is `closed`. The second scenario pins the boundary: only `closed` to `open` is legal, so `closed` to `in-progress` must still fail with 400. Without that scenario in the spec, an agent can pass the happy path and quietly break the workflow.

If anything is wrong, do not edit the files by hand yet — say *"use openspec-update-change: add a scenario for reopening an already-open ticket"* and let the agent revise all four artifacts coherently.

### Task 2 — Apply the change
""")

md(r"""![The agent reports the plan is ready and asks whether to apply it](images/reopen-plan-ready.png)""")

code(r"""Use openspec-apply-change for "add-ticket-reopen".
Implement tasks.md in order and tick each task off as you finish it.
Before writing code, show me the list of files you intend to create or modify.
Do not modify `ticket-system/backend/ticket.db`. When done, start the backend
on port 8000 and prove the reopen path with curl/Invoke-WebRequest:
  1. create a ticket and move it open -> in-progress -> resolved -> closed,
  2. verify `closed` -> `in-progress` is rejected with 400,
  3. verify `closed` -> `open` returns 200 and the ticket is `open`,
  4. verify the history now ends with a `closed` -> `open` entry.
""")

md(r"""#### What happens, and what to watch

The agent implements `tasks.md` line by line. Expect it to touch exactly these files:

| File | Change |
|---|---|
| `backend/app/main.py` | one new entry in the transition map: `"closed": {"open"}` |
| `frontend/src/types.ts` | the mirrored `TRANSITIONS` entry plus a `Reopen` label for `closed` → `open` |
| `_verify/verify_change2.py` | the old closed-terminal assertions become a reopen success case plus rejection checks |

**Watch for this:** the list and the detail view both render whatever the transition table says. If the agent special-cases `closed` inside `App.tsx` instead of extending the shared table, the two views can drift apart — one shows `Reopen`, the other does not. One table, one source of truth.
""")

code(r"""annotated_backend = '''# main.py — the same default-deny map, with one new entry.
TRANSITIONS = {
    "open": {"in-progress"},
    "in-progress": {"resolved"},
    "resolved": {"closed", "in-progress"},
    "closed": {"open"},          # <- the only new line: reopen
}

# The status endpoint is unchanged. Because only listed targets are allowed,
# closed -> in-progress and closed -> resolved still fall through to 400.
#
# The handler already writes a history row for every accepted transition,
# so the reopen is recorded without a new code path:
#   INSERT INTO ticket_history (ticket_id, old_status, new_status, assignee, changed_at)
#   VALUES (?, 'closed', 'open', ?, ?)
'''
print(annotated_backend)
""")

md(r"""**Three things worth noticing**

1. **Default-deny keeps the boundary closed.** Nothing lists `closed` → `in-progress` or `closed` → `resolved`, so those transitions still return 400. Adding reopen did not open the floodgates.
2. **The UI reads the same rule.** The frontend table mirrors the backend map, and both the list and the detail view map over it. A closed ticket therefore renders exactly one status action — `Reopen` — in both places.
3. **History is a consequence, not a feature.** The status endpoint already records a history row for every accepted transition, so the `closed` → `open` timeline entry appears without extra code. If the agent adds a bespoke reopen route, ask it why.
""")

code(r"""annotated_frontend = '''// types.ts — the same table as the backend, plus one label.
export const TRANSITIONS: Record<string, string[]> = {
  open: ['in-progress'],
  'in-progress': ['resolved'],
  resolved: ['closed', 'in-progress'],
  closed: ['open'],                  // <- reopen
}

export function actionLabel(current: string, target: string): string {
  if (current === 'open' && target === 'in-progress') return 'Start'
  if (current === 'in-progress' && target === 'resolved') return 'Resolve'
  if (current === 'resolved' && target === 'closed') return 'Close'
  if (current === 'resolved' && target === 'in-progress') return 'Reopen'
  if (current === 'closed' && target === 'open') return 'Reopen'   // <- reopen
  return target
}

// App.tsx needs no change: the list row and the detail view both map over
// TRANSITIONS[status] and call actionLabel(). A closed ticket therefore shows
// exactly one action, "Reopen", in both places.
'''
print(annotated_frontend)
""")

md(r"""### Task 3 — Verify it yourself (do not trust the agent's summary)

The agent will say *"done, all tasks ticked"*. Verify from the outside, through the contract:""")

code(r"""import json, urllib.request, urllib.error

BASE = "http://localhost:8000/api/tickets"

def call(method, path="", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read().decode()
            return r.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        return e.code, json.loads(raw) if raw else None

# A throwaway ticket, deleted again at the end of the cell.
_, t = call("POST", "", {
    "title": "Reopen verification",
    "description": "temporary ticket for the verification cell",
    "priority": "medium",
    "assignee": "Alex",
    "due_date": "2026-12-31",
})
code = t["code"]
for target in ("in-progress", "resolved", "closed"):
    call("POST", f"/{code}/status", {"status": target})
print("ticket under test:", code)

reject_status, _ = call("POST", f"/{code}/status", {"status": "in-progress"})
print("closed -> in-progress rejected:", reject_status == 400, f"(HTTP {reject_status})")

open_status, got = call("POST", f"/{code}/status", {"status": "open"})
print("closed -> open accepted:", open_status == 200 and got["status"] == "open", f"(HTTP {open_status}, status={got and got['status']})")

_, history = call("GET", f"/{code}/history")
last = history[-1] if history else None
print("history ends with closed -> open:", bool(last and last["old_status"] == "closed" and last["new_status"] == "open"))

call("DELETE", f"/{code}")
print("temporary ticket deleted")
""")

md(r"""**Expected:** `closed -> in-progress rejected: True`, `closed -> open accepted: True`, and `history ends with closed -> open: True`. The verification ticket deletes itself at the end.

**Also check in the browser:** open a closed ticket and confirm the only status action is **Reopen** (plus Edit/Delete). Click it — the badge flips to `open`, the action becomes **Start**, and the dashboard's closed count drops by one.
""")

md(r"""![Closed tickets showing the Reopen action in the list](images/reopen-tickets-list.png)""")

code(r"""The list view does not show Reopen for a closed ticket, but the detail view does.
Both views are supposed to render the legal transitions from the same table.
Re-read tasks.md and the delta spec, fix the shared transition table, and re-run
the checks.
""")

md(r"""![The agent reports the work is verified and asks whether to archive](images/reopen-archive-ready.png)""")

md(r"""### Task 4 — Archive""")

code(r"""Use openspec-archive-change for "add-ticket-reopen". Before archiving, confirm
that tasks.md has no unchecked tasks and that the delta spec's scenarios were
all exercised. Then archive it.
""")

md(r"""Archiving does two things: it merges the delta's requirements into `openspec/specs/ticket-workflow/spec.md`, and it moves the change folder to `openspec/changes/archive/`. The main spec now *is* the system. Prove it:

If your delta used `## REMOVED Requirements` plus `## ADDED Requirements` — a realistic choice when the old "closed is terminal" scenario cannot survive a `MODIFIED` block — the merged spec must no longer contain the old rule at all.
""")

code(r"""from pathlib import Path

spec = Path("../ticket-system/openspec/specs/ticket-workflow/spec.md").read_text(encoding="utf-8")
print("closed -> open is legal:", "`closed` to `open` (reopen)" in spec)
print("closed -> in-progress still rejected:", "closed to in-progress rejected" in spec)
print("old terminal rule gone:", "closed is terminal" not in spec)
print("UI shows a reopen action for closed tickets:", "closed ticket shows reopen action" in spec)

archived = sorted(Path("../ticket-system/openspec/changes/archive").glob("*add-ticket-reopen*"))
print("change folder moved to archive:", bool(archived), archived[0].name if archived else "")
""")

md(r"""> 📸 **Screenshot checkpoint 3** — (a) `proposal.md`, (b) the delta spec, (c) `tasks.md` fully ticked, (d) the verification cell output, (e) a closed ticket showing Reopen, then reopened to `open` with Start shown.

**Recap of 3.3.** You added a feature without telling the agent "add a Reopen button". You told it *what the system must do* and *what is out of scope*, reviewed the plan while it was still text, let it execute a checklist, verified through the API and the UI, and merged the spec. That is spec-driven development.
""")

md(r"""---

## 3.4 grill-me in practice: design a feature by being interviewed

In 3.3 **you** knew the requirement before you started: a closed ticket must be
able to reopen. You wrote that down and the agent implemented it.

Now the requirement starts as a vague feeling: *two tickets are often about the
same incident; I wish they could be connected.* You can say **what** you want,
but not **what happens when** a linked ticket is closed, deleted, or searched.
That is the situation grill-me exists for.

### When grill-me is worth it — and when it is not

grill-me is not a ceremony. It is a tool for **decisions whose cost of being
wrong is high**. Ask one question before you invoke it: *can an interview change
what gets built?*

| Situation | Use grill-me? | Why |
|---|---|---|
| Add an export button, tweak a style, change copy | **No** | There is no decision to uncover. Questions just waste a turn. |
| A feature with rules you already know (an SLA report) | **No** | You already know the rules. Write them in OpenSpec and implement. |
| A change that touches the data model, the state machine, or several existing features | **Yes** | A wrong decision costs data migrations and rewrites of several specs. |
| You can say "what" but not "what happens when…" | **Yes** | This is exactly its job: pull the missing decisions out of you. |

The ticket-connection feature is the third and fourth row at once: it adds a
table, changes search and delete, and its lifecycle questions have no obvious
answer. So we grill first.
""")

md(r"""### What grill-me actually is

Read the real skill — it is short enough to understand completely:
""")

code(r"""from pathlib import Path

grilling = Path(Path.home() / ".codex/skills/grilling/SKILL.md")   # adjust to your agent's folder
if not grilling.exists():
    grilling = Path(Path.home() / ".claude/skills/grilling/SKILL.md")
print(grilling.read_text(encoding="utf-8") if grilling.exists() else
      "SKILL.md not found at the default locations — open it in your agent's skills folder.")
""")

md(r"""**The five rules of grill-me**, in plain language:

| Rule (from the skill) | What it means for you |
|---|---|
| Interview **relentlessly** until there is *shared understanding* | The agent will not stop at "add ticket links". It keeps going until nothing is left to decide. |
| Map the design as a **design tree**: every decision branches into the decisions that hang off it | "Links exist" → *symmetric or directed?* → *can either side remove one?* → *what happens on delete?* |
| Work in **rounds**. Ask the whole **frontier** — every question whose prerequisites are settled — then **wait** | You get numbered questions, several at a time, each with a recommended answer. You answer, then the next round appears. |
| **Facts are the agent's job; decisions are yours** | It can read the code to learn that `q` matches only title and description. It must *ask you* whether links survive a reopen. |
| Done only when the **frontier is empty** — and do not act until the user confirms | It will not start coding until you accept the design and ask for the next step. |

The format of a round is fixed, and every question is phrased so that **"yes" accepts the recommendation**:

```
❓ **Q1** - **<title>**: <body>
➡️ <recommended answer>
---
❓ **Q2** - ...
```
""")

md(r"""### Round 0 — start the interview

Invoke the skill with the raw idea and ask it to keep the questions in a file.
A file survives long conversations, can be answered in your editor, and becomes
part of the design record.
""")

code(r"""/grill-me

I want to add a ticket connection feature to AI Coding 4 IOH/ticket-system.
But I'm not sure how to design and achieve it. I need you add a document named
"grillme.md" and put your questions in the document, I'll answer them.
""")

md(r"""![Invoking /grill-me with the raw feature idea](images/grillme-invoke.png)
""")

md(r"""The agent opened `ticket-system/grillme.md` and wrote two things before any
question: **project facts it had already checked**, and **Round 1**. The facts
matter: the schema, the history table, the API surface, the UI, the hard
constraints, and where verification lives. You did not have to explain any of it.
""")

code(r"""from pathlib import Path

grillme = Path("../ticket-system/grillme.md")
text = grillme.read_text(encoding="utf-8")
print("\n".join(text.splitlines()[:24]))
print("...")
print("questions asked:", text.count("### ❓ Q"))
""")

md(r"""### Round 1 — the frontier

A good grill does not start with database tables. It starts at the **root** and
asks everything that does not depend on an unanswered question.

| Question | Recommendation | Your answer |
|---|---|---|
| **Q1 — What does "connection" mean?** | Ticket-to-ticket relationships, starting with one generic symmetric `related` link. External integrations and asset links conflict with the project's no-external-services constraint. | **A** — ticket-to-ticket relationships |
| **Q2 — What concrete situation made you want this?** | The current workaround is free text in titles or descriptions, so connections are invisible to search, history, and reporting. | "Two different reports turn out to be the same incident; someone manually adds 'see TKT-0012' to both titles." |
| **Q3 — Do we stay inside the current hard constraints?** | Yes: no new dependencies, no authentication, no external services, one SQLite database. | Yes — "connection" means logical connections between internal work orders. |

Notice how the answers are recorded: `A`, or a sentence in your own words. The
recommendation is a starting point, not a verdict — you can override any item
and the agent recomputes the frontier around your answer.
""")

md(r"""![The grillme.md file in the editor, with the project facts and Round 1](images/grillme-round1-file.png)
""")

md(r"""### Round 2 — the tree grows downward

Round 1 settled *what* and *why*. Questions that depended on those answers are
now askable: relation type, cardinality, UI surface, picker, lifecycle, audit,
and the boundary.

| Question | Recommendation | Your answer |
|---|---|---|
| **Q4 — One generic relation, or typed relations?** | One generic symmetric `related` relation; keep a `kind` column defaulted to `related` for later. "Duplicate" is workflow policy, not a label. | **A** |
| **Q5 — Cardinality and who can edit?** | Many-to-many; either side can add or remove; reject self-links and duplicates. | Accepted |
| **Q6 — Where in the UI?** | Detail view only, as a **Related tickets** section. | **A** |
| **Q7 — How do you pick the other ticket?** | Search by code or title inside the detail view, then pick from results. | **B** |
| **Q8 — What happens on close, reopen, delete?** | Links survive close and reopen and stay visible in every status; deleting a ticket removes its links on both sides; linking never changes status. | Confirmed |
| **Q9 — Audit link/unlink events?** | No audit in v1: links are current state, like an assignee. With no accounts, an audit row could not say who did it. | **A** |
| **Q10 — Confirm the v1 boundary** | Exclude filtering, dashboard counts, bulk linking, permissions, link comments, and typed relations. | Exclude all six |

Q5, Q7, and Q8 exist only because Q4 and Q6 were settled. Q10 draws the
boundary explicitly, before anyone starts building.
""")

md(r"""![Answering Round 2 in the chat; the agent re-reads grillme.md](images/grillme-round2-answer.png)
""")

md(r"""### Round 3 — the frontier closes

The last round mixed product choices with facts the agent looked up:

| Question | Recommendation | Your answer |
|---|---|---|
| **Q11 — Search by code: extend the shared `q`, or special-case the picker?** | Extend `q` to match code too. A code search that works in the picker but not in the main list would be a trap. | Recommended |
| **Q12 — Placement, availability, navigation, row content** | Between DETAILS and HISTORY; on every status including closed; clicking a row opens that ticket; code, title, status, priority, ordered by code. | Recommended |
| **Q13 — Add/remove interaction** | Debounced code-or-title search, excluding the current and already-linked tickets; **Link** on a result, **Unlink** on a row; no confirmation dialog; inline errors. | Recommended |
| **Q14 — Packaging and verification** | New `ticket-links` capability; change name `add-ticket-links`; do not modify `ticket-management`; add `_verify/verify_change4.py`. | Recommended |

Two facts changed the design, and neither was asked of you:

1. **`GET /api/tickets?q=` matched only title and description.** Typing
   `TKT-0012` into the existing search box returned nothing. That is why Q11
   exists.
2. **SQLite foreign keys are not enabled** in `get_conn()`, and
   `ticket_history` has no cascade rule. Turning on `PRAGMA foreign_keys`
   globally would make deleting a ticket with history fail. That is why the
   design removes link rows in application code instead of using a database
   cascade.

The technical details were settled separately: one row per undirected pair with
`ticket_a < ticket_b`; `GET/POST/DELETE /api/tickets/{code}/links`; 201 for a
create, 204 for a delete, 400 for self/blank, 404 for unknown, 409 for a
duplicate; links have no side effects on status, `updated_at`, or history.

Your answer closed the interview: **"According to the recommended answers,then apply OpenSpec propose"** —
accept every recommendation, then start the proposal.
""")

md(r"""### From interview to OpenSpec

The interview produced decisions. OpenSpec turns them into a contract and an
implementation checklist. That is the hand-off:

| Interview output | OpenSpec artifact |
|---|---|
| Q2 (the duplicate-report story) | `proposal.md` — Why |
| Q1, Q4, Q6, Q10 | `proposal.md` — What Changes and Out of Scope |
| Q5, Q7, Q8, Q9 | `specs/ticket-links/spec.md` requirements |
| Q11 | `specs/ticket-query/spec.md` — Keyword search |
| Q12–Q14 and the settled technical details | `design.md` decisions and `tasks.md` |

Invoke `openspec-propose` with the interview as the source of truth:
""")

code(r"""Use openspec-propose to create a change named "add-ticket-links".

Use grillme.md as the source of decisions:
- Why: duplicate reports of the same incident; today people type "see TKT-0012"
  into titles, which search, history, and reporting cannot see.
- What: symmetric many-to-many "related" links between tickets, managed from
  the ticket detail view; list/create/remove endpoints; links survive status
  changes and cascade on delete; no audit.
- Also modify ticket-query so q matches the ticket code as well as title and
  description.
- Out of scope: typed relations, filtering/dashboard counts, bulk linking,
  permissions, link comments, audit.
- Keep the settled technical details in grillme.md as design decisions.

Do not implement yet; I will review the plan first.
""")

md(r"""![The propose run finished: all four artifacts are complete and strict validation passes](images/grillme-propose-result.png)
""")

md(r"""The agent stopped after the planning artifacts and reported strict validation.
No code had been touched yet. That is the boundary between *deciding* and
*doing*: the plan was reviewable before it became expensive to change.
""")

code(r"""from pathlib import Path

change = Path("../ticket-system/openspec/changes/archive/2026-12-06-add-ticket-links")
print("archived artifacts:", sorted(p.name for p in change.iterdir()))

spec = Path("../ticket-system/openspec/specs/ticket-links/spec.md").read_text(encoding="utf-8")
print("requirements:", spec.count("### Requirement:"))
print("scenarios:", spec.count("#### Scenario:"))
for line in spec.splitlines():
    if line.startswith("### Requirement:"):
        print(" -", line.removeprefix("### Requirement:").strip())
""")

md(r"""### The result

The implemented feature matches the interview decisions: a **Related tickets**
table in the detail view, symmetric links, code/title/status/priority, and an
**Unlink** action. The screenshot shows a closed ticket that is still linked to
another ticket — exactly the "links survive status changes" rule from Q8.
""")

md(r"""![A closed ticket showing its related ticket and the Unlink action](images/ticket-links-related.png)
""")

code(r"""import json
import urllib.request

base = "http://localhost:8000/api/tickets"
try:
    tickets = json.load(urllib.request.urlopen(base, timeout=5))
    found = False
    for ticket in tickets:
        links = json.load(urllib.request.urlopen(f"{base}/{ticket['code']}/links", timeout=5))
        if links:
            found = True
            print(f"{ticket['code']} ({ticket['status']}) -> {[link['code'] for link in links]}")
            first = links[0]
            back = json.load(urllib.request.urlopen(f"{base}/{first['code']}/links", timeout=5))
            print(f"{first['code']} ({first['status']}) -> {[link['code'] for link in back]}")
            break
    if not found:
        print("No links found yet. Open two tickets in the UI and link them.")
except Exception as exc:
    print("Backend not reachable:", exc)
""")

md(r"""> 📸 **Screenshot checkpoint 4** — (a) the `/grill-me` invocation, (b) `grillme.md` with Round 1, (c) your Round 2 answer, (d) the `openspec-propose` artifact summary, (e) a ticket detail showing a related ticket.

**Recap of 3.4.** You began with a vague idea and ended with a design that has
no silent assumptions, because an agent asked you the questions you had not
thought of — in dependency order, with recommendations, after checking the facts
itself. The interview produced the decisions; OpenSpec wrote them down, built
them, verified them, and archived them.
""")

md(r"""---

# Chapter 4 — Extension work

Two exercises, both **clear-rule** work. Unlike 3.4, you do not need an
interview: the decisions are small enough to state in the proposal. Run the
OpenSpec loop once per exercise, or choose one if time is short.

| Exercise | Feature | Capabilities likely touched | Evidence to produce |
|---|---|---|---|
| 4.1 | Export tickets to CSV, all or filtered | new `ticket-export`; reuse `ticket-query` filters | A downloaded file and API checks |
| 4.2 | Dashboard charts: pie, bar, line | `dashboard` | A screenshot and the stats payload |

Both sit outside the "must grill" rows of the table in 3.4: the rules are known.
Your job is to make the remaining small choices explicit in `proposal.md` and
testable in the delta spec.

> 🧭 **Rule of thumb.** If a choice changes what a user sees — which date field,
> what an empty export contains — write it in the spec. If the choice is
> invisible to users (which SVG helper function you use), leave it to the code.
""")

md(r"""## 4.1 Export tickets

**Goal.** Add an export that writes ticket data to a file. It must export
**all** tickets or a **filtered subset** by status and time, and let the user
choose **what content** to export.

**Start from the existing query.** Read `openspec/specs/ticket-query/spec.md`
and `list_tickets` in `backend/app/main.py`. The list already filters by status,
priority, assignee, and keyword. Decide these before you propose:

| Decision | Recommended answer | Why |
|---|---|---|
| File format | CSV | The Python standard library has `csv`; no new dependency. |
| Date filter | `created_at` from/to, inclusive | Creation time is stable; `updated_at` changes on every edit. |
| Columns | code, title, description, status, priority, assignee, category, impact, reporter, location, due_date, created_at, updated_at | One row per ticket; the same fields the detail view shows. |
| Filter scope | Reuse `status`, `priority`, `assignee`, `q`; add `created_from`, `created_to` | One query contract for list and export avoids divergence. |
| Empty result | Header-only CSV with 200 | An empty export is a valid answer, not an error. |
| Invalid date | 400 with a field-level error | Matches the existing validation style. |

Two boundaries are easy to get wrong and easy to test: **inclusive dates** and
**header-only for an empty result**. Put both in the delta spec.
""")

md(r"""### Propose it
""")

code(r"""Use openspec-propose to create a change named "add-ticket-export".

Why: the team needs ticket data outside the app for reporting and handover.
Copying rows by hand is slow and error-prone.

What:
- New capability ticket-export: GET /api/tickets/export returns CSV, one row
  per ticket.
- Filters: status, priority, assignee, q (same as the list) plus created_from
  and created_to (YYYY-MM-DD, inclusive).
- Columns: code, title, description, status, priority, assignee, category,
  impact, reporter, location, due_date, created_at, updated_at.
- A Download CSV button on the Tickets tab exports the current filters.
- Empty result returns a header-only CSV with 200.
- Invalid dates return 400 with a field-level error.

Out of scope: Excel/XLSX, scheduled or emailed exports, exporting history,
column selection, permissions.

Design constraints: use the Python csv module; no new dependency; keep the
list and export filters in one place.

Do not implement yet; I will review the plan first.
""")

md(r"""### Verify it

After `apply`, check the endpoint from outside the UI. Adjust the URL to your
own filters, then test the two boundaries that the spec names:
""")

code(r"""import urllib.error
import urllib.request

url = "http://localhost:8000/api/tickets/export?status=closed"
try:
    with urllib.request.urlopen(url) as response:
        print("status:", response.status)
        print("content-type:", response.headers.get("Content-Type"))
        print("first lines:")
        for line in response.read().decode().splitlines()[:3]:
            print(" ", line)
except urllib.error.HTTPError as exc:
    print(f"HTTP {exc.code}: the export endpoint does not exist yet — apply the change first.")
""")

md(r"""Acceptance checklist:

- [ ] export all tickets (no filters)
- [ ] filter by status, priority, assignee, and keyword
- [ ] filter by a created-date range; both ends are inclusive
- [ ] empty result is a header-only CSV with 200
- [ ] invalid date is 400 with a field-level error
- [ ] the **Download CSV** button exports the filters currently visible in the UI
- [ ] `_verify/verify_change_export.py` passes against a throwaway `TICKET_DB`

If you are unsure what an empty export should contain, that is a one-line
decision — decide it and write it down. It does not need an interview.
""")

md(r"""## 4.2 Dashboard charts

**Goal.** Make the dashboard show **distribution and trend**, not just totals:
a **pie** for status, a **bar** for priority, and a **line** for tickets created
per day over the last 14 days.

**Decide first.** The project forbids a chart library unless a proposal
justifies it, so the technology choice is part of the exercise.

| Decision | Recommended answer | Why |
|---|---|---|
| Data source | Reuse `by_status` and `by_priority`; add `created_per_day` to `GET /api/stats` | Aggregation belongs on the server; the UI stays simple. |
| Chart technology | Inline SVG rendered by React | No new dependency; the dependency budget stays intact. |
| Line window | Last 14 calendar days, oldest first, zero-filled | Empty days keep the line honest instead of jumping. |
| Empty data | Show "No data yet" in each chart | A new database is a normal state. |
| Colors | Reuse the existing status and priority badge colors | One visual language across the app. |

The line needs a shape for each day, not just the days that have tickets:
`[{date: "2026-12-01", count: 3}, ...]`, exactly 14 entries.
""")

md(r"""### Propose it
""")

code(r"""Use openspec-propose to create a change named "add-dashboard-charts".

Why: the dashboard shows totals but not distribution or trend, so a shift in
status mix or a spike in new tickets is hard to see.

What:
- Dashboard adds three charts:
  - a status pie from stats.by_status;
  - a priority bar from stats.by_priority;
  - a 14-day line of tickets created per day.
- GET /api/stats adds created_per_day: 14 entries, oldest first, zero-filled.
- Charts are inline SVG components; no chart library.
- Empty series shows "No data yet".

Out of scope: date-range picker, hover tooltips, clicking a chart to filter,
exporting a chart, category charts.

Design constraints: no new dependency; reuse by_status and by_priority; keep the
existing number cards and attention panels.

Do not implement yet; I will review the plan first.
""")

md(r"""### Verify it

Check the contract first, then the picture:
""")

code(r"""import json
import urllib.request

stats = json.load(urllib.request.urlopen("http://localhost:8000/api/stats"))
print("by_status:", stats.get("by_status"))
print("by_priority:", stats.get("by_priority"))
series = stats.get("created_per_day")
print("created_per_day points:", len(series) if series else None)
print("first three:", series[:3] if series else None)
""")

md(r"""Acceptance checklist:

- [ ] the pie has one slice per status, including statuses with zero tickets
- [ ] the bar has one bar per priority
- [ ] the line has exactly 14 points, oldest first, including zero days
- [ ] the window is today and the previous 13 calendar days
- [ ] an empty database shows "No data yet" instead of a broken chart
- [ ] no chart package appears in `package.json`
- [ ] the charts are readable in both light and dark themes
- [ ] a screenshot shows all three charts with real data
""")

md(r"""## Chapter 4 submission

For each exercise you complete, submit:

1. the archived change folder under `openspec/changes/archive/`;
2. the verification output (API checks and `_verify/` result);
3. one UI screenshot;
4. the merged main spec (the archive step produces it).

> 🧭 **What this chapter teaches.** Most real work is clear-rule work. SDD alone
> is enough, and it is faster than an interview. Save grill-me for the features
> where a wrong decision would force a data migration or a rewrite of several
> specs.
""")

md(r"""---

# Chapter 5 — Extension task: SDD + grill-me together

**Goal:** add one feature of your choice to the ticket system using **both**
paradigms in the right order, and present the result.

## 5.1 The combined workflow

```
   grill-me                  OpenSpec
 ┌────────────┐   decisions   ┌─────────────────────────────────────────────┐
 │ interview  │ ───────────▶ │ explore (opt.) → propose → apply → verify    │
 │ until the  │               │                    → archive                 │
 │ frontier   │               └─────────────────────────────────────────────┘
 │ is empty   │
 └────────────┘
```

**Why this order?** grill-me produces *decisions*; OpenSpec needs decisions as
*input*. Running `propose` first on an undecided feature produces a confident
plan for the wrong thing. Running grill-me and never writing the result down
loses it. You have already run this loop once on ticket links in 3.4; here you
run it on a feature you choose.
""")

md(r"""## 5.2 Choose a feature

Pick one, or bring your own (clear it with your instructor):

Before you grill, check the decision-cost table in 3.4. If the feature has clear
rules, skip the interview and use `openspec-propose` directly.

| Feature | Why it is a good exercise |
|---|---|
| **Ticket tags / labels** | Many small decisions: free text or managed? per-ticket limit? filter by tag? shown in export? |
| **Recurring tickets** | Touches time, the status machine, and the dashboard — good for spotting hidden dependencies. |
| **SLA breach report** | Only if the breach rules are genuinely undecided — that is the real decision. If you already know the rules, skip grill-me and go straight to OpenSpec (see the table in 3.4). |
| **Bulk status change** | Interaction with the status machine per ticket; partial failure is a design question. |

Do **not** choose the Chapter 4 exercises: those are the clear-rule warm-ups.
Choose something where at least two answers could reasonably go another way.
""")

md(r"""## 5.3 Procedure and deliverables

Work in this order and keep the evidence as you go.

1. **Grill** (`/grill-me`). Ask for `grillme.md`; record every round verbatim,
   including your answers. Stop only when the agent says the frontier is empty.
2. **Propose** with the interview as input. The prompt must cite `grillme.md`
   and repeat the out-of-scope list.
3. **Apply** the tasks. If the design changes while coding, update the artifacts
   first instead of letting the code drift away from the spec.
4. **Verify** from outside: API calls, UI screenshots, and a throwaway
   `TICKET_DB` for destructive tests.
5. **Archive** and show the merged main spec.
6. **Log** every issue in `issues_log.csv` with the symptom, the root cause, and
   the better ask.

| Deliverable | What it proves |
|---|---|
| Archived change folder | The plan, the delta, the tasks, and the merge all exist. |
| `grillme.md` | The decisions were made before the plan, not after. |
| Verification output | The feature works outside the agent's own claim. |
| UI screenshot | A human can see the feature. |
| `issues_log.csv` | You can turn a failure into a better prompt. |
""")

md(r"""## 5.4 Five-minute demo script

1. **Problem (30 s).** Who is stuck, and what do they do today?
2. **Two decisions (60 s).** Show the two interview questions that changed the
   design, and your answers. Say which recommendation you overrode and why.
3. **Contract (60 s).** Open the delta spec; point at one scenario and the
   out-of-scope list.
4. **Live demo (90 s).** Use the feature in the UI; show one edge case such as an
   empty state, an invalid input, or a delete.
5. **Evidence (30 s).** Show the verification output and the archived main spec.
6. **Reflection (30 s).** One thing you would decide differently next time.

Do not read the code aloud. The audience cares that the decisions and the
contract match the behavior they just saw.
""")

md(r"""## 5.5 Assessment rubric

| Criterion | Weight | Excellent looks like |
|---|---|---|
| Interview quality | 25 % | The agent's questions exposed decisions you had not considered; you overrode recommendations with reasons. |
| Spec quality | 25 % | Scenarios are testable and include edge cases; out-of-scope is explicit. |
| Verification | 20 % | Evidence from outside the agent (API calls, UI), covering the edge cases named in the spec. |
| Process integrity | 15 % | Every rule change went through a change; the archived spec matches the code. |
| Issues log | 15 % | Entries name the root cause and the *better ask*, not just the symptom. |
""")

md(r"""## 5.6 Closing: what to take back to real work

- **Specs are the contract; code is one implementation.** Keep them together,
  and change them together.
- **Interview before you plan** whenever the feature has decisions in it.
- **Verify from outside.** An agent's "done" is a claim, not a result.
- **Write down what went wrong.** The log is the only part of the lab that gets
  more valuable every time you use it.
""")

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"wrote {OUT} with {len(cells)} cells")
