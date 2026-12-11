"""Run the full pipeline in order."""
import subprocess, sys
for s in ["01_generate_data", "02_clean_and_features", "03_eda", "04_advanced", "05_run_sql"]:
    print(f"\n=== {s} ===")
    subprocess.run([sys.executable, f"scripts/{s}.py"], check=True)
