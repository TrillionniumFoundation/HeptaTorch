#!/usr/bin/env python3
"""Cold-build the exact mixed-view source with unchanged fixed input32 tools."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
SOURCE = "95f1ae2ddd27d766589afc13cad2db175c8019d18f8109f97fdc60bf245ce8bb"
PARENT_INVENTORY = "499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
SUPPORT = {
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "tools/current_runtime/linker_input32_v1/portable.py": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "tools/stack_budget/inspect_stack.py": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), "ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in keys), "whole stable input")
    return raw, dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), mode=stat.S_IMODE(before.st_mode),
                     physical={k: getattr(before, k) for k in keys})


def dump(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def census(root, expected):
    paths = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    need(paths == set(expected) and len(paths) == 527, "entire original527 population")
    result = {}
    for rel, wanted in expected.items():
        _, actual = read(root / rel)
        need({k: actual[k] for k in ("bytes", "mode", "sha256")} == wanted, "complete original member: " + rel)
        result[rel] = actual
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "parent-build", "parent-inventory", "support", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    output = args.output.resolve()
    disk = os.statvfs(output.parent)
    need(disk.f_bavail * disk.f_frsize >= 2 << 30, "2GiB build capacity")
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    report = dict(schema="heptatorch.cross217220.cold-build.v1", status="BUILDING", inputs={}, processes=[],
        compiler_sha256=COMPILER, linker_sha256=LINKER, objects_reused=False,
        native_application_executed=False, runtime_qualified=False, cross_family_graph_qualified=False)
    started = time.monotonic()
    before = expected = None

    def save():
        report["elapsed_seconds"] = time.monotonic() - started
        dump(output / "report.json", report)

    def bind(path, pin=None):
        path = path.resolve(strict=True)
        raw, actual = read(path)
        need(pin is None or actual["sha256"] == pin, "exact input pin: " + str(path))
        old = report["inputs"].get(str(path))
        need(old is None or old == actual, "whole input unchanged")
        report["inputs"][str(path)] = actual
        return raw

    def run(label, script, rest):
        bind(script)
        folder = output / "processes" / label
        folder.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, rest)]
        row = dict(name=label, argv=argv, started=False, timed_out=False)
        report["processes"].append(row)
        save()
        tick = time.monotonic()
        with (folder / "stdout").open("xb") as out, (folder / "stderr").open("xb") as err:
            with subprocess.Popen(argv, cwd=output, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                  start_new_session=True) as child:
                row["started"] = True
                try:
                    row["exit_code"] = child.wait(timeout=600)
                except subprocess.TimeoutExpired:
                    row["timed_out"] = True
                    os.killpg(child.pid, signal.SIGKILL)
                    row["exit_code"] = child.wait()
        row.update(elapsed_seconds=time.monotonic() - tick, stdout_EOF=True, stderr_EOF=True)
        for stream in ("stdout", "stderr"):
            row[stream] = read(folder / stream)[1]
        dump(folder / "process.json", row)
        save()
        need(row["exit_code"] == 0 and not row["timed_out"] and row["stderr"]["bytes"] == 0,
             "actual child failed; full streams retained: " + label)

    try:
        bind(Path(__file__))
        bind(args.runtime, SOURCE)
        bind(args.compiler, COMPILER)
        bind(args.linker, LINKER)
        expected = json.loads(bind(args.parent_inventory, PARENT_INVENTORY))
        before = census(args.parent_build, expected)
        dump(output / "parent-before.json", before)
        for rel, pin in SUPPORT.items():
            bind(args.support / rel, pin)
        partition = args.support / "tools/current_runtime/integrated_is_set_to1317_v1"
        run("partition", partition / "partition_portable.py", ["--runtime", args.runtime,
            "--rng", partition / "rng03.hepta", "--owners", partition / "owners.hepta",
            "--name", "cross217220-canonical-views2228-v1", "--prefix", "hiacrossview", "--output", output / "source"])
        run("native", args.support / "tools/current_runtime/linker_input32_v1/portable.py",
            ["--manifest", output / "source/manifest.json", "--source-root", output / "source",
             "--compiler", args.compiler, "--linker", args.linker, "--output", output / "native"])
        native = json.loads(bind(output / "native/build.json"))
        image = bind(output / "native/heptatorch")
        need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["functions"] == 2228
             and native["source_sha256"] == SOURCE and native["all_inputs_unchanged"] and not native["objects_reused"]
             and native["native_sha256"] == hashlib.sha256(image).hexdigest(), "complete actual cold native build")
        report.update(status="PASS_CURRENT_NATIVE_BUILD_ONLY", functions=2228, units=native["units_planned"],
            native=dict(bytes=len(image), sha256=hashlib.sha256(image).hexdigest()), source_sha256=SOURCE)
    except BaseException as error:
        report.update(status="FAIL_CURRENT_NATIVE_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        try:
            if before is not None:
                after = census(args.parent_build, expected)
                dump(output / "parent-after.json", after)
                need(before == after, "all527 complete parent bytes/modes/physical identities unchanged")
                report["whole527_parent_unchanged"] = True
            for path, wanted in report["inputs"].items():
                need(read(Path(path))[1] == wanted, "every bound producer/input unchanged")
            report["all_inputs_unchanged"] = True
        except BaseException as error:
            report.update(status="FAIL_CURRENT_NATIVE_BUILD", custody_error=str(error))
            raise
        finally:
            save()
    print(json.dumps({key: report[key] for key in ("status", "functions", "units", "native", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
