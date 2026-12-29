#!/usr/bin/env python3
"""Diagnose an exact captured release tail on a pinned actual Owner snapshot.

This is a diagnostic model, not a native run or an original-reference proof.
Only the original pinned getw and so_uget readers are projected as in the
existing complete case792 model. All other HIA functions execute unchanged.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import re
import struct
import traceback
import types


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load_module(name, path):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-index", required=True, type=Path)
    p.add_argument("--vm", required=True, type=Path)
    p.add_argument("--native-records", required=True, type=Path)
    p.add_argument("--case-id", type=int, default=805)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    index_raw = a.source_index.read_bytes()
    ix = json.loads(index_raw)
    files = {}
    for group in ("source82", "client14", "canonical_client14"):
        for name, row in ix[group].items():
            raw = Path(row["path"]).read_bytes()
            assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
            if group == "source82":
                files[name] = raw
    B = load_module("original_builder", Path(ix["source82"]["tools/current_runtime/build.py"]["path"]))
    parsed = B.parse_source(files["tools/current_runtime/source/runtime.hepta"])
    contexts = {"runtime": parsed}
    exports = {}
    for tag in ("owners", "rng03"):
        unit = B.parse_source(files["tools/current_runtime/source/units/" + tag + ".hepta"], unit=True)
        contexts[tag] = unit
        for name in unit["exports"]:
            assert name not in exports
            exports[name] = tag
    functions = {}
    pattern = re.compile(r'(\{"function"\s*:\s*")([A-Za-z_][A-Za-z_0-9]*)("\})')
    for context, unit in contexts.items():
        for name, raw in unit["definitions"].items():
            alias = context + "__" + name
            before = raw.decode()
            edges = {}
            for value in B.CALL.findall(raw):
                n = value.decode()
                edges[n] = context if n in unit["definitions"] else exports.get(n, "runtime")
                assert n in contexts[edges[n]]["definitions"]
            after = re.sub(r"^fn " + re.escape(name) + r"\(", "fn " + alias + "(", before, count=1)
            after = pattern.sub(lambda m: m[1] + edges[m[2]] + "__" + m[2] + m[3], after)
            reverse = {c + "__" + n: n for n, c in edges.items()}
            undone = re.sub(r"^fn " + re.escape(alias) + r"\(", "fn " + name + "(", after, count=1)
            undone = pattern.sub(lambda m: m[1] + reverse[m[2]] + m[3], undone)
            assert undone == before
            functions[alias] = after
    V = load_module("original_derived_vm", a.vm)
    primitives = {"runtime__getw": V.PRIMITIVES["getw"], "runtime__so_uget": V.PRIMITIVES["so_uget"]}
    for alias, wanted in primitives.items():
        original = parsed["definitions"][alias.removeprefix("runtime__")]
        assert pin(original) == wanted
    checkpoints = json.loads((a.native_records / "AUTOGRAD_OWNER_CHECKPOINTS.json").read_bytes())
    checkpoint = next(r for r in checkpoints if r["case_id"] == a.case_id and r["label"] == "backward-2-after")
    owner = checkpoint["owner"]
    owner_path = a.native_records / "batches/0000/native/owners" / owner["raw"]
    raw = lzma.decompress(owner_path.read_bytes())
    assert pin(raw) == {"bytes": owner["length"], "sha256": owner["sha256"]}
    events, stack, errors = [], [], []
    class VM(V.VM):
        def __init__(self, value):
            super().__init__(functions, value)
            self.request_body = b""
            self.output = bytearray(256)
        def call(self, name, args):
            stack.append({"function": name, "args": list(args)})
            try:
                if name in primitives and len(args) == 2 and args[0] == 1:
                    self.calls[name] = self.calls.get(name, 0) + 1
                    if name == "runtime__getw":
                        return self.get(args[1])
                    value = 0
                    for i in range(8):
                        at = (139264 + args[1] + i) & ((1 << 64) - 1)
                        assert 0 <= at < len(self.memory)
                        value |= self.memory[at] << (8 * i)
                        self.reads += 1
                    return value
                if name.endswith("__terror"):
                    errors.append(list(stack))
                result = super().call(name, args)
                if any(t in name for t in ("gradient_structure", "leaf_valid", "gradient_valid", "shape_equal", "accumulate", "capture", "retire_gradient", "gradient_reference_retain")):
                    events.append({"function": name, "args": list(args), "result": result})
                return result
            except BaseException:
                if not errors:
                    errors.append(list(stack))
                raise
            finally:
                stack.pop()
    v = VM(raw)
    def call(name, *args):
        return v.call("runtime__" + name, list(args))
    def field(node, offset):
        return call("getw", 1, call("dptr", 1, node) + offset)
    descriptors = []
    for n in range(1, v.physical(8)):
        if field(n, 304) == 1:
            descriptors.append({"node": n, **{str(o): field(n, o) for o in (0, 8, 32, 40, 48, 192, 200, 208, 384, 576)}})
    native = a.native_records / "batches/0000/native"
    censuses = [json.loads(path.read_bytes()) for path in (native / "owners").glob("census-*.json")]
    census = next(value for value in censuses if value["label"] == "case-" + str(a.case_id) + "-after")
    actual_descriptors = {str(n): [field(n, off) for off in range(0, 672, 8)]
                          for n in range(1, v.physical(8)) if field(n, 304) == 1}
    assert actual_descriptors == census["all_live_descriptors84"]
    assert v.physical(8) == census["next_node"]
    frames_raw = (native / "frames.jsonl").read_bytes()
    requests_raw = (native / "requests.frames.bin").read_bytes()
    frames = [json.loads(line) for line in frames_raw.splitlines()]
    cursor, tail = 0, []
    for frame in frames:
        request = requests_raw[cursor:cursor + frame["request"]["bytes"]]
        cursor += len(request)
        assert pin(request) == frame["request"]
        if frame["frame"] > census["frame"]:
            assert request[:8] == b"HTOWNR01" and len(request) == 112
            assert int.from_bytes(request[8:16], "little") == 96
            body = request[16:]
            words = list(struct.unpack("<8Q", body[32:96]))
            tail.append((frame, body, words))
    assert cursor == len(requests_raw)
    report = {"schema": "r47.complex32-rankn.actual-owner-release-model.v1", "source_index": pin(index_raw),
              "owner": owner, "descriptors": descriptors, "census_frame": census["frame"],
              "native_request_capture": pin(requests_raw), "native_frame_capture": pin(frames_raw),
              "native_executed": False, "qualification": None, "operations": []}
    try:
        for frame, body, words in tail:
            before = bytes(v.memory)
            v.request_body = body
            v.output = bytearray(256)
            if words[0] == 147:
                assert words[1:3] == [1, 5] and words[4:] == [0] * 4
                answer = call("rankn_drop_tensor", 1, words[3])
            elif words[0] == 41:
                assert words[2:] == [0] * 6
                answer = call("drop_tensor", 1, words[1])
            elif words[0] == 96:
                assert words[2] == 7 and words[3] in (2, 3) and words[4:] == [0] * 4
                answer = call("native_f32_owned_graph_query_r46_v1", 2, 3, 1, 1, 32, 32, v.physical(8))
                assert bytes(v.memory) == before, "captured life query is read-only"
            else:
                raise AssertionError("unexpected captured tail command")
            row = {"frame": frame["frame"], "request": frame["request"], "command": words,
                   "native_status": frame["status"], "model_result": answer,
                   "error_word": v.physical(0), "owner_before": pin(before),
                   "owner_after": pin(bytes(v.memory))}
            report["operations"].append(row)
            if v.physical(0):
                break
        report.update(error_word=v.physical(0), steps=v.steps, reads=v.reads)
    except BaseException as error:
        report.update(exception={"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()})
    report.update(events=events, error_stacks=errors, calls=v.calls)
    with (a.output / "REPORT.json").open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({k: report.get(k) for k in ("operations", "error_word", "exception", "error_stacks")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
