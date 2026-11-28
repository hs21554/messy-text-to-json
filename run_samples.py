import glob  # Finds files that match a pattern (like all .txt files)
import os  # Helps with folders and file names
import subprocess  # Lets Python run another command (like "uv run extract.py")

os.makedirs("outputs", exist_ok=True)  # Make the outputs folder; no error if it already exists

for path in sorted(glob.glob("samples/*.txt")):  # Loop over every .txt file in samples, A-Z order
    name = os.path.splitext(os.path.basename(path))[0]  # File name without folder and ".txt" (e.g. "s1")

    with open(path, encoding="utf-8") as f:  # Open the sample file to read it
        text = f.read()  # Save the whole text in a variable

    result = subprocess.run(  # Run "uv run extract.py <text>" like in the terminal
        ["uv", "run", "extract.py", text],  # The command and its arguments as a list
        capture_output=True,  # Catch the output instead of printing it on screen
        text=True,  # Give the output back as text (not bytes)
        encoding="utf-8",  # Use utf-8 so Urdu and other languages work
    )

    with open(f"outputs/{name}.json", "w", encoding="utf-8") as out:  # Open outputs/<name>.json for writing
        out.write(result.stdout)  # Save only stdout (the JSON); logs on stderr are not saved

    print(f"{name}: exit code {result.returncode}")  # Show sample name and exit code (0 = success, 1 = error)