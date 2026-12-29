#!/usr/bin/env python3
"""Execute all original case792 Owner-model controls on an integrated source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import resource
import signal
import sys
import time
import traceback
import types
import zlib


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--request", type=Path, required=True)
    args = p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    started = time.monotonic()
    request_raw = args.request.read_bytes()
    q = json.loads(request_raw)
    out = Path(q["output"])
    out.mkdir(parents=True, exist_ok=False)
    inputs = {}
    def read(row):
        path = Path(row["path"])
        need(not path.is_symlink() and path.is_file(), "regular original model input")
        raw = path.read_bytes()
        need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "whole input pin " + str(path))
        inputs[str(path)] = row
        return raw
    def put(name, raw):
        target = out / name
        with target.open("xb") as f:
            f.write(raw)
        need(target.read_bytes() == raw, "whole output readback")
        return {"path": str(target), **pin(raw)}
    def module(name, row):
        raw = read(row)
        m = types.ModuleType(name)
        m.__file__ = row["path"]
        exec(compile(raw, m.__file__, "exec"), m.__dict__)
        return m, raw
    put("REQUEST.json", request_raw)
    phase = "complete source readback"
    model_module = None
    try:
        need(read(q["controller"]) == Path(__file__).read_bytes(), "executing pinned model controller")
        index = json.loads(read(q["source_index"]))
        source = {}
        for group, count in (("source82", 82), ("client14", 14), ("canonical_client14", 14)):
            need(len(index[group]) == count, "full original group population")
            for name, row in index[group].items():
                raw = read(row)
                if group == "source82":
                    source[name] = raw
        controls = json.loads(read(q["original_controls"]))
        need(controls["model"]["sha256"] == "4afb8f2672a51e6f3eac289520be232ec26d95e6eaef7b36b086cea67414b82d",
             "unchanged complete original V6 Owner model")
        builder, _ = module("model_complete_builder", index["source82"]["tools/current_runtime/build.py"])
        parsed = builder.parse_source(source["tools/current_runtime/source/runtime.hepta"])
        contexts = {"runtime": parsed}
        exports = {}
        for tag in ("owners", "rng03"):
            unit = builder.parse_source(source["tools/current_runtime/source/units/" + tag + ".hepta"], unit=True)
            contexts[tag] = unit
            for name in unit["exports"]:
                need(name not in exports, "unique original support export")
                exports[name] = tag
        def resolve(context, name):
            if name in contexts[context]["definitions"]:
                return context
            if name in exports:
                return exports[name]
            need(name in parsed["definitions"], "resolved complete HIA callee")
            return "runtime"
        functions, relations = {}, []
        pattern = re.compile(r'(\{"function"\s*:\s*")([A-Za-z_][A-Za-z_0-9]*)("\})')
        for context, unit in contexts.items():
            for name, raw in unit["definitions"].items():
                alias = context + "__" + name
                before = raw.decode()
                edges = {n.decode(): resolve(context, n.decode()) for n in builder.CALL.findall(raw)}
                after = re.sub(r"^fn " + re.escape(name) + r"\(", "fn " + alias + "(", before, count=1)
                after = pattern.sub(lambda m: m[1] + edges[m[2]] + "__" + m[2] + m[3], after)
                reverse = {c + "__" + n: n for n, c in edges.items()}
                undone = re.sub(r"^fn " + re.escape(alias) + r"\(", "fn " + name + "(", after, count=1)
                undone = pattern.sub(lambda m: m[1] + reverse[m[2]] + m[3], undone)
                need(undone == before and alias not in functions, "complete namespace inverse")
                functions[alias] = after
                relations.append({"alias": alias, "context": context, "name": name,
                                  "before": pin(raw), "after": pin(after.encode()),
                                  "whole_before_utf8": before,
                                  "calls": [{"context": edges[n], "name": n} for n in sorted(edges)]})
        phase = "original lexical and complete Owner controls"
        vm, vm_raw = module("c32_integrated_original_vm", controls["derived_vm"])
        lexical, _ = module("c32_integrated_original_lexical", controls["lexical"])
        model_module, _ = module("c32_integrated_original_model", controls["model"])
        boundary = lexical.boundary(vm_raw)
        lexical.install(vm, vm_raw, "C32-integrated-case792-full-owner")
        model = model_module.verify(vm, functions, relations, read(controls["case792"]))
        lexical_proof = lexical.finish()
        for row in list(inputs.values()):
            read(row)
        proof = enc({"schema": "r47.complex32-native-integration.owner-model-proof.v1",
                     "source_index": q["source_index"], "original_controls": q["original_controls"],
                     "model": model, "lexical": {"boundary": boundary, "complete": lexical_proof},
                     "complete_namespace_inverse": [{k:v for k,v in row.items() if k != "whole_before_utf8"}
                                                    for row in relations],
                     "inputs": inputs, "native_executed": False, "complete_SOURCE_admission": None})
        packed = zlib.compress(proof, 6)
        need(zlib.decompress(packed) == proof, "complete proof compression inverse")
        proof_pin = put("COMPLETE_PROOF.json.zlib", packed)
        report = {"schema": "r47.complex32-native-integration.owner-model.v1",
                  "status": "PASS_CURRENT_HIA_ORIGINAL_CASE792_OWNER_MODEL",
                  "counts": model["counts"], "source_index": q["source_index"],
                  "proof": {"compressed": proof_pin, "decoded": pin(proof)},
                  "elapsed_seconds": time.monotonic()-started,
                  "original_model_unchanged": True, "all110_readback": True,
                  "inputs": inputs, "native_executed": False, "complete_SOURCE_admission": None}
        put("REPORT.json", enc(report))
        print(json.dumps({k:report[k] for k in ("status", "counts", "elapsed_seconds")}), flush=True)
    except BaseException as error:
        failed = {"status": "FAIL_CURRENT_HIA_OWNER_MODEL", "phase": phase,
                  "type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc(),
                  "model_failure": None if model_module is None else model_module.failure(), "inputs": inputs}
        put("COMPLETE_FAILURE.json.zlib", zlib.compress(enc(failed), 6))
        put("FAILURE.json", enc({k:v for k,v in failed.items() if k != "model_failure"}))
        raise


if __name__ == "__main__":
    main()
