#!/usr/bin/env python3
"""Regression: native paths still address the same inputs after a real exec and cwd change."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PROBE = '''import argparse,json,os,pathlib,sys
p=argparse.ArgumentParser(allow_abbrev=False)
names=("source-work","parent","builder","compiler","linker","supervisor","output")
for n in names:p.add_argument("--"+n,required=True)
a=p.parse_args()
out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False);os.chdir(out)
readers={"source_work":lambda x:pathlib.Path(x)/"aggregate.hepta","builder":lambda x:pathlib.Path(x)/"marker"}
markers={}
for n in names[:-1]:
 k=n.replace("-","_");v=getattr(a,k);q=readers[k](v) if k in readers else pathlib.Path(v)
 markers[k]=q.read_text()
print(json.dumps({"argv":sys.argv,"all_paths_absolute":all(pathlib.Path(getattr(a,n.replace("-","_"))).is_absolute() for n in names),"markers":markers,"isolated":bool(sys.flags.isolated),"no_site":bool(sys.flags.no_site),"no_bytecode":bool(sys.flags.dont_write_bytecode)}))
'''

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--adapter", type=Path, required=True)
    args = p.parse_args()
    adapter = args.adapter.resolve()
    with tempfile.TemporaryDirectory(prefix="heptatorch-native-path-") as directory:
        root = Path(directory)
        driver = root / "driver with spaces.py"
        driver.write_text(PROBE)
        values = {
            "source-work": "source with spaces",
            "parent": "parent with spaces.hepta",
            "builder": "builder with spaces",
            "compiler": "compiler with spaces",
            "linker": "linker with spaces",
            "supervisor": "supervisor with spaces.py",
        }
        expected = {}
        for name, value in values.items():
            target = root / value
            if name in ("source-work", "builder"):
                target.mkdir()
                target /= "aggregate.hepta" if name == "source-work" else "marker"
            marker = "observed input for " + name
            target.write_text(marker)
            expected[name.replace("-", "_")] = marker
        flags = [part for name, value in values.items() for part in ("--" + name, value)]
        original = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(driver), *flags, "--output", "original output"],
            cwd=root, capture_output=True, text=True, timeout=15)
        assert original.returncode != 0 and "FileNotFoundError" in original.stderr
        fixed = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(adapter), "--driver", str(driver),
             *flags, "--output", "fixed output"],
            cwd=root, capture_output=True, text=True, timeout=15)
        assert fixed.returncode == 0 and fixed.stderr == "", (fixed.returncode, fixed.stderr)
        observed = json.loads(fixed.stdout)
        assert observed["all_paths_absolute"] and observed["markers"] == expected
        assert observed["isolated"] and observed["no_site"] and observed["no_bytecode"]
        print(json.dumps({"status": "PASS_REAL_EXEC_PATH_AND_WORKING_DIRECTORY_CONTRACT",
                          "original": {"exit_code": original.returncode, "stdout": original.stdout, "stderr": original.stderr},
                          "fixed": {"exit_code": fixed.returncode, "stdout": fixed.stdout, "stderr": fixed.stderr},
                          "native_compilation_executed": False}, indent=2))

if __name__ == "__main__":
    main()
