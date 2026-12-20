"""Execute the local to_command proof with complete immutable input custody."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import stat
import sys
import time
import traceback
import types


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    copies = args.output / "complete-inputs"
    copies.mkdir()
    inputs = {}
    start = time.monotonic()
    here = Path(__file__).resolve().parent

    def read(path):
        path = Path(path).absolute()
        first = path.stat()
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            raw = stream.read()
            last_open = os.fstat(stream.fileno())
        last = path.stat()
        assert stat.S_ISREG(first.st_mode) and physical(first) == physical(opened) == physical(last_open) == physical(last)
        assert len(raw) == first.st_size
        return raw, physical(last)

    def bind(path, pin=None):
        path = Path(path).absolute()
        raw, identity = read(path)
        got = dict(bytes=len(raw), sha256=digest(raw),
                   mode=stat.S_IMODE(identity[2]), physical=identity)
        assert pin is None or got["sha256"] == pin
        key = str(path)
        if key in inputs:
            assert got == {k: inputs[key][k] for k in got}
        else:
            name = "%04d" % len(inputs)
            target = copies / name
            with target.open("xb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            target.chmod(got["mode"])
            inputs[key] = dict(got, stored_as="complete-inputs/" + name)
        return raw

    def module(path, name, expected=None):
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(bind(path, expected), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        return module

    report = dict(schema="heptatorch.clone-release.to-command-execution.v1",
                  native_executed=False, Torch_executed=False,
                  source33_admitted=False, original35_qualified=False, default_promoted=False)
    try:
        bind(Path(__file__).resolve())
        bind(Path(sys.executable).resolve())
        spec = json.loads(bind(args.input_spec))
        api = module(here / "basis" / "api.py", "clone_route_original_api")
        M, C, G, contents = api.load(bind)
        original = module(here / "historical-modules" / "to_command_ng.py", "clone_route_original_NG")
        current = module(here / "to_command_clone.py", "clone_route_actual")
        sources = {}
        for key in ("actual", "ng", "previous", "canonical"):
            row = spec["sources"][key]
            raw = bind(row["path"], row["sha256"])
            assert len(raw) == row["bytes"]
            sources[key] = raw
        result = current.prove(sources["actual"], sources["ng"], sources["previous"],
                               sources["canonical"], C, original)
        report.update(status="PASS_LOCAL_ORIGINAL_DTYPE_TO_COMMAND", proof=result,
                      original_locked_basis_members=len(contents),
                      original_route_helper_sha256=digest(contents["basis/command_routes.py"]))
    except BaseException as error:
        report.update(status="FAIL", error=repr(error), traceback=traceback.format_exc())
    try:
        final = {}
        for path, row in inputs.items():
            raw, identity = read(path)
            assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
            assert identity == row["physical"]
            stored = args.output / row["stored_as"]
            stored_raw, stored_identity = read(stored)
            assert stored_raw == raw and stat.S_IMODE(stored_identity[2]) == row["mode"]
            final[path] = dict(bytes=len(raw), sha256=digest(raw), physical=identity,
                               stored_as=row["stored_as"], stored_physical=stored_identity)
        report.update(all_input_bytes_modes_and_physical_identities_unchanged=True,
                      all_complete_input_copies_verified=True, input_final_readback=final)
    except BaseException as error:
        report.update(status="FAIL", final_readback_error=repr(error),
                      all_input_bytes_modes_and_physical_identities_unchanged=False)
    report.update(elapsed_seconds=time.monotonic() - start, inputs=inputs,
                  argv=sys.argv, python_executable=sys.executable, python_version=sys.version,
                  full_pytorch_rewrite_complete=False)
    data = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with (args.output / "report.json").open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    summary = dict(status=report["status"], elapsed_seconds=report["elapsed_seconds"],
                   report=dict(bytes=len(data), sha256=digest(data)), inputs=len(inputs),
                   all_inputs_unchanged=report["all_input_bytes_modes_and_physical_identities_unchanged"],
                   source33_admitted=False, original35_qualified=False, default_promoted=False)
    if "proof" in report:
        summary.update(actual_route_cases=report["proof"]["actual_routes"]["cases"],
                       selector_cases=report["proof"]["selector"]["cases"],
                       original_NG_cases=report["proof"]["unchanged_original_NG_proof"]["cases"],
                       historical_cases=report["proof"]["unchanged_original_NG_proof"]["original_helper_proof"]["cases"],
                       negative_controls=len(report["proof"]["negative_controls"]))
    if "error" in report:
        summary["error"] = report["error"]
    with (args.output / "summary.json").open("x") as stream:
        json.dump(summary, stream, sort_keys=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    print(json.dumps(summary, sort_keys=True))
    return int(report["status"] == "FAIL")


if __name__ == "__main__":
    raise SystemExit(main())
