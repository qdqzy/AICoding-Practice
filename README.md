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

Requirements: Python 3.10+ and Node.js 20+.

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
