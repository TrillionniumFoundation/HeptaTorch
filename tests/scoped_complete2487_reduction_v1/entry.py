#!/usr/bin/env python3
"""Wrap complete original I64 mains without replacing any numerical or Owner predicate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("reduction_original_entry_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def inventory(root):
    root = Path(root)
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise AssertionError("ordinary immutable retained evidence")
        if path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(chunk)
            result[str(path.relative_to(root))] = dict(bytes=path.stat().st_size, sha256=digest.hexdigest(),
                                                       mode=path.stat().st_mode & 0o7777)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--family", choices=("all", "dim", "multi"), required=True)
    parser.add_argument("--entry", choices=("native", "replay", "resources", "resources-replay",
                                           "controls", "controls-replay"), required=True)
    for key in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    source = load("sources")
    proof = source.check()
    binder = load("build_binding")
    binary = args.binary.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    context = binder.context(binary.parent.parent)
    view = context["bind_build"](build_report, binary)
    adapter = load("i64")
    source.live_code(adapter, HERE / "i64.py")
    program, producer = adapter.program(args.family, args.entry, context)
    path = Path(program.__file__)
    output = args.output.resolve()
    native_entry = args.entry in ("native", "resources", "controls")
    reference = args.reference.resolve(strict=True)
    old = sys.argv
    before = None
    original_native = None
    if native_entry:
        source.need(not output.exists(), "fresh original native evidence directory")
        arguments = [str(path), "--binary", str(binary), "--build-report", str(build_report),
                     "--reference", str(reference), "--output", str(output)]
    else:
        source.need(args.native is not None, "pure replay receives actual original native evidence")
        original_native = args.native.resolve(strict=True)
        admission = json.loads((original_native / "i64-entry-admission.json").read_text())
        expected_entry = {"replay": "native", "resources-replay": "resources", "controls-replay": "controls"}[args.entry]
        source.need(admission["status"] == "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487"
                    and admission["family"] == args.family and admission["entry"] == expected_entry
                    and admission["build"] == view and admission["complete_source_proof"] == proof
                    and admission["native_executed"] is True, "whole actual original native program admitted on the same current image")
        before = inventory(original_native)
        output.mkdir(parents=True, exist_ok=False)
        arguments = [str(path), "--native", str(original_native), "--output", str(output / "report.json")]
        if args.entry != "resources-replay":
            arguments += ["--reference", str(reference)]
    record = None
    try:
        sys.argv = arguments
        program.main()
        original_report = json.loads((output / "report.json").read_text())
        source.live_body(program, source.virtual(args.family + "-" + args.entry)[0]
                         if args.family + "-" + args.entry in proof["original_I64_virtual_entries"]
                         else path.read_bytes(), path)
        source.need(source.check() == proof and source.fact(binary)["sha256"] == view["native_sha256"],
                    "whole original producers and actual complete-scoped2487 image unchanged")
        context["inputs"].recheck()
        if before is not None:
            source.need(before == inventory(original_native), "pure original replay changes no native evidence bytes or modes")
        record = dict(status="PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
            family=args.family, entry=args.entry, build=view,
            full_receiving_build=context["current"], complete_receiving_admission=context["inverse"],
            cold_pair=context["cold"], complete_inputs=proof["complete_inputs"],
            complete_receiving_physical_admissions=context["complete_physical_admissions"],
            complete_physical_admissions_retained=True,
            physical_stat_fields_are_host_local=True,
            complete_source_proof=proof, complete_original_producer=producer,
            original_output_report=original_report, original_output_identity=source.fact(output / "report.json"),
            native_executed=native_entry, pure_replay=not native_entry,
            original_evidence_inventory=before,
            original_evidence_unchanged=(before is not None),
            old_image_qualification_transferred=False)
        (output / "i64-entry-admission.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        print(json.dumps(dict(status=record["status"], family=args.family, entry=args.entry,
                              original_status=original_report["status"], native_executed=native_entry), sort_keys=True))
    except BaseException:
        output.mkdir(parents=True, exist_ok=True)
        failure = dict(status="FAIL_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
                       family=args.family, entry=args.entry, producer=producer,
                       complete_source_proof=proof, build=view, traceback=traceback.format_exc())
        (output / "entry-failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        sys.argv = old
        if output.exists():
            source.retain(output, proof)


if __name__ == "__main__":
    main()
