#!/usr/bin/env python3
"""Run complete current HIA on a pinned actual pre-backward Owner snapshot.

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
    p.add_argument("--case-id", type=int, required=True)
    p.add_argument("--control", default="valid", choices=("valid","grad_enabled","rank65","requires2","kind_mismatch","view_without_row","storage_missing","storage_offset","unrelated_dtype"))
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
    checkpoint = next(r for r in checkpoints if r["case_id"] == a.case_id and r["label"] == "backward-0-before")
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
                if any(t in name for t in ("gradient_structure", "leaf_valid", "gradient_valid", "shape_equal", "accumulate", "capture", "retire_gradient", "gradient_reference_retain", "audit")):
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
    output_node = next(d["node"] for d in descriptors if d["40"] == 43)
    source_node = next(d["node"] for d in descriptors if d["576"] == 13 and d["32"] == 1 and d["40"] == 0)
    selected_node = source_node if a.case_id in (2874,2876) else output_node
    # Native checkpoint was captured after the failed fill and client context
    # cleanup. Re-enter that exact no-grad mode for the operation under test.
    no_grad = 1
    v.word(4080, 1)
    mutations = []
    fields = {"rank65": (0, 65), "requires2": (32, 2),
              "kind_mismatch": (40, 64162), "view_without_row": (664, 1),
              "storage_missing": (216, 0), "storage_offset": (232, (1 << 64) - 1)}
    if a.control == "grad_enabled":
        v.word(4080, 0)
        no_grad = 0
        mutations.append({"offset": 4080, "value": 0})
    elif a.control in fields:
        offset, value = fields[a.control]
        pointer = call("dptr", 1, selected_node) + offset
        mutations.append({"node": selected_node, "field": offset,
                          "before": v.get(pointer), "after": value})
        v.word(pointer, value)
    elif a.control == "unrelated_dtype":
        other = next(d["node"] for d in reversed(descriptors)
                     if d["node"] not in (source_node, output_node)
                     and d["32"] == 0 and d["40"] == 0 and d["576"] == 7)
        pointer = call("dptr", 1, other) + 576
        mutations.append({"node": other, "field": 576,
                          "before": v.get(pointer), "after": 99})
        v.word(pointer, 99)
    report = {"schema": "r47.complex-rankn-fill.actual-owner-controls.v1", "source_index": pin(index_raw),
              "owner": owner, "descriptors": descriptors, "output_node": output_node, "source_node": source_node, "selected_node": selected_node,
              "native_executed": False, "qualification": None, "control": a.control, "mutations": mutations,
              "vm": {"path": str(a.vm), **pin(a.vm.read_bytes())}}
    try:
        before = bytes(v.memory)
        answer = call("u1524_rankn_fill_tensor", 1, selected_node, 16384, no_grad) if a.case_id in (2874,2876) else call("complex_fill_v1", 1, selected_node, 1073741824, 0)
        after = bytes(v.memory)
        report.update(owner_before=pin(before), owner_after=pin(after),
                      unchanged_except_error_word=(before[8:] == after[8:]))
        if a.control == "valid":
            assert answer == 1 and v.physical(0) == 0 and before != after
        else:
            assert answer == 0 and v.physical(0) in (5, 7, 9)
            assert before[8:] == after[8:], "rejected fill must leave all payload and Owner bytes unchanged"
        report["status"] = "PASS_COMPLETE_HIA_ACTUAL_OWNER_FILL_CONTROL"
        report.update(result=answer, response=[int.from_bytes(v.output[32 + j * 8:40 + j * 8], "little") for j in range(4)],
                      error_word=v.physical(0), steps=v.steps, reads=v.reads)
    except BaseException as error:
        report.update(exception={"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()})
    report.update(events=events, error_stacks=errors, calls=v.calls)
    with (a.output / "REPORT.json").open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({"case_id": a.case_id, **{k: report.get(k) for k in ("control", "status", "result", "error_word", "exception", "unchanged_except_error_word", "steps")}}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
