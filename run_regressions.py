import subprocess
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    ("AXI_Lite_Verification", "sim_axi_lite"),
    ("RISC_V_ExecuteStage_Verification", "sim_exe"),
    ("Low_Power_ClockGating", "sim_lowpwr"),
    ("Formal_ABV_FIFO", "sim_fifo"),
    ("ASIC_Timing_Closure_OpenSTA", None),  # 'make' only
]

OUT = Path(__file__).resolve().parent / "regression_logs"
OUT.mkdir(exist_ok=True)

def run(cmd, cwd, logpath):
    with open(logpath, "w", encoding="utf-8") as f:
        p = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, text=True)
    return p.returncode

def main():
    results = []
    start = time.time()

    for name, exe in PROJECTS:
        proj = ROOT / name
        log = OUT / f"{name}.log"
        print(f"[RUN] {name} -> {log}")
        rc = run(["make", "clean"], proj, OUT / f"{name}.clean.log")
        rc = run(["make"], proj, log)
        status = "PASS" if rc == 0 else "FAIL"
        if exe:
            exe_path = proj / exe
            if exe_path.exists():
                rc2 = run([str(exe_path)], proj, OUT / f"{name}.run.log")
                status = "PASS" if rc2 == 0 else "FAIL"
            else:
                status = "FAIL (exe missing)"
        results.append((name, status))

    dur = time.time() - start
    print("\n=== REGRESSION SUMMARY ===")
    for n,s in results:
        print(f"{n:35} {s}")
    print(f"Total time: {dur:.1f}s")
    # fail CI-style if any fail
    if any("FAIL" in s for _,s in results):
        sys.exit(1)

if __name__ == "__main__":
    main()
