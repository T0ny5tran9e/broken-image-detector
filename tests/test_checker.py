# tests/test_checker.py
import subprocess
import json
import os

def test_example_dot_com_has_no_broken_images(tmp_path):
    outdir = tmp_path / "reports"
    outdir.mkdir()
    cmd = [
        "python", "run_checker.py",
        "--url", "https://example.com",
        "--output", str(outdir)
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0, f"Script failed: {proc.stdout}\n{proc.stderr}"
    reports = list(outdir.glob("broken-images-*.json"))
    assert reports, "No report produced"
    data = json.loads(reports[0].read_text())
    assert data["broken_images"] == 0, f"Found broken images: {data['broken_images']}"