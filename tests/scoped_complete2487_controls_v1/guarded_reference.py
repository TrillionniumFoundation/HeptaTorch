"""Run one complete original numeric reference under actual private wheel, lock and process custody."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "65c3fe435843cbb473a29314442b1aaa050da969dbc19b164bc98737700804d0"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("complete reference common source")
_spec = importlib.util.spec_from_file_location("scope_reference_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need


def mappings(prefix):
    text = Path("/proc/self/maps").read_text()
    names = set()
    for line in text.splitlines():
        parts = line.split(None, 5)
        if len(parts) == 6 and parts[5].startswith(str(prefix) + "/"):
            need(not parts[5].endswith(" (deleted)"), "no deleted actual private mapped member")
            names.add(parts[5])
    need(any(name.endswith("/torch/lib/libtorch_cpu.so") for name in names),
         "actual original private libtorch_cpu mapped")
    return text, {name: common.identity(name) for name in sorted(names)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "prefix", "wheel", "copied-manifest", "lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and not sys.flags.no_site and sys.version_info[:2] == (3, 12),
         "actual private CPython3.12 -I -B")
    prefix = args.prefix.resolve(strict=True)
    source = args.source.resolve(strict=True)
    wheel = args.wheel.resolve(strict=True)
    lock_path = args.lock.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    output = args.output.absolute()
    need(prefix == Path(sys.prefix) == Path(sys.base_prefix)
         and Path(sys.executable) == prefix / "bin/python3.12"
         and wheel == prefix / "pytorch-reference-wheel.whl"
         and lock_path == prefix / "strict-oracle.lock"
         and source.name == "reference.py" and output == output.resolve(),
         "one actual private interpreter, complete wheel and source")
    need(all(Path(p).is_relative_to(prefix) for p in sys.path),
         "all initial private interpreter paths inside its prefix")
    guard = output.parent / "guard"
    guard.mkdir(parents=True, exist_ok=False)
    source_names = ("cases.py", "reference.py", "snapshot.py", "recipes.jsonl")
    need({p.name for p in source.parent.iterdir()} == set(source_names),
         "complete four-file actual numeric reference package")
    source_before = {n: common.identity(source.parent / n) for n in source_names}
    inputs = common.Inputs()
    for path in (Path(__file__).resolve(), HERE / "common.py", source, manifest, lock_path):
        inputs.read(path)
    helper_path = ROOT / "tests/rankn_expand_v1/reference.py"
    helper = common.load(helper_path, "scope_original_wheel_reference_helper",
                         common.ORIGINAL_PINS[helper_path.relative_to(ROOT).as_posix()])
    inputs.read(helper_path, dict(sha256=common.ORIGINAL_PINS[helper_path.relative_to(ROOT).as_posix()]))
    anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
    anchor = json.loads(inputs.read(anchor_path, dict(sha256=helper.ANCHOR)))
    need(anchor["wheel"]["sha256"] == helper.WHEEL["sha256"]
         and len(anchor["members"]) == 13337, "complete official wheel member anchor")
    inputs.read(ROOT / "compatibility/pytorch-oracle-lock.json",
                dict(sha256=common.ORIGINAL_PINS["compatibility/pytorch-oracle-lock.json"]))
    wheel_before = common.byte_identity(inputs.read(wheel, helper.WHEEL))
    report = dict(schema="heptatorch.scoped-positive64.actual-reference-guard.v1",
        status="FAIL", native_executed=False, source_before=source_before,
        wheel_before=wheel_before, actual_torch_executed=False)
    lock = None
    prior_argv = sys.argv[:]
    try:
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        st = os.fstat(lock.fileno())
        report["lock"] = dict(path=str(lock_path), device=st.st_dev, inode=st.st_ino,
            operation="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "private lock held before Torch import")
        # Load the unmodified physical reference before it adds its own four-file source directory.
        spec = importlib.util.spec_from_file_location("scope_actual_complete_numeric_reference", source)
        actual = importlib.util.module_from_spec(spec)
        exec(compile(inputs.read(source, source_before["reference.py"]), str(source),
                     "exec", dont_inherit=True, optimize=0), actual.__dict__)
        import torch
        need(str(torch.__version__) == helper.VERSION and torch.version.git_version == helper.GIT
             and all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
             "actual exact CPU-only Torch wheel build")
        installed_before = helper.installed_members(torch, anchor)
        common.dump(guard / "installed-before.json", installed_before)
        maps_before, members_before = mappings(prefix)
        (guard / "maps-before.txt").write_text(maps_before)
        report["process"] = dict(pid=os.getpid(), argv=sys.orig_argv,
            executable=str(Path(sys.executable)), prefix=str(prefix),
            python=common.identity(sys.executable), script=common.identity(__file__),
            numeric_script=source_before["reference.py"], python_version=sys.version,
            initial_sys_path=actual.INITIAL_SYS_PATH,
            flags={name:getattr(sys.flags, name) for name in
                   ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode", "optimize")})
        report["mapped_members_before"] = members_before
        sys.argv = [str(source), "--output", str(output)]
        report["actual_torch_executed"] = True
        actual.main()
        installed_after = helper.installed_members(torch, anchor)
        common.dump(guard / "installed-after.json", installed_after)
        maps_after, members_after = mappings(prefix)
        (guard / "maps-after.txt").write_text(maps_after)
        need(installed_after == installed_before, "all original immutable wheel members unchanged")
        need(all(name in members_after and members_after[name] == fact
                 for name, fact in members_before.items()),
             "all original actual private mapped bytes retained")
        report["mapped_members_after"] = members_after
        report["source_after"] = {n:common.identity(source.parent / n) for n in source_names}
        report["wheel_after"] = common.identity(wheel)
        need(report["source_before"] == report["source_after"]
             and report["wheel_before"] == report["wheel_after"],
             "every complete numeric source and official wheel unchanged")
        report.update(status="PASS_COMPLETE_ACTUAL_REFERENCE_WITH_ORIGINAL_WHEEL_LOCK_AND_MAPS",
            numeric_report=common.identity(output / "report.json"),
            observations=common.identity(output / "observations.jsonl"),
            complete_inputs=inputs.recheck(), immutable_installed_members=12567,
            artifacts={name:common.identity(guard / name) for name in
                       ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")})
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        sys.argv[:] = prior_argv
        common.dump(guard / "report.json", report)
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
