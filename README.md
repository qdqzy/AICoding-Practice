# AICoding-Practice

Course materials for a hands-on lab on AI-assisted software development: **spec-driven development with OpenSpec**, **design interviews with grill-me**, and a small **ticket system** that both techniques are practised on.

The lab walks from installing the skills, through running the app, to proposing, implementing, verifying and archiving real changes — and ends with extension tasks that combine OpenSpec and grill-me.

## Contents

```
AICoding-Practice/
├── lab-handbook/
│   ├── AI_Coding_Lab_Handbook.ipynb   # the lab notebook (104 cells)
│   ├── build_notebook.py              # regenerates the notebook from source
│   ├── run_cells.py                   # smoke-runs the notebook's code cells
│   └── images/                        # screenshots used in the notebook
└── ticket-system/
    ├── backend/                       # FastAPI + sqlite3 (standard library)
    ├── frontend/                      # React 19 + TypeScript + Vite 8
    ├── openspec/                      # specs and six archived changes
    ├── _verify/                       # API verification scripts
    └── .agents/skills/                # project-local agent skills
```

## Dependencies

### 1. Lab notebook — JupyterLab

The handbook is a Jupyter notebook. To read and run it you need **JupyterLab** (or Jupyter Notebook 7), or **VS Code with the Jupyter and Python extensions**. JupyterLab is the only extra Python package required for the notebook itself:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install jupyterlab
python -m jupyter lab
```

Then open `lab-handbook/AI_Coding_Lab_Handbook.ipynb`.

A few cells import the ticket system's FastAPI app to inspect its routes, so install the backend requirements into the same environment if you want to execute every cell:

```bash
python -m pip install -r ticket-system/backend/requirements.txt
```

### 2. AI coding environment

The lab is driven by an **AI coding agent** that can read and edit files and run shell commands — for example Claude Code (terminal or the Claude desktop app's Code tab), Codex CLI, Cursor, VS Code agent mode, or DeepSeek Harness.

- Open the **repository root** (`AICoding-Practice/`) as the workspace, not `ticket-system/` on its own: the agent must see both `lab-handbook/` and `ticket-system/`.
- Install **Git** (any recent version) for cloning and version control.
- Install the two skills the lab uses:

```bash
# OpenSpec CLI and project skills
npm install -g @fission-ai/openspec
cd ticket-system && openspec update

# grill-me and grilling, into your agent's global skills directory
npx skills@latest add mattpocock/skills
```

When the `npx skills` installer asks, choose your agent and select `grill-me` and `grilling`. The OpenSpec skills are also committed under `ticket-system/.agents/skills/`, so the project carries its own copy.

Skills are invoked as `/opsx:propose` and `/grill-me` in Claude Code, or `$opsx:propose` and `$grill-me` in Codex, depending on the agent.

### 3. Ticket system runtime

| Tool | Version | Used for |
|---|---|---|
| Python | 3.10 or newer | Backend (FastAPI); SQLite through the standard library |
| Node.js | 20 or newer | Frontend build/dev server, OpenSpec CLI, `npx skills` |
| npm | bundled with Node | Installing frontend and global CLI packages |
| Git | any recent | Cloning the repository |
| A modern browser | — | The web UI |

- **Backend packages:** `fastapi` and `uvicorn`, listed in `ticket-system/backend/requirements.txt`.
- **Frontend packages:** React 19, TypeScript and Vite 8, installed by `npm install` in `ticket-system/frontend/`.
- **Database:** SQLite is part of Python's standard library; there is no database server to install.
- **Ports:** backend `8000`, frontend `5173`.
- **Network:** no external services; the frontend talks only to the local API.

The verification scripts in `ticket-system/_verify/` use only the Python standard library, so they need no additional packages — just a running backend.

## The ticket system

The app is a single-page ticket tracker with no authentication, no user accounts and no external services. Its data lives in one SQLite file.

It already supports:

- ticket CRUD with sequential `TKT-####` codes
- a status workflow with default-deny transitions
- filtering by status and priority, plus keyword search
- a dashboard and per-ticket history
- a light/dark theme toggle

**This repository ships the baseline version, before the lab exercises.** Two capabilities are deliberately missing, because the learner builds them:

- reopening a closed ticket (Chapter 3.3)
- related-ticket links and code search (Chapter 3.4)

Chapters 4 and 5 then extend the same system with CSV export, dashboard charts, and a capstone feature.

## Run it

With the dependencies above installed:

Backend (port 8000):

```bash
cd ticket-system/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend (port 5173):

```bash
cd ticket-system/frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The API is documented at <http://localhost:8000/docs>.

### Database

On first start the backend creates `ticket-system/backend/ticket.db` and seeds sample tickets. The database is **not committed**: delete the file to start fresh. Set `TICKET_DB` to point the backend at a different file — the verification scripts rely on this so they never touch real data.

```bash
TICKET_DB="$TMPDIR/ticket-test.db" python -m uvicorn app.main:app --port 8000
```

## The notebook

Open `lab-handbook/AI_Coding_Lab_Handbook.ipynb` in Jupyter or VS Code.

- `build_notebook.py` regenerates the notebook and must stay cell-for-cell identical to it.
- `run_cells.py` executes the notebook's runnable code cells against the real project and reports failures. Cells that depend on features added later in the lab are reported separately as expected failures.

## OpenSpec

The project's specs and change archive live in `ticket-system/openspec/`. With the OpenSpec CLI installed:

```bash
cd ticket-system
openspec list
openspec validate --all --strict
```

## Verification scripts

`ticket-system/_verify/` contains Python scripts that exercise the API end to end. They expect a backend on `http://localhost:8000` and they **delete every ticket** in the target database, so run them against a throwaway database only:

```bash
export TICKET_DB="$TMPDIR/ticket-test.db"
export ALLOW_DESTRUCTIVE=1
python _verify/verify_change1.py
```

## Notes

- No authentication, user accounts, external services or network calls beyond the app's own API.
- SQLite is accessed through the Python standard library, not an ORM.
- Screenshots in `lab-handbook/images/` are from the working session the lab was written around.
