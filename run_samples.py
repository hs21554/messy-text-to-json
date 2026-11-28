import glob
import os
import subprocess

os.makedirs("outputs", exist_ok=True)

for path in sorted(glob.glob("samples/*.txt")):
    name = os.path.splitext(os.path.basename(path))[0]

    with open(path, encoding="utf-8") as f:
        text = f.read()

    result = subprocess.run(
        ["uv", "run", "extract.py", text],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    # Sirf stdout (JSON) save karo
    with open(f"outputs/{name}.json", "w", encoding="utf-8") as out:
        out.write(result.stdout)

    print(f"{name}: exit code {result.returncode}")