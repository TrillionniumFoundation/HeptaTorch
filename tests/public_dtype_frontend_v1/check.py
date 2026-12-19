#!/usr/bin/env python3
"""Check the normal public-entry source and exact original comparison adapters."""
import argparse
import ast
import hashlib
import importlib.util
import json
import marshal
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, reason):
    if not ok:
        raise ValueError("public dtype source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    raw = Path(path).read_bytes()
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "loaded complete source remains unchanged")
    return value


def check(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "the fixed isolated CPython source checker")
    legacy = args.legacy_root.resolve(strict=True)
    contract_path = ROOT / "tools/public_dtype_frontend_v1/source-contract.json"
    raw_contract = contract_path.read_bytes()
    contract = json.loads(raw_contract)
    need(contract["schema"] == "heptatorch.public-dtype-frontend.source.v1"
         and contract["original_source_commit"] == "670904d2fa16aa29a18d986ae4f2b7d1a0842bf4"
         and contract["original_upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548"
         and contract["complete_original_workflow_steps"] == 27
         and contract["new_owned_processes"] == 6 and contract["seconds_per_owned_process"] == 180
         and contract["old_global_gates_reclassified"] is False,
         "complete frozen public-entry scope and inherited process limits")
    current, inherited = {}, {}
    for relative, expected in contract["production_files"].items():
        path = ROOT / relative
        raw = path.read_bytes()
        need(identity(raw) == expected, "whole current source: " + relative)
        if relative.endswith(".py"):
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        current[relative] = identity(raw)
    for relative, expected in contract["original_files"].items():
        path = legacy / relative
        raw = path.read_bytes()
        need(identity(raw) == expected, "whole original source: " + relative)
        inherited[relative] = identity(raw)
    route = module(HERE / "route.py", "public_dtype_source_route")
    ledger = json.loads((HERE / "reader-edits.json").read_bytes())
    need(set(ledger) == {"arguments", "objects"}, "only two exact process-argv receiving edits")
    reader_rows = {}
    for kind in ("arguments", "objects"):
        changed, proof = route.derived_reader(legacy, kind)
        record = ledger[kind]
        original = record["complete_original"].encode("ascii")
        new = record["complete_current"].encode("ascii")
        before, after = record["before"].encode("ascii"), record["after"].encode("ascii")
        need(original.replace(before, after) == new
             and new.replace(after, before) == original
             and identity(original) == record["original"] and identity(new) == record["current"]
             and record["after"] == (
                 '_public_entry_argv("arguments", capture.ROOT, library.parent, directory, full=False)'
                 if kind == "arguments" else
                 '_public_entry_argv("objects", capture.ROOT, library.parent, directory, full=True)'),
             "whole original comparison predicates preserved outside the explicit command expression")
        reader_rows[kind] = proof
    pending = json.loads((ROOT / "heptatorch/profiles/public_dtype_object_v1.json").read_bytes())
    need(pending["activation"] is None and pending["artifacts"] is None,
         "the source package has no fabricated binary qualification")
    public = route.import_public(ROOT)
    untouched = {}
    for kind, key in (("arguments", "capture"), ("objects", "object_capture")):
        original, _ = route.original(legacy, key)
        routed = route.route_observer(legacy, kind, public, legacy, [])
        need(marshal.dumps(original.run.__code__) == marshal.dumps(routed.run.__code__),
             "every original observation CodeType field is unchanged")
        untouched[kind] = identity(marshal.dumps(routed.run.__code__))
    with tempfile.TemporaryDirectory(prefix="heptatorch-dtype-pending-") as raw_directory:
        directory = Path(raw_directory)
        try:
            public.load_dtype(directory, receipts=directory / "receipts")
        except RuntimeError as error:
            need(str(error) == "HeptaTorch dtype profile: runtime is pending; install the source-owned qualified dtype runtime first",
                 "the explicit pending profile remains an honest public failure")
        else:
            raise AssertionError("pending source profile unexpectedly loaded native code")
        need(list(directory.iterdir()) == [], "the pending guard runs before creating native receipt paths")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no candidate or reference Torch module is loaded by source checking")
    for relative, expected in current.items():
        need(identity((ROOT / relative).read_bytes()) == expected, "all current whole source remains unchanged")
    for relative, expected in inherited.items():
        need(identity((legacy / relative).read_bytes()) == expected, "all original whole source remains unchanged")
    result = dict(schema="heptatorch.public.dtype-source-admission.v1",
        status="PASS_PUBLIC_DTYPE_ENTRY_SOURCE_ONLY",
        complete_current_sources=current, complete_original_sources=inherited,
        source_contract=identity(raw_contract), complete_reader_derivations=reader_rows,
        original_observer_run_code=untouched, pending_native_load_refused=True,
        original_comparison_assertions_unchanged=True, original_source_files_modified=False,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original_application_executed=False, public_application_executed=False,
        full_frontend_qualified=False, acceptance_registry_changed=False)
    raw = (json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh source receipt")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(raw)
    need(output.read_bytes() == raw, "complete source receipt readback")
    print(json.dumps(dict(status=result["status"], whole_current_sources=len(current),
        whole_original_sources=len(inherited), actual_native_executed=False), sort_keys=True), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return check(parser.parse_args())


if __name__ == "__main__":
    main()
