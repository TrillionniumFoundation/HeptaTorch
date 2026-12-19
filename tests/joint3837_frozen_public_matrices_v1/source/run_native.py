#!/usr/bin/env python3
"""Run frozen public observations on the completely admitted joint3837 image."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import stat
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY_LOCK = dict(bytes=21561, sha256="83194315269801bed2401451d4f475c19025d53ffaec8f8dd784f873525c8d9b")
F32_LOCK = dict(bytes=7702, sha256="62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45")
SOURCE = dict(bytes=12572609, sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
MATRICES = {
    "public48": dict(cases=48, cycles=384, snapshots=9312, frames=37536,
        plan=dict(bytes=193826, sha256="a0c240d2f6842241b40980a50585c497fb865d54d9c57d2a0639d8f924390911"),
        status="PASS_COMPLETE_PUBLIC48_NATIVE_OBSERVATIONS", schema="heptatorch.scalar66.wide48-native-component.v1"),
    "wide8": dict(cases=8, cycles=64, snapshots=1552, frames=6252,
        plan=dict(bytes=27472, sha256="2bab9e99085701c99138b03cda58ae345a0edfa3510b1989429c895bdd394349"),
        status="PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS", schema="heptatorch.scalar65.wide8-native-component.v1"),
    "beta27": dict(cases=16, cycles=128, snapshots=3104, frames=12504,
        plan=dict(bytes=53985, sha256="da08c0ce68f1ab97f9c435670c87ba57abd24dd7dad7d45aedf2af67b9087cf3"),
        status="PASS_COMPLETE_PUBLIC16_BETA27_NATIVE_OBSERVATIONS", schema="heptatorch.scalar65.beta27-native-component.v1"),
    "f32step16": dict(cases=16, cycles=128, snapshots=3168, frames=12728,
        plan=dict(bytes=58691, sha256="546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"),
        status="PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS",
        schema="heptatorch.scalar65.f32-step-boundary-native-component.v1"),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete native observation")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--matrix", choices=[*MATRICES, "boundary88"], required=True)
    for name in ("legacy-package", "f32-package", "admission", "source-package", "source-root", "build-root", "basis", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    inputs = {}
    modes = {}

    def read(path, expected=None):
        path = Path(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
             "complete ordinary input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        need(all(getattr(before, key) == getattr(after, key) for key in (
            "st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")),
            "stable complete input")
        actual = pin(raw)
        if expected is not None:
            need(actual == {key: expected[key] for key in ("bytes", "sha256")}, "whole fixed input")
        name = str(path.resolve())
        if name in inputs:
            need(inputs[name] == actual and modes[name] == stat.S_IMODE(before.st_mode),
                 "same bytes and mode throughout")
        inputs[name] = actual
        modes[name] = stat.S_IMODE(before.st_mode)
        return raw

    def closed(path, expected_lock, count):
        lock_raw = read(path / "source-lock.json", expected_lock)
        lock = json.loads(lock_raw)
        expected = {row["path"] for row in lock["files"]} | {"source-lock.json"}
        need(len(lock["files"]) + 1 == len(expected) == count, "complete frozen source population")
        need(not any(p.is_symlink() for p in path.rglob("*")), "source package has no symlinks")
        need({p.relative_to(path).as_posix() for p in path.rglob("*") if p.is_file()} == expected,
             "entire unchanged consumer closure")
        for row in lock["files"]:
            member = Path(row["path"])
            need(not member.is_absolute() and ".." not in member.parts, "relative frozen source member")
            read(path / member, row)
        need(all(modes[str((path / name).resolve())] == 0o644 for name in expected),
             "all original source modes0644")
        return lock

    config = json.loads(read(HERE / "candidate.json"))
    need(config["source"] == SOURCE and config["native_binding_pending"] is False,
         "frozen actual joint source/image binding")
    read(Path(__file__), config["native_controller"])
    read(args.admission, config["admission"])
    legacy = args.legacy_package.resolve(strict=True)
    f32 = args.f32_package.resolve(strict=True)
    closed(legacy, LEGACY_LOCK, 132)
    closed(f32, F32_LOCK, 48)
    J = module(args.admission, "joint3837_complete_source_and_image_admission")
    accepted = J.admit(args.source_root.resolve(strict=True), args.build_root.resolve(strict=True),
                       args.basis.resolve(strict=True), read, source_package=args.source_package.resolve(strict=True))
    need(accepted["source"] == SOURCE and accepted["native"] == config["native"],
         "complete actual source/image admission")
    binary = args.build_root.resolve(strict=True) / "native-first/heptatorch"
    read(binary, config["native"])
    read(args.source_root.resolve(strict=True) / config["aggregate_relative"], SOURCE)
    need(os.access(binary, os.X_OK), "admitted executable image")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)

    if args.matrix == "boundary88":
        package = legacy / "boundary88"
        observer_raw = read(package / "qualify.py")
        C = module(package / "qualify.py", "joint3837_original_complete_boundary_observer")
        plan_raw = read(package / "plan.json")
        need(pin(plan_raw)["sha256"] == "89da0dc0e759c81a5b77dc785d185f644d1a45cd7e5ce6dfece48c444c0603de",
             "all original88 complete transaction cases")
        plan = json.loads(plan_raw)
        need(len(plan["cases"]) == 88, "complete original88 population")
        rows = []
        for i, spec in enumerate(plan["cases"]):
            folder = output / f"{i:03d}"
            try:
                row = C.case(binary, folder, spec)
            except BaseException:
                row = dict(spec=spec, status="FAIL", error=traceback.format_exc())
            rows.append(row)
            save(folder / "report.json", row)
            if i % 16 == 0 or row["status"] != "PASS":
                print(json.dumps(dict(index=i, kind=spec["kind"], status=row["status"],
                                      error=row.get("error"))), flush=True)
        passed = sum(row["status"] == "PASS" for row in rows)
        report = dict(schema="heptatorch.scalar66.f32-boundary-native-component.v1",
            status="PASS" if passed == 88 else "FAIL", cases=88, passed=passed, failed=88-passed,
            frames=sum(row.get("frames", 0) for row in rows), snapshots=sum(row.get("snapshots", 0) for row in rows),
            rows=rows, public_stdio_only=True, process_memory_accessed=False, fixed_Torch_numeric_comparison=False)
        if passed == 88:
            need(report["frames"] == 8976 and report["snapshots"] == 3064, "every original transaction frame")
    else:
        selected = MATRICES[args.matrix]
        package = f32 if args.matrix == "f32step16" else legacy / args.matrix
        observer_raw = read(package / "native.py")
        tree = ast.parse(observer_raw)
        observation = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "observe")
        need(not any(isinstance(n, ast.Name) and n.id in ("SOURCE", "NATIVE") for n in ast.walk(observation)),
             "unchanged observation does not use historical image metadata constants")
        N = module(package / "native.py", "joint3837_entire_unchanged_" + args.matrix)
        plan_raw = read(package / "cases.json", selected["plan"])
        plan = json.loads(plan_raw)
        need(len(plan["cases"]) == plan["expected_case_count"] == selected["cases"]
             and plan["expected_cycle_count"] == selected["cycles"]
             and plan["expected_snapshot_count"] == selected["snapshots"], "complete original numerical plan")
        rows = []
        for i, spec in enumerate(plan["cases"]):
            row = N.observe(binary, output / f"{i:02d}", spec)
            rows.append(row)
            print(json.dumps(dict(index=i, name=spec["name"], status=row["status"], frames=row["frames"],
                                  snapshots=row["snapshots"], error=row.get("error"))), flush=True)
        failed = [row["name"] for row in rows if row["status"] != "PASS_PUBLIC_NATIVE_OBSERVATION"]
        report = dict(schema=selected["schema"], status=selected["status"] if not failed else "FAIL_JOINT_PUBLIC_NATIVE",
            cases=selected["cases"], cycles=selected["cycles"], snapshots=sum(row["snapshots"] for row in rows),
            frames=sum(row["frames"] for row in rows), rows=rows, failed_cases=failed, plan=pin(plan_raw),
            public_stdio_only=True, numeric_reference_comparison=False)
        if not failed:
            need(report["snapshots"] == selected["snapshots"] and report["frames"] == selected["frames"],
                 "complete unchanged snapshot and frame counts")
    accepted_after = J.admit(args.source_root.resolve(strict=True), args.build_root.resolve(strict=True),
                             args.basis.resolve(strict=True), read, source_package=args.source_package.resolve(strict=True))
    need(accepted_after == accepted, "complete physical source/image admission unchanged after observations")
    for path, expected in list(inputs.items()):
        read(Path(path), expected)
    report.update(inputs=inputs, input_modes=modes, all_inputs_unchanged=True,
                  source=SOURCE, native=config["native"], complete_image_admission=accepted, complete_image_admission_after=accepted_after,
                  complete_original_observer=pin(observer_raw), entire_original_observer_unchanged=True,
                  all_original_case_assertions_unchanged=True, Torch_executed=False,
                  original14_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "snapshots", "frames")}), flush=True)
    return int(report["status"].startswith("FAIL"))


if __name__ == "__main__":
    raise SystemExit(main())
