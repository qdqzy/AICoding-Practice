# AICoding-Practice

Course materials for a hands-on lab on AI-assisted software development: **spec-driven development with OpenSpec**, **design interviews with grill-me**, and a small **ticket system** that both techniques are practised on.

The lab walks from installing the skills, through running the app, to proposing, implementing, verifying and archiving real changes — and ends with extension tasks that combine OpenSpec and grill-me.

## Contents

```
AICoding-Practice/
├── lab-handbook/
│   ├── AI_Coding_Lab_Handbook.ipynb   # the lab notebook (104 cells)
│   ├── AI_Coding_Lab_Handbook.pdf     # pre-rendered PDF of the notebook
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

### 1. AI coding agent

The lab is driven by an **AI coding agent** that can read and edit files and run shell commands. Install one:

- **Claude** — <https://claude.com/download> (Claude Code in the terminal or the desktop app's Code tab)
- **Codex** — <https://openai.com/codex/>
- **DeepSeek Harness** — <https://www.deepseek.com/en/harness/>

Cursor, VS Code agent mode or another agent works too, as long as it can run commands in the repository.

Open the **repository root** (`AICoding-Practice/`) as the workspace, not `ticket-system/` on its own: the agent must see both `lab-handbook/` and `ticket-system/`.

### 2. Runtime requirements

| Tool | Version | Install |
|---|---|---|
| Node.js | 20 or newer | <https://nodejs.org/en> |
| Miniconda (or Anaconda) | current | <https://www.anaconda.com/docs/getting-started/installation> |
| Git | any recent | <https://git-scm.com/downloads> |
| A modern browser | — | — |

Miniconda provides Python 3.10+ for the notebook and the backend. Node.js is needed for the frontend, the OpenSpec CLI and `npx skills`.

### 3. Create a Conda environment with your agent (recommended)

Install Miniconda first, then let the agent create a dedicated environment and install JupyterLab in it. Open the repository root in your agent and paste:

```text
Create a Conda environment named aicoding-lab with Python 3.11.
Install JupyterLab, Jupyter Notebook, and the backend requirements from
ticket-system/backend/requirements.txt into that environment.
Register it as a Jupyter kernel and verify the installation.
Print the commands you ran and do not modify project files.
```

The agent will run commands equivalent to:

```bash
conda create -n aicoding-lab python=3.11 -y
conda activate aicoding-lab
python -m pip install --upgrade pip
python -m pip install jupyterlab notebook -r ticket-system/backend/requirements.txt
python -m ipykernel install --user --name aicoding-lab --display-name "Python 3 (aicoding-lab)"
```

If you prefer to do it by hand, run the same commands yourself. JupyterLab is the recommended interface; `jupyter notebook` also works.

Without Conda, a virtual environment is enough:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install jupyterlab notebook -r ticket-system/backend/requirements.txt
```

### 4. Install the lab skills globally

Paste this prompt into your agent. It installs both skills into your agent's **global** skills directory, so they are available in every project and in the built-in `/` (Claude Code) or `@` (current Codex) menus:

```text
Install OpenSpec and grill-me globally for my AI coding agent, so I can invoke
them with the built-in / commands in Claude Code or @ commands in current
Codex (older Codex versions use $).

From ticket-system/, run: openspec init --scope global --tools claude,codex
(use the tool names for your agent; `all` installs every supported agent).
Then run: npx skills@latest add mattpocock/skills, choose this agent, and
select grill-me and grilling.

Verify that the OpenSpec skills and grill-me appear in the skill menu.
Do not modify project source files.
```

The agent will run commands equivalent to:

```bash
npm install -g @fission-ai/openspec
cd ticket-system
openspec init --scope global --tools claude,codex   # or: --tools all
cd ..

# grill-me and grilling, into your agent's global skills directory
npx skills@latest add mattpocock/skills
```

If OpenSpec reports that the project is already initialized, run `openspec update` inside `ticket-system/`, then copy the generated `openspec*` folders from `ticket-system/.agents/skills/` into your agent's global skills directory (for example `~/.claude/skills/` or `~/.codex/skills/`).

When the `npx skills` installer asks, choose your agent and select `grill-me` and `grilling`. The OpenSpec skills are also committed under `ticket-system/.agents/skills/`, so the project carries its own copy.

After this, the skills can be invoked as `/opsx:propose` and `/grill-me` in Claude Code, or by typing `@` and choosing the skill in current Codex (older Codex versions use `$opsx:propose` and `$grill-me`), depending on the agent.

### 5. Ticket system runtime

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

Backend (port 8000) — the Conda environment from step 3 already has the backend requirements:

```bash
conda activate aicoding-lab
cd ticket-system/backend
python -m uvicorn app.main:app --reload --port 8000
```

If you skipped Conda, create a virtual environment and install `ticket-system/backend/requirements.txt` into it first.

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

The handbook is `lab-handbook/AI_Coding_Lab_Handbook.ipynb`. If you only want to read it, a pre-rendered copy is included: [`lab-handbook/AI_Coding_Lab_Handbook.pdf`](lab-handbook/AI_Coding_Lab_Handbook.pdf).

### Using JupyterLab

1. **Start JupyterLab from the repository root.** Activate the environment you created above, then launch:

```bash
conda activate aicoding-lab
cd AICoding-Practice
python -m jupyter lab
```

JupyterLab prints a URL such as `http://localhost:8888/lab?token=...` and opens it in your browser. If the browser does not open, copy that URL into it. You should see the Launcher and the file browser on the left:

![JupyterLab launcher with the file browser on the left](lab-handbook/images/jupyterlab-launcher.png)

2. **Open the notebook.** In the file browser, click `lab-handbook`, then double-click `AI_Coding_Lab_Handbook.ipynb`. If JupyterLab asks for a kernel, choose the one you registered above — `Python 3 (aicoding-lab)`:

![The lab notebook open in JupyterLab](lab-handbook/images/jupyterlab-notebook.png)

3. **Run a cell.** Click a code cell and press `Shift+Enter` to run it and move to the next cell, or `Ctrl+Enter` (`Cmd+Enter` on macOS) to run it in place. The play button in the toolbar does the same thing.

4. **Run the whole notebook.** Open the **Run** menu and choose **Run All Cells**. If you changed project code and want a clean run, choose **Restart Kernel and Run All Cells**:

![The Run menu in JupyterLab](lab-handbook/images/jupyterlab-run-menu.png)

5. **Stop JupyterLab.** Return to the terminal where it is running and press `Ctrl+C` twice, or use **File → Shut Down**.

To use the classic interface instead, run `python -m notebook` and open the same file; the steps are the same.

### Export the notebook

A pre-rendered PDF is already included at [`lab-handbook/AI_Coding_Lab_Handbook.pdf`](lab-handbook/AI_Coding_Lab_Handbook.pdf).

To produce your own PDF: **File → Save and Export Notebook As → PDF**. That export needs a LaTeX installation (`xelatex`); if it is missing, export **HTML** instead and print the HTML to PDF from your browser.

### Notebook maintenance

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
