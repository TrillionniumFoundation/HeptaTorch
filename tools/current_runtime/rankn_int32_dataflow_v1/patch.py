#!/usr/bin/env python3
"""Exact four-function Int32 dataflow patch; its caller must rebuild the complete parent."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
PARENT_FUNCTIONS = 2354
LEDGER_SHA = "8fa63d26d1db32417244d66ebdc562ea2facdcfb5b90f7034fd7fc0ac4531833"
KERNEL_SHA = "5c56680f4b297cbcdd004bf5cc000efc5ec93b9cf0751cecdf027b31635ee7de"
MODULES = {
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
}
NAMES = ("rankn_create_from_wire", "rankn_copy_contiguous",
         "rankn_logical230_tensor", "rankn_logical231_tensor")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link complete patch input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields),
         "whole patch input remained unchanged")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply(parent):
    """Patch source bytes, proving every changed body and the whole source inverse."""
    need(__debug__ and isinstance(parent, bytes), "asserted complete parent byte string")
    inputs = {}

    def capture(path, pin=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(pin is None or fact["sha256"] == pin, "complete pinned producer: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "unchanged repeated patch input")
        inputs[str(path)] = fact
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, pin)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_dataflow_whole_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_dataflow_original_ssa")
    ledger = json.loads(capture(HERE / "source-edits.json", LEDGER_SHA))
    kernels = capture(HERE / "kernels.hepta", KERNEL_SHA)
    need(ledger["schema"] == "heptatorch.rankn-int32-dataflow.exact-four-functions.v1"
         and ledger["parent_functions"] == ledger["functions"] == PARENT_FUNCTIONS
         and tuple(ledger["files"]) == NAMES,
         "exact four-function, five-edit source ledger")
    before = primitives.functions(parent)
    changed = primitives.functions(kernels)
    need(len(before) == PARENT_FUNCTIONS and tuple(changed) == NAMES,
         "complete receiving function count and exact replacement order")
    for name, expected in ledger["required_parent_helpers"].items():
        need(name in before and identity(before[name]) == expected,
             "complete required Int32/legacy/truth body: " + name)
    need(primitives.abi(before["rankn_make_descriptor"]) ==
         primitives.abi(before["rankn_triidx32_make_descriptor"]),
         "complete scoped and original descriptor callable ABI")

    result, whole_replacements, body_proofs = parent, [], {}
    for name in NAMES:
        record = ledger["files"][name]
        original = before[name]
        need(identity(original) == record["original"], "complete receiving original body: " + name)
        working, offsets = original, []
        for edit in record["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and working.count(old) == 1
                 and working.find(old) == edit["at"],
                 "exact complete-body edit position: " + name)
            at = edit["at"]
            working = working[:at] + new + working[at + len(old):]
            offsets.append((at, old, new))
        need(working == changed[name] and identity(working) == record["derived"],
             "entire emitted replacement equals exact derived body: " + name)
        inverse = working
        for at, old, new in reversed(offsets):
            need(inverse[at:at + len(new)] == new, "complete function inverse span: " + name)
            inverse = inverse[:at] + old + inverse[at + len(new):]
        need(inverse == original, "entire original function recovered: " + name)
        need(primitives.abi(working) == primitives.abi(original),
             "complete public callable ABI and effects retained: " + name)
        parser.check_ssa(name, working)
        need(result.count(original) == 1, "single complete receiving function extent: " + name)
        at = result.index(original)
        result = result[:at] + working + result[at + len(original):]
        whole_replacements.append((at, original, working))
        body_proofs[name] = dict(original=identity(original), derived=identity(working),
            edits=len(offsets), complete_original_body_inverse=True,
            original_callees=primitives.direct(original), derived_callees=primitives.direct(working),
            full_signature_and_effects_preserved=True)

    after = primitives.functions(result)
    need(tuple(after) == tuple(before) and len(after) == PARENT_FUNCTIONS
         and [name for name in before if before[name] != after[name]] ==
             [name for name in before if name in NAMES],
         "exact same ordered function population with only four body changes")
    need(primitives.external(after) == primitives.external(before),
         "whole runtime external dependency set unchanged")
    recovered = result
    for at, old, new in reversed(whole_replacements):
        need(recovered[at:at + len(new)] == new, "whole-source inverse position")
        recovered = recovered[:at] + old + recovered[at + len(new):]
    need(recovered == parent, "entire receiving source recovered byte for byte")

    capture(HERE / "patch.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "complete patch producer rechecked: " + path)
    proof = dict(schema="heptatorch.rankn-int32-dataflow.patch.v1",
        status="PASS_FOUR_EXACT_BODIES_AND_WHOLE_PARENT_INVERSE",
        parent=identity(parent), source=identity(result), functions=PARENT_FUNCTIONS,
        changed_functions=list(NAMES), unchanged_functions=PARENT_FUNCTIONS - len(NAMES),
        new_functions=[], new_opcodes=[], changed_bodies=body_proofs,
        complete_parent_inverse=True, receiving_parent_reconstruction_required_from_caller=True,
        receiving_parent_reconstruction_performed_by_this_helper=False,
        unchanged_required_helpers=ledger["required_parent_helpers"], inputs=inputs,
        source_only=True, cold_built=False, native_executed=False,
        actual_reference_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return result, proof


def check_sources():
    """Check complete patch producers and body inverses without inventing a parent image."""
    need(__debug__, "source assertions enabled")
    original = {str(HERE / name): identity(read(HERE / name))
                for name in ("patch.py", "kernels.hepta", "source-edits.json")}
    for relative, pin in MODULES.items():
        path = CURRENT / relative
        need(identity(read(path))["sha256"] == pin, "whole source parser binding")
        original[str(path)] = identity(read(path))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_dataflow_source_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_dataflow_source_ssa")
    raw = read(HERE / "kernels.hepta")
    ledger_raw = read(HERE / "source-edits.json")
    need(identity(raw)["sha256"] == KERNEL_SHA
         and identity(ledger_raw)["sha256"] == LEDGER_SHA, "complete source and patch ledger")
    kernels = primitives.functions(raw)
    ledger = json.loads(ledger_raw)
    need(tuple(kernels) == tuple(ledger["files"]) == NAMES, "exact four entire replacement functions")
    cases = []
    for name in NAMES:
        entry = ledger["files"][name]
        body = kernels[name]
        need(identity(body) == entry["derived"], "entire emitted derived body")
        inverse = body
        for edit in reversed(entry["edits"]):
            at, old, new = edit["at"], edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and inverse[at:at + len(new)] == new, "exact original edit extent")
            inverse = inverse[:at] + old + inverse[at + len(new):]
        need(identity(inverse) == entry["original"], "complete recovered original body hash")
        forward = inverse
        for edit in entry["edits"]:
            old, new, at = edit["before"].encode(), edit["after"].encode(), edit["at"]
            need(forward.count(old) == 1 and forward.find(old) == at, "exact original context and count")
            forward = forward[:at] + new + forward[at + len(old):]
        need(forward == body and primitives.abi(inverse) == primitives.abi(body),
             "complete bidirectional function inverse and unchanged ABI")
        parser.check_ssa(name, inverse)
        parser.check_ssa(name, body)
        cases.append(dict(name=name, original=identity(inverse), derived=identity(body),
                          original_and_derived_ssa_checked=True, edits=len(entry["edits"])))
    need(sum(case["edits"] for case in cases) == 5, "exact five source changes")
    for path, fact in original.items():
        need(identity(read(path)) == fact, "whole source producer unchanged after admission")
    return dict(status="PASS_FOUR_INT32_DATAFLOW_SOURCE_BODIES_AND_EXACT_INVERSES",
        cases=cases, inputs=original, complete_receiving_parent_not_yet_composed=True,
        native_execution=False, actual_reference_execution=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


if __name__ == "__main__":
    print(json.dumps(check_sources(), sort_keys=True, allow_nan=False))
