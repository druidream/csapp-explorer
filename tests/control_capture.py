"""Capture or verify the original bounded control-flow fixtures on Linux x86-64."""
import argparse
import itertools
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT / "site/explorations/control-flow/trace.json"
PAIRS = [(2,5),(2,2),(0xffffffff,1),(0x80000000,1),(0,0xffffffff)]
LIMITS = [0,1,3]


def compile_native(dest):
    src = ROOT / "tests/native"
    subprocess.run(["cc","-O2","-Wall","-Wextra","-Werror","-no-pie",
                    *(str(src / p) for p in ("control_flow.S","control_reference.c","capture_control.c")),
                    "-o",str(dest)],check=True,timeout=20)


def run(exe, mode, a, b=0):
    return json.loads(subprocess.check_output([str(exe),mode,str(a),str(b)],text=True,timeout=3))


def capture(exe):
    return {**{m: [run(exe,m,a,b) for a,b in PAIRS] for m in ("s","u")},
            "l": [run(exe,"l",a) for a in LIMITS]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "control"
        compile_native(binary)
        result = capture(binary)
    if args.write:
        TRACE.write_text(json.dumps(result, separators=(",",":"))+"\n",encoding="utf-8")
    elif result != json.loads(TRACE.read_text(encoding="utf-8")):
        raise SystemExit("Native execution differs from the checked-in traces.")
