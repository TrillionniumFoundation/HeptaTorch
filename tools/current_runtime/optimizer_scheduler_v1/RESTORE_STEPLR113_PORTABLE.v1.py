#!/usr/bin/env python3
"""Portable path adapter for the unchanged, actually executed StepLR constructor.
This adapter has not executed the constructor. Each invocation is a new identity.
The old 20484 source result and 55169 failed reference remain historical.
"""
import argparse, hashlib, json, os, stat, sys, time, traceback, types
from pathlib import Path
sys.dont_write_bytecode = True
PINS = {
    "constructor": (12720, "e6e7049760900bf4b52761dabc77690a6b902ec95742090b636b589b393e7446"),
    "common": (14309, "26b9f4c49f00a62dff4ed5c97720b824877f49d3204ee0713583af73d4499929"),
    "patch": (97852, "86558c6bf05e4d78870a672228761de41f395c9b068b06f738cd244a7d9a2205"),
    "entry": (11421, "63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda"),
}
ORIGINAL_COMMON = "/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py"
def need(value, message):
    if not value:
        raise ValueError(message)
def read(path, expected):
    p = Path(path).absolute()
    need(not p.is_symlink() and all(not q.is_symlink() for q in p.parents), "no input symlink")
    with p.open("rb") as f:
        a = os.fstat(f.fileno())
        need(stat.S_ISREG(a.st_mode), "regular complete control")
        raw = f.read()
        need(f.read() == b"", "complete control EOF")
        b = os.fstat(f.fileno())
    fields = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    need(fields(a) == fields(b) == fields(p.lstat()), "stable control physical identity")
    need((len(raw), hashlib.sha256(raw).hexdigest()) == expected, "exact complete control pin")
    return p, raw, fields(a)
def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package", "entry", "patch", "constructor", "common", "output", "control-report"):
        ap.add_argument("--" + name, required=True)
    a = ap.parse_args()
    report_path = Path(a.control_report).absolute()
    output = Path(a.output).absolute()
    need(not report_path.exists() and not output.exists(), "fresh independent outputs")
    need(report_path != output and output not in report_path.parents, "control receipt outside constructor output")
    controls = {k: read(getattr(a, k), v) for k, v in PINS.items()}
    cp, cb, _ = controls["constructor"]
    hp, hb, _ = controls["common"]
    m = types.ModuleType("fixed_unchanged_steplr_constructor")
    m.__file__ = str(cp)
    exec(compile(cb, str(cp), "exec"), m.__dict__)
    need(str(m.COMMON) == ORIGINAL_COMMON and m.COMMON_PIN == PINS["common"], "one declared path binding")
    original_common = m.COMMON
    original_argv = sys.argv
    m.COMMON = hp
    report = {
        "schema": "heptatorch.steplr.portable-unchanged-constructor.v1",
        "status": "FAIL",
        "constructor_full_bytes_unchanged": True,
        "one_global_path_rebound": {"name": "COMMON", "before": str(original_common), "after": str(hp)},
        "original_limits": {"CPU": 60, "wall": 90, "AS": 2147483648},
        "historical_session_not_reused": True,
        "native_VM_Torch_executed": False,
        "hard_cgroup_qualification": False,
    }
    start = time.monotonic()
    code = 1
    try:
        sys.argv = [str(cp), "--package", a.package, "--entry", a.entry, "--patch", a.patch, "--output", a.output]
        code = m.main()
        need(type(code) is int and code in (0, 1), "original constructor return contract")
        for k, expected in PINS.items():
            p, raw, identity = controls[k]
            again = read(p, expected)
            need(again[1] == raw and again[2] == identity, "whole original input unchanged")
        report["status"] = "PASS_ORIGINAL_CONSTRUCTOR" if code == 0 else "FAIL_ORIGINAL_CONSTRUCTOR"
    except BaseException as e:
        report.update(error_type=type(e).__name__, error=str(e), traceback=traceback.format_exc())
        code = 1
    finally:
        m.COMMON = original_common
        sys.argv = original_argv
        report["global_path_inverse_equal"] = str(m.COMMON) == ORIGINAL_COMMON
        report["wall_seconds"] = time.monotonic() - start
        report["original_constructor_exit_code"] = code
        report["input_controls"] = [
            {"role": k, "path": str(v[0]), "bytes": len(v[1]), "sha256": hashlib.sha256(v[1]).hexdigest(),
             "physical_before": {"dev": v[2][0], "ino": v[2][1], "size": v[2][2], "mtime_ns": v[2][3], "ctime_ns": v[2][4]}}
            for k, v in controls.items()
        ]
        report_path.parent.mkdir(parents=True, exist_ok=True)
        data = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        with report_path.open("xb") as f:
            f.write(data)
            f.flush()
        need(report_path.read_bytes() == data, "whole new control receipt")
    return code
if __name__ == "__main__":
    raise SystemExit(main())
