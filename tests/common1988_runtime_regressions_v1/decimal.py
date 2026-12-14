#!/usr/bin/env python3
"""Execute the unchanged complete decimal/parser controls and raw replay on common1988."""
import argparse
import json
from pathlib import Path
import random
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admission as a


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=a.ROOT)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated entire original parser/control gate and replay")
    root, binary, build_report = (p.resolve(strict=True) for p in
                                  (args.repository, args.binary, args.build_report))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    active = None
    report = dict(schema="heptatorch.common1988-regressions.decimal.v1", status="FAIL",
        native_executed=False, torch_reference_required=False, original44_fill_gate_executed=False,
        inherited_native_acceptance=False, full_pytorch_rewrite_complete=False)
    try:
        old = a.pinned(root, a.DECIMAL, "common1988_original_decimal_producer")
        producer_definitions = a.definitions(old)
        support = old.module(old.SUPPORT, "common1988_decimal_original_support")
        support.pin_helpers()
        wire = support.load("tests/differentiable_view_native_review/protocol.py", "common1988_decimal_original_wire")
        observer = support.load("tests/rankn_views/observer.py", "common1988_decimal_original_observer")
        cas_module = support.load("tests/rankn_views/owner_cas.py", "common1988_decimal_original_owner_cas")
        replay = old.module(old.REPLAY, "common1988_decimal_original_replay")
        originals, original_admission = old.definitions(old.MATRIX, ("corpus", "parse_checks"),
            dict(random=random, struct=struct, q=support, a=types.SimpleNamespace(s=support)))
        wrappers, wrapper_admission = old.definitions(old.WRAPPER, ("ReplayRun",), dict(types=types))
        parsed_checks = originals["parse_checks"]
        bound = a.bind(root, build_report, binary)
        selected_sources = a.current_inventory(root)
        paths = set(old.PINS) | set(support.PINS) | set(selected_sources)
        source_files = old.retain(output, paths)
        a.need(all(source_files[name] == value for name, value in selected_sources.items()),
               "complete current selected producer snapshot")
        a.save(output / "admission.json", dict(matrix=original_admission, replay_wrapper=wrapper_admission,
            inherited_decimal_producer=dict(path=a.DECIMAL, sha256=a.PINS[a.DECIMAL]),
            changed_dependency="current build admission only",
            current_build_reader=dict(path=a.BUILD, sha256=a.PINS[a.BUILD]),
            original_corpus_and_parse_checks_unchanged=True,
            original_native_transport_owner_reader_and_replay_unchanged=True,
            original_python_source_edits=0, reference_required=False,
            scope="Entire original 13206/272/12 parser/control subset, with complete physical replay"))
        a.save(output / "inputs.json", dict(build=bound, sources=source_files,
            binary=str(binary), build_report=str(build_report), expected=old.EXPECTED))
        cas = cas_module.Writer(output / "owner-cas")
        active = support.Run(binary, output / "parse", cas, wire, observer)
        report["native_executed"] = True
        active.call([], label="initialize")
        result = parsed_checks(active)
        a.need(result == old.EXPECTED, "entire original valid13206, invalid272, format12 and controls")
        session = dict(active.finish(), name="parse")
        active = None
        reader = cas_module.Reader(output / "owner-cas")
        replayed = wrappers["ReplayRun"](replay, output / "parse", bound, reader, observer, session)
        replayed.call([], label="initialize")
        a.need(parsed_checks(replayed) == result, "every unchanged original parser/control predicate replays")
        replayed.finish()
        cas_root = output / "owner-cas"
        a.need(reader.used_owners == {p.stem for p in (cas_root / "owners").glob("*.json")}
               and reader.used_blocks == {p.stem for p in (cas_root / "blocks").glob("*.gz")},
               "all original complete Owner manifests and blocks consumed")
        a.need(cas.report()["actual_observations"] == session["owner_observations"],
               "every actual physical observation accounted for")
        a.need(a.bind(root, build_report, binary) == bound
               and a.current_inventory(root) == selected_sources,
               "entire actual ELF, source, ancestry, build and adapter sources unchanged")
        old.retain(output, paths, source_files)
        a.preserved(old, producer_definitions)
        a.need("torch" not in sys.modules, "original native controls and replay never imported Torch")
        report.update(status="PASS_COMMON1988_ORIGINAL_DECIMAL_PARSER_CONTROL_AND_COMPLETE_PHYSICAL_REPLAY",
            source_sha256=a.SOURCE_SHA, native_sha256=a.NATIVE_SHA, functions=1988,
            parsed=result, session=session, owner_cas=cas.report(), build=bound,
            original_matrix_sha256=old.PINS[old.MATRIX],
            original_definitions_unchanged=["corpus", "parse_checks", "ReplayRun"],
            original_decimal_producer_functions_preserved=True,
            complete_original_wire_and_owner_records_replayed=True,
            owner_manifests=len(reader.used_owners), owner_blocks=len(reader.used_blocks),
            source_files=source_files, torch_imported=False, full_autograd=False)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        if active is not None:
            try:
                active.failure()
            except BaseException:
                report["cleanup_error"] = traceback.format_exc()
    finally:
        a.save(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], report=str(output / "report.json")), sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_COMMON1988_ORIGINAL_DECIMAL_PARSER_CONTROL_AND_COMPLETE_PHYSICAL_REPLAY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
