from pathlib import Path

BASE = Path("C:/Users/siddi/Desktop/AIVIDEOHARNESS")
files = [
    BASE / "harness.py",
    BASE / "modules" / "assembler.py",
    BASE / "modules" / "motion_engine.py",
    BASE / "modules" / "agent_tools.py",
    BASE / "modules" / "story_engine.py",
]

for f in files:
    if f.exists():
        txt = f.read_text(encoding="utf-8")
        if "import time" not in txt:
            f.write_text("import time\n" + txt, encoding="utf-8")
            print(f"Patched: {f.name}")
        else:
            print(f"OK: {f.name}")

