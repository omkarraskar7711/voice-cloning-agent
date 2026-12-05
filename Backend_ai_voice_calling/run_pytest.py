import sys
import subprocess
import pathlib

d = r"C:\Users\Prathamesh Kumbhare\OneDrive\Desktop\Backend_ai_voice_calling\backend"
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests", "-v", "--tb=short"],
    cwd=d,
    capture_output=True,
    text=True,
)
out = result.stdout + "\n" + result.stderr
pathlib.Path(d + r"\test_results.txt").write_text(out, encoding="utf-8")
print("Exit code:", result.returncode)
print(out)
