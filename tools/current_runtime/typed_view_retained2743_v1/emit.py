#!/usr/bin/env python3
"""Emit typed retained-view HIA from the complete fixed 2743 predecessor.

This source candidate adds view-own retained gradients to direct typed
leaf -> view -> clone chains. Numerical qualification requires new execution.
Python only composes HIA text; no Tensor math is implemented in Python.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_BYTES = 9070666
PARENT_SHA256 = "f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"
PARENT_FUNCTIONS = 2743
PREFIX = "typedretain2743_"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
WRAPPERS = {
    "typedview2732_view_structure": "view_structure",
    "stridedretain60025_target_valid": "target_dispatch",
    "cloneretain2611_nonleaf_target_valid": "nonleaf_dispatch",
    "typed_autograd217_backward": "backward_dispatch",
}
DSL_PIN = dict(bytes=50301, sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77")
BASIS_PIN = dict(bytes=104646, sha256="1135cd48903ff26f799f25fc06de08d132cb6e69a457d5b817b3e875716454a9")
BASIS_REPORT_PIN = dict(bytes=11236, sha256="ceb82c6476e9883d2aea10835bd9927eb8757f983420195bf3ed3179a588036e")
LAYOUT_BASES = {
    "basis-rankn_to_copy_layout.hepta": {
        "name": "rankn_to_copy_layout",
        "bytes": 798,
        "sha256": "068ad47191dbdfb4a481b2c58be6bcd94d67393cab72d3f83a8864fd7265117c",
        "blob": "1cffc30c951e1d19e61442797c5d02134059eecf"
    },
    "basis-rankn_clone_common_layout.hepta": {
        "name": "rankn_clone_common_layout",
        "bytes": 974,
        "sha256": "05f888affb3d65df111242a7e4e3ce97821be94ad5900397e662276c77f970b3",
        "blob": "ce7fee9feeaac39559ba27c78b549fa36a520564"
    },
    "basis-rankn_clone_common_reorder.hepta": {
        "name": "rankn_clone_common_reorder",
        "bytes": 2196,
        "sha256": "e90398ddcf2e65ed19944bbe2d4bd4f7473b6609b0d8b0f3a3067ad22ee7641f",
        "blob": "0c7b42a9c1f85fa37bb2649a757e64c0ac920685"
    }
}

def need(condition, message):
    if not condition:
        raise ValueError(message)

def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary source input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in keys) and len(raw) == before.st_size,
         "stable complete source input")
    return raw

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode(): m[0] for m in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "all unique whole functions")
    return bodies

def generate(raw):
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "whole exact parent2743")
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS and PREFIX.encode() not in raw, "fresh exact parent function set")
    inputs = {}
    def capture(name, pin):
        body = read(HERE / name)
        expected = {key: pin[key] for key in ("bytes", "sha256")}
        need(identity(body) == expected, "whole fixed emission source " + name)
        inputs[name] = expected
        return body
    dsl_raw = capture("basis-hia-dsl.py", DSL_PIN)
    basis_raw = capture("basis-current2743-functions39.hepta", BASIS_PIN)
    basis_report = json.loads(capture("basis-current2743-functions39.json", BASIS_REPORT_PIN))
    basis = functions(basis_raw)
    need(len(basis) == 39 and b"".join(basis.values()) == basis_raw, "complete39 function source")
    need({k: basis_report["parent"][k] for k in ("bytes", "sha256")} == identity(raw),
         "basis report names whole exact parent")
    need(set(basis_report["functions"]) == set(basis), "whole39 function identity inventory")
    for name, body in basis.items():
        pin = basis_report["functions"][name]
        need(body == before[name] and identity(body) == {k:pin[k] for k in ("bytes", "sha256")},
             "every complete inspected function equals current parent: " + name)
    for filename, pin in LAYOUT_BASES.items():
        body = capture(filename, pin)
        need(functions(body) == {pin["name"]: body} and before[pin["name"]] == body,
             "published preserve-format layout helper equals exact current parent: " + pin["name"])
    spec = importlib.util.spec_from_file_location("typed_retained_view2748_fixed_hia_dsl", HERE / "basis-hia-dsl.py")
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    emitted, derivations = [], []

    def alias(name):
        return PREFIX + "previous_" + name

    def add(f):
        emitted.append(f.done().encode())

    def derive(name, suffix, edits):
        original = before[name]
        current = original
        changes = [(("fn " + name + "(").encode(), ("fn " + PREFIX + suffix + "(").encode()), *edits]
        recorded = []
        for old, new in changes:
            need(old and new and old != new and old in current and new not in current,
                 ("unambiguous complete source edit", name, old))
            count = current.count(old)
            current = current.replace(old, new)
            recorded.append(dict(before=old.decode(), after=new.decode(), count=count))
        recovered = current
        for edit in reversed(recorded):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(recovered.count(new) == edit["count"], "whole counted source inverse")
            recovered = recovered.replace(new, old)
        need(recovered == original, "complete original function recovered")
        emitted.append(current)
        derivations.append(dict(original_name=name, emitted_name=PREFIX + suffix,
                                original=identity(original), emitted=identity(current),
                                edits=recorded, complete_original_inverse=True))

    # Keep every original header, generation, storage, view-edge and saved-version
    # check. Replace only mandatory-zero gradient binding with its full validator.
    # Existing incoming-edge census remains in typedview2732_view_valid unchanged.
    derive("typedview2732_view_structure", "view_structure", [
        (b"  av92:u64 = bit.or(av88,av91)\n", b"  av92:u64 = bit.or(av88,av8)\n"),
        (b"  av104:u64 = bit.or(av100,av103)\n", b"  av104:u64 = bit.or(av100,av8)\n"),
        (b"  av108:u64 = bit.or(av104,av107)\n", b"  av108:u64 = bit.or(av104,av8)\n"),
        (b"  ret(av320)\nblock bad()\n",
         b"  branch av317 retained_binding(av265,av266,av267) bad()\n"
         b"block retained_binding(rv_s:mutbuf,rv_node:u64,rv_pointer:u64)\n"
         b"  rv_valid:u64 = call(rv_s,rv_node) {\"function\":\"typed_autograd217_binding_valid\"}\n"
         b"  rv_one:u64 = const() {\"value\":1}\n"
         b"  rv_ok:bool = compare.eq(rv_valid,rv_one)\n"
         b"  branch rv_ok retained_row(rv_s,rv_node,rv_pointer) bad()\n"
         b"block retained_row(rr_s:mutbuf,rr_node:u64,rr_pointer:u64)\n"
         b"  rr_row:u64 = call(rr_s,rr_node) {\"function\":\"stridedretain60025_readonly_row\"}\n"
         b"  rr_zero:u64 = const() {\"value\":0}\n"
         b"  rr_exists:bool = compare.ne(rr_row,rr_zero)\n"
         b"  branch rr_exists retained_flag(rr_s,rr_pointer,rr_row) bad()\n"
         b"block retained_flag(rf_s:mutbuf,rf_pointer:u64,rf_row:u64)\n"
         b"  rf_offset:u64 = const() {\"value\":56}\n"
         b"  rf_address:u64 = int.add.wrap(rf_row,rf_offset)\n"
         b"  rf_flag:u64 = call(rf_s,rf_address) {\"function\":\"so_uget\"}\n"
         b"  rf_grad_offset:u64 = const() {\"value\":384}\n"
         b"  rf_grad_address:u64 = int.add.wrap(rf_pointer,rf_grad_offset)\n"
         b"  rf_grad:u64 = call(rf_s,rf_grad_address) {\"function\":\"getw\"}\n"
         b"  rf_one:u64 = const() {\"value\":1}\n"
         b"  rf_zero:u64 = const() {\"value\":0}\n"
         b"  rf_flag_valid:bool = compare.le(rf_flag,rf_one)\n"
         b"  rf_empty:bool = compare.eq(rf_grad,rf_zero)\n"
         b"  rf_enabled:bool = compare.eq(rf_flag,rf_one)\n"
         b"  rf_coherent:bool = bool.or(rf_empty,rf_enabled)\n"
         b"  rf_valid:bool = bool.and(rf_flag_valid,rf_coherent)\n"
         b"  rf_result:u64 = select(rf_valid,rf_one,rf_zero)\n"
         b"  ret(rf_result)\n"
         b"block bad()\n"),
    ])

    # Exact typed-view selection adds one supported family; all other inputs
    # retain their whole inherited dispatcher, including F32 paths.
    for suffix, old in (
        ("target_dispatch", "stridedretain60025_target_valid"),
        ("nonleaf_dispatch", "cloneretain2611_nonleaf_target_valid"),
    ):
        f = dsl.Function(suffix, dsl.args("s", "node"))
        s, node = f.start
        selected = f.call("typedview2732_view_selected", s, node)
        f.branch(f.op("compare.eq", selected, f.const(1)), "view", [s, node], "previous", [s, node])
        s, node = f.block("view", dsl.args("s", "node"))
        f.ret(f.call("typedview2732_view_valid", s, node))
        s, node = f.block("previous", dsl.args("s", "node"))
        f.ret(f.call(alias(old), s, node))
        add(f)

    f = dsl.Function("backward_dispatch", dsl.args("s", "root", "seed"))
    s, root, seed = f.start
    selected = f.call("typedview2732_view_selected", s, root)
    f.branch(f.op("compare.eq", selected, f.const(1)), "capture", [s, root, seed],
             "previous", [s, root, seed])
    s, root, seed = f.block("capture", dsl.args("s", "root", "seed"))
    captured = f.own("view_capture", s, root, seed)
    f.branch(f.op("compare.eq", captured, f.const(1)), "previous", [s, root, seed], "zero", [])
    s, root, seed = f.block("previous", dsl.args("s", "root", "seed"))
    f.ret(f.call(alias("typed_autograd217_backward"), s, root, seed))
    dsl.result(f, "zero", 0)
    add(f)

    # The complete original typed capture performs a contiguous logical-shape
    # allocation, same-dtype accumulation, held-gradient replacement and release.
    # Only admission and a public-view liveness guard differ. No old capture
    # body, arithmetic loop, leaf scatter, getter, clear or destructor is changed.
    derive("typedclone2696_retained_capture", "view_capture", [
        (b'{"function":"typedclone2696_copy_valid"}',
         b'{"function":"typedview2732_view_valid"}'),
        (b"  branch v3 enabled(start_s,start_view,start_incoming) corrupt(start_s)\n",
         b"  branch v3 public_view(start_s,start_view,start_incoming) corrupt(start_s)\n"
         b"block public_view(pv_s:mutbuf,pv_view:u64,pv_incoming:u64)\n"
         b"  pv_pointer:u64 = call(pv_s,pv_view) {\"function\":\"dptr\"}\n"
         b"  pv_offset:u64 = const() {\"value\":200}\n"
         b"  pv_address:u64 = int.add.wrap(pv_pointer,pv_offset)\n"
         b"  pv_encoded:u64 = call(pv_s,pv_address) {\"function\":\"getw\"}\n"
         b"  pv_public:u64 = call(pv_encoded) {\"function\":\"native_softmin_protocol_public_count\"}\n"
         b"  pv_zero:u64 = const() {\"value\":0}\n"
         b"  pv_live:bool = compare.gt(pv_public,pv_zero)\n"
         b"  branch pv_live enabled(pv_s,pv_view,pv_incoming) one()\n"),
    ])
    kernels = b"".join(emitted)
    authored = functions(kernels)
    need(len(authored) == 5 and b"".join(authored.values()) == kernels, "five whole authored functions")
    need(not (set(authored) & set(before)), "fresh authored function names")
    need(all(PREFIX + value in authored for value in WRAPPERS.values()), "four wrapper implementations")
    need(all(m[1].decode() in set(before) | set(authored) | {alias(name) for name in WRAPPERS}
             for body in authored.values() for m in CALL.finditer(body)), "all direct calls bind")
    for path, pin in inputs.items():
        need(identity(read(HERE / path)) == pin, "all complete emission bases unchanged")
    report = dict(
        schema="heptatorch.typed-retained-view2748.emission.v1",
        status="PASS_TYPED_RETAINED_VIEW_SOURCE_EMISSION_ONLY",
        parent=identity(raw), parent_functions=PARENT_FUNCTIONS, successor_functions=2748,
        kernels=identity(kernels), emitted_functions=list(authored), wrappers=WRAPPERS,
        derivations=derivations, complete_original_inverses=True,
        normal_API_only=True, dtype_ids=[5, 6], rank_min=5, rank_max=64,
        leaf_element_limit=256, view_element_limit=4096,
        direct_contiguous_leaf_to_view_to_clone=True, clone_chain=True,
        retained_clone_gradient=True, retained_view_gradient=True, view_of_clone=False,
        view_gradient_logical_shape=True, view_gradient_contiguous_first_allocation=True,
        view_capture_before_original_leaf_scatter=True, private_public_count_zero_capture_skipped=True,
        weak_public_view_semantics_requires_new_actual_reference=True,
        whole_existing_typed_view_VJP_used=True, whole_existing_incoming_census_used=True,
        preserve_format_layout_functions_unchanged=True, new_descriptor_fields=False,
        new_opcodes=False, native_executed=False, runtime_qualified=False,
        numerical_qualifications_transferred=False, full_pytorch_rewrite_complete=False,
        source_bases=inputs,
    )
    return kernels, report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = read(args.parent)
    kernels, report = generate(raw)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "kernels.hepta").write_bytes(kernels)
    (args.output / "emission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.parent) == raw, "whole parent unchanged after emission")
    print(json.dumps(dict(status=report["status"], kernels=report["kernels"],
                          functions=len(report["emitted_functions"])), sort_keys=True))

if __name__ == "__main__":
    main()
