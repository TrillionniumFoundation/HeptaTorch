#!/usr/bin/env python3
"""Actual native public-write protocol and ownership probes; no numerical oracle."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
ELF = "0b48430055a63780ecadce8044844615ce7b2c7cad200f950c1c761e203826aa"
SOURCE = "86a3f784a62bce204292550267720ae9ab2077222bc7ee89ec3398ad13c6a6f3"
POPULATION = "2938d3e0b3236a487294e69105c8d5fb74ec4c08ab6456a52463b2f57f66f957"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def identity(path):
    data = Path(path).read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated unoptimized pure-Python controller")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    support = load(ROOT / "tests/rankn_expand_v1/run.py", "write_public_original_owner")
    fixtures = load(ROOT / "tests/rankn_triangle_write_v1/cases.py", "write_public_frozen_inputs")
    frontend = load(ROOT / "tools/current_runtime/triangle_write_pytorch_v1/client.py", "write_public_entry")
    selected = [row for row in fixtures.cases() if len(row["input"]["shape"]) == 2 and row["diagonal"] == 0
        and ((row["category"] == "layout-diagonal" and row["source_layout"] == "contiguous"
              and row["destination_layout"] == "contiguous")
             or (row["category"] == "alias-out" and row["alias"] == "identity-view")
             or row["category"] == "inplace-retained-view")]
    need(len(selected) == 48 and fixtures.digest(selected) == POPULATION,
         "predefined 48 protocol recipes selected before native execution")
    (output / "population.json").write_text(fixtures.canonical(selected) + "\n")
    inputs = {str(Path(__file__).resolve()): identity(__file__)}
    visited = set()

    def source_inputs(module):
        if id(module) in visited:
            return
        visited.add(id(module))
        file = getattr(module, "__file__", None)
        if file is not None and Path(file).resolve().is_relative_to(ROOT):
            inputs[str(Path(file).resolve())] = identity(file)
        for value in vars(module).values():
            if isinstance(value, types.ModuleType):
                source_inputs(value)

    for module in (support, fixtures, frontend):
        source_inputs(module)
    build_path = args.build_report.resolve(strict=True)
    runtime = args.runtime.resolve(strict=True)
    recheck = ROOT / "tools/current_runtime/rankn_triangle_write_v1/recheck.py"
    command = [sys.executable, "-I", "-S", "-B", str(recheck),
               "--build-report", str(build_path), "--output", str(output / "build-read.json")]
    checked = subprocess.run(command, capture_output=True)
    (output / "build-read.stdout").write_bytes(checked.stdout)
    (output / "build-read.stderr").write_bytes(checked.stderr)
    need(checked.returncode == 0, "complete unchanged paired native build readback")
    need(identity(runtime)["sha256"] == ELF, "exact initial cold-built native write image")
    build = json.loads(build_path.read_bytes())
    need(build["source"]["sha256"] == SOURCE, "exact initial write source")
    inputs[str(build_path)] = identity(build_path)
    inputs[str(runtime)] = identity(runtime)
    run = support.Runner(runtime, output, owner_cas=True)
    original_exchange = run.session.exchange
    captured = {}

    def trace(raw):
        response = original_exchange(raw)
        captured.update(request=raw, response=response)
        return response

    run.session.exchange = trace
    call_context = {}

    def exchange(raw):
        need(type(raw) is bytes and len(raw) == 96, "complete actual public request")
        words = struct.unpack_from("<8Q", raw, 32)
        need(raw == support.wire.packet([words]), "exact native wire request with no extra payload")
        replies = run.call([words], call_context["label"], call_context["status"])
        need(captured["request"] == raw, "public request is the actual recorded native request")
        status, actual_replies = support.wire.parse(captured["response"])
        need(status == call_context["status"] and actual_replies == replies,
             "public decoder receives every byte of the original native response")
        return captured["response"]

    api = frontend.WriteSession(exchange)
    report = dict(schema="heptatorch.triangle-write.public-native-probe48.v1", status="RUNNING",
        population_sha256=POPULATION, source_sha256=SOURCE, native_sha256=ELF,
        actual_native_executed=True, actual_torch_executed=False,
        numerical_differential_qualified=False, full_pytorch_rewrite_complete=False, cases=[])
    try:
        for row in selected:
            label = row["id"]
            root = run.call([support.create(row["input"])], label + ":create")[0]["value"]
            source, owned, active = root, [root], [root]
            if row["source_retained_view"]:
                source = run.call([support.expand(root, [-1] * len(row["input"]["shape"]))],
                                  label + ":source-view")[0]["value"]
                run.call([(147, 1, 5, root)], label + ":release-source-root")
                owned.append(source)
                active = [source]
            if row["alias"] == "separate":
                destination = run.call([support.create(row["destination"])], label + ":destination")[0]["value"]
                owned.append(destination)
                active.append(destination)
            elif row["alias"] == "identity-view":
                destination = run.call([support.expand(source, [-1] * len(row["input"]["shape"]))],
                                       label + ":destination-view")[0]["value"]
                owned.append(destination)
                active.append(destination)
            else:
                need(row["alias"] == "same-object", "only the three predefined protocol Storage relationships")
                destination = source
            before = run.memory(label + ":before-public-write")
            before.population(owned, active)
            source_before, destination_before = before.tensor(source), before.tensor(destination)
            source_object = api.tensor(source)
            destination_object = source_object if source == destination else api.tensor(destination)

            def invoke():
                if row["mode"] == "inplace":
                    method = source_object.tril_ if row["action"] == 1 else source_object.triu_
                    return method(row["diagonal"])
                method = frontend.tril if row["action"] == 1 else frontend.triu
                return method(source_object, row["diagonal"], out=destination_object)

            call_context.update(label=label + ":public-write", status=0)
            returned = invoke()
            need(returned is destination_object and returned.native_handle == destination,
                 "actual public write returns exactly the existing Python destination object")
            after = run.memory(label + ":after-public-write")
            after.population(owned, active)
            source_after, destination_after = after.tensor(source), after.tensor(destination)
            need(destination_after["version"] == destination_before["version"] + 1,
                 "native destination Version increments once")
            need(all(destination_before[key] == destination_after[key] for key in
                     ("dtype", "shape", "strides", "offset", "storage", "version_handle")),
                 "existing destination identities and geometry remain unchanged")
            if row["alias"] == "separate":
                need(source_before == source_after, "separate source remains unchanged by the actual write")
            else:
                need(source_after["version"] == source_before["version"] + 1
                     and source_after["version_handle"] == destination_after["version_handle"],
                     "actual alias write increments the shared Version")
            success_identity = dict(request=hashlib.sha256(captured["request"]).hexdigest(),
                                    response=hashlib.sha256(captured["response"]).hexdigest())
            run.call([(147, 1, 5, value) for value in active], label + ":release")
            run.memory(label + ":all-reclaimed").population([], [])
            call_context.update(label=label + ":public-stale-write", status=1)
            try:
                invoke()
            except frontend.WriteTransportError as exc:
                need(exc.status == 1, "actual stale native write status reaches the public caller")
            else:
                raise ValueError("stale public write returned an object")
            report["cases"].append(dict(id=label, mode=row["mode"], action=row["action"],
                returned_original_destination=True, no_additional_native_retain=True,
                shared_version_checked=True, stale_native_error=1, complete_stale_owner_rollback=True,
                original_success_frames=success_identity,
                source_before=source_before, destination_before=destination_before,
                source_after=source_after, destination_after=destination_after))
        need(all(identity(path) == expected for path, expected in inputs.items()),
             "all complete probe sources and original image/build remain unchanged")
        report.update(status="PASS_ACTUAL_NATIVE_PUBLIC_WRITE_PROTOCOL48", cases_count=len(selected),
            successful_public_calls=len(selected), stale_public_errors=len(selected),
            frames=run.calls, owner_snapshots=run.owners, complete_owner_rollbacks=run.rollbacks,
            source_inputs=inputs, build_read=identity(output / "build-read.json"))
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_NATIVE_PUBLIC_WRITE_PROTOCOL48", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        run.finish()
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "cases_count", "frames", "owner_snapshots", "complete_owner_rollbacks")}))


if __name__ == "__main__":
    main()
