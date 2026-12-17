#!/usr/bin/env python3
"""Check complete2506 admission and reject six mismatched identity/inverse inputs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    if path.read_bytes() != raw:
        raise ValueError("complete admission-control source unchanged")
    return result


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-admission", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    adapter = load(HERE / "adapter.py", "layout_successor_admission_controls")
    adapter.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "run controls with Python -I -S -B and assertions enabled")
    native = adapter.native_module(args.source_admission)
    native_hash = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
    admitted = native.bind(args.runtime, args.build_report, native.SOURCE, native_hash)
    clone = load(ROOT / "tools/current_runtime/rankn_clone_autograd_v1/compose.py",
                 "layout_successor_original_inverse_controls")
    source = args.source_admission.with_name("aggregate.hepta").read_bytes()
    parent = admitted["original2484_complete_build"]["source_sha256"]
    before_sources = {str(path.relative_to(ROOT)):identity(path.read_bytes()) for path in adapter.source_paths()}
    results = []

    def rejected(name, operation, message, raw=None):
        try:
            operation()
        except (ValueError, AssertionError) as error:
            adapter.need(message in str(error), "exact intended admission refusal: " + name)
            results.append(dict(name=name, status="REJECTED", exception=type(error).__name__,
                                message=str(error), candidate=None if raw is None else identity(raw)))
        else:
            raise ValueError("unadmitted control was accepted: " + name)

    rejected("wrong-complete-source-identity",
             lambda:native.bind(args.runtime, args.build_report, "0" * 64, native_hash),
             "exact composed2506 source and native identities")
    rejected("wrong-complete-native-identity",
             lambda:native.bind(args.runtime, args.build_report, native.SOURCE, "0" * 64),
             "exact composed2506 source and native identities")
    candidate = source + b"\n"
    rejected("extra-nonfunction-trailing-byte", lambda:clone.inverse(candidate, parent),
             "exact module suffix including all non-function bytes", candidate)
    funcs = clone.functions(source)
    command = funcs["command"]
    changed = command.replace(b'"value":60020}', b'"value":60022}', 1)
    adapter.need(changed != command, "one actual clone command selector changed")
    candidate = source.replace(command, changed, 1)
    rejected("changed-complete-clone-wrapper", lambda:clone.inverse(candidate, parent),
             "exact outer extension wrapper: command", candidate)
    candidate = source.replace(b"fn rankn_clone_ad_previous_command(",
                               b"fn rankn_clone_ad_previous_command_removed(", 1)
    adapter.need(candidate != source, "one complete retained fallback renamed")
    rejected("missing-retained-original-wrapper", lambda:clone.inverse(candidate, parent),
             "retained complete prior body: command", candidate)
    name = next(name for name in funcs if name.startswith("stridedlayout60021_"))
    original = funcs[name]
    changed = re.sub(rb'"value":([0-9]+)', lambda match:b'"value":' + str(int(match[1]) + 1).encode(),
                     original, count=1)
    adapter.need(changed != original, "one inherited60021 scalar changed")
    candidate = source.replace(original, changed, 1)
    rejected("changed-inherited60021-function", lambda:clone.inverse(candidate, parent),
             "entire parent source byte inverse", candidate)
    adapter.need({str(path.relative_to(ROOT)):identity(path.read_bytes()) for path in adapter.source_paths()}
                 == before_sources and args.source_admission.with_name("aggregate.hepta").read_bytes() == source,
                 "all original and successor producer/source bytes remain unchanged")
    report = dict(schema="heptatorch.rankn-layout-protocol-successor.admission-controls.v1",
        status="PASS_EXACT2506_BINDING_AND_SIX_REFUSALS", build=admitted, controls=results,
        original_producer_files=before_sources, native_executed=False, torch_executed=False,
        original_files_modified=False, qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=report["status"], controls=len(results), native_executed=False)))


if __name__ == "__main__":
    main()
