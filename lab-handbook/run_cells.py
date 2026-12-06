"""Execute every runnable code cell from the handbook against the real project.

Cells that depend on features the learner has not built yet (export,
comments) are expected to fail; we report them separately instead of
counting them as errors.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # D:\Codes\AI Coding 4 IOH
NB = ROOT / "lab-handbook" / "AI_Coding_Lab_Handbook.ipynb"

# Cells whose purpose is to be pasted into an agent, or run in a shell —
# they are not Python and must not be executed here.
NOT_PYTHON_MARKERS = (
    "npm install", "npx skills", "cd ticket-system", "Get-ChildItem",
    "ls ticket-system", "Use openspec-", "Use the grilling", "/grill-me",
    "The export route returns", "Yes — that matches", "Read README.md",
    "Start the backend and the frontend",
)
# Cells that exercise features added later in the lab (3.3 / 3.4).
DEPENDS_ON_LAB_FEATURE = ("export_csv(", "/comments", "new_spec = ", "annotated_")

nb = json.loads(NB.read_text(encoding="utf-8"))
results = {"pass": [], "expected_fail": [], "fail": [], "skipped": 0}

for i, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    if any(m in src for m in NOT_PYTHON_MARKERS):
        results["skipped"] += 1
        continue
    # Cells that print annotated examples or depend on unbuilt features.
    if any(m in src for m in DEPENDS_ON_LAB_FEATURE):
        results["expected_fail"].append(i)
        continue

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(src)
        path = f.name
    run = subprocess.run([sys.executable, "-X", "utf8", path], cwd=ROOT, capture_output=True,
                         text=True, encoding="utf-8", errors="replace", timeout=60)
    (results["pass"] if run.returncode == 0 else results["fail"]).append((i, run.stderr.strip()[-300:]))

print(f"cells total={len(nb['cells'])}")
print(f"PASS          : {len(results['pass'])}  -> cells {[i for i,_ in results['pass']]}")
print(f"EXPECTED LATER: {len(results['expected_fail'])} (export/comments features, built in 3.3/3.4)")
print(f"SKIPPED (not Python / prompts): {results['skipped']}")
print(f"FAIL          : {len(results['fail'])}")
for i, err in results["fail"]:
    print(f"  cell {i}: {err}")
sys.exit(1 if results["fail"] else 0)
