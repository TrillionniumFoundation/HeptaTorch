#!/usr/bin/env python3
"""Bounded complete-command dispatch, publication order and legacy trace model.

No conversion kernel, native Owner validation or PyTorch execution is claimed.
"""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct
import sys
import types
import zlib

HERE = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
VM_PIN = {"bytes": 13996, "sha256": "a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa"}
BEFORE_PIN = {"bytes": 3754, "sha256": "4a89fc5fb8d30f30839643ac64e3a4692eec13e23d8a3b5f7851f0125329df32"}
AFTER_PIN = {"bytes": 6941, "sha256": "8d7a34c4ee55630b632db58555544e7b7f287a43a330428506a093e522042ef0"}
RELOCATION_PIN = {"bytes": 714, "sha256": "ca9c1f58204fe84fa5bc4f520a542e18e3562a4622252432a5354048bcc16e36"}
READ_WORD = "r43_local_getw_scan3920v1_23"
FIELDS = ("version", "action", "target", "mode", "reserved0", "reserved1",
          "source_dtype", "rank", "requires_grad", "grad_mode", "lookup_result")
EXTRA_TARGETS = (5, 6, 7, 8, 13, 14, 15, 16, 17)
SUPPORTED_TARGETS = frozenset((0, 1, 2, *range(4, 18)))
BASE = (1, 1, 5, 0, 0, 0, 0, 1, 1, 0, 11)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def changed(state=BASE, **values):
    result = dict(zip(FIELDS, state))
    require(set(values) <= set(FIELDS), "known state fields")
    result.update(values)
    return tuple(result[name] for name in FIELDS)


def load_vm():
    raw = (HERE / "FROZEN_VM.py").read_bytes()
    require(pin(raw) == VM_PIN, "independent frozen interpreter identity")
    module = types.ModuleType("_public_cast_complete_frozen_vm")
    module.__file__ = str(HERE / "FROZEN_VM.py")
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def environment(state, *, rec=64, at=128, floor=160, handle=73,
                pointer=10000, startnode=17, backend_result=123, cast_status=0,
                created_result=456, emitted_end=8192, publish_result=1, terror_result=0):
    value = dict(zip(FIELDS, state))
    require(len(state) == len(FIELDS) and all(type(x) is int and 0 <= x <= MASK for x in state),
            "unsigned wire and descriptor values")
    words = (60018, value["version"], value["action"], handle,
             value["target"], value["mode"], value["reserved0"], value["reserved1"])
    wire = b"\0" * rec + struct.pack("<8Q", *words)
    metadata = {0: cast_status, 8: startnode, pointer: value["rank"],
                pointer + 576: value["source_dtype"], pointer + 32: value["requires_grad"],
                4080: value["grad_mode"]}
    require(len(metadata) == 6, "disjoint synthetic descriptor addresses")
    return {"state": value, "wire": wire, "wire_words": list(words), "metadata": metadata,
            "rec": rec, "at": at, "floor": floor, "handle": handle, "pointer": pointer,
            "startnode": startnode, "backend_result": backend_result, "cast_status": cast_status,
            "created_result": created_result, "emitted_end": emitted_end,
            "publish_result": publish_result, "terror_result": terror_result}


def execute(vm, body, env):
    state, memory = env["state"], env["metadata"]
    lookup_seen = pointer_seen = cast_seen = published = finished = False

    def external(name, args):
        nonlocal lookup_seen, pointer_seen, cast_seen, published, finished
        if name == "getr":
            require(args[0] == "wire" and env["rec"] <= args[1] <= env["rec"] + 56
                    and (args[1] - env["rec"]) % 8 == 0, "bounded actual wire word read")
            return struct.unpack_from("<Q", env["wire"], args[1])[0]
        if name == READ_WORD:
            require(args[0] == "state" and args[1] in memory, "declared state address")
            if args[1] == 0:
                require(cast_seen and not finished, "cast error read follows checked cast")
            elif args[1] != 8:
                require(lookup_seen and state["lookup_result"] != 0 and pointer_seen,
                        "metadata read before successful strict lookup")
            return memory[args[1]]
        if name == "rankn_lookup":
            require(args == ["state", env["handle"]] and not lookup_seen, "one strict wire-handle lookup")
            lookup_seen = True
            return state["lookup_result"]
        if name == "dptr":
            require(lookup_seen and state["lookup_result"] != 0 and not pointer_seen
                    and args == ["state", state["lookup_result"]], "descriptor pointer after successful lookup")
            pointer_seen = True
            return env["pointer"]
        if name == "rankn_to_copy_tensor":
            require(args == ["state", state["lookup_result"], state["lookup_result"],
                             state["mode"], state["target"]], "original rankn callee arguments")
            return env["backend_result"]
        if name == "cast_public_to_copy_r48_v1":
            require(args == ["state", state["lookup_result"], state["target"], state["mode"]]
                    and not cast_seen, "checked cast callee arguments")
            cast_seen = True
            return env["backend_result"]
        if name == "publish_tensor":
            require(cast_seen and not finished and not published and env["cast_status"] == 0
                    and env["backend_result"] != 0 and args == ["state", env["backend_result"]],
                    "only a successful nonzero checked cast may publish before finish")
            published = True
            return env["publish_result"]
        if name == "rankn_created_result":
            require(args == ["state", env["backend_result"], env["startnode"]], "node/startnode propagation")
            if cast_seen:
                require(published == (env["cast_status"] == 0 and env["backend_result"] != 0),
                        "required publication must precede finish; failures never publish")
            finished = True
            return env["created_result"]
        if name == "rankn_to_copy_emit_response":
            require(args[:3] == ["state", "out", env["at"]], "response position and buffers")
            return env["emitted_end"]
        if name == "terror":
            require(args == ["state", 7], "original malformed-command error")
            return env["terror_result"]
        raise ValueError("unmodelled callee: " + name)

    original = dict(memory)
    result = vm.VM(body, external).run(["wire", "out", "state", env["rec"], env["at"], env["floor"]])
    require(memory == original, "read-only metadata contract changed synthetic state")
    return result


def oracle(env, after):
    """Independent contract using the packed fields and explicit callee results."""
    state, calls = env["state"], []

    def call(name, *args):
        calls.append([name, list(args)])

    def failure(malformed=False):
        if malformed:
            call("terror", "state", 7)
        call("rankn_to_copy_emit_response", "state", "out", env["at"], 0, 0)
        return {"value": env["emitted_end"], "calls": calls}

    call("getr", "wire", env["rec"] + 8)
    if state["version"] != 1:
        return failure(True), "version"
    call("getr", "wire", env["rec"] + 16)
    if state["action"] != 1:
        return failure(True), "action"
    call("getr", "wire", env["rec"] + 32)
    call("getr", "wire", env["rec"] + 40)
    if state["target"] not in SUPPORTED_TARGETS or state["mode"] not in (0, 1, 2, 3):
        return failure(True), "options"
    call("getr", "wire", env["rec"] + 48)
    call("getr", "wire", env["rec"] + 56)
    if state["reserved0"] != 0 or state["reserved1"] != 0:
        return failure(True), "reserved"
    call(READ_WORD, "state", 8)
    call("getr", "wire", env["rec"] + 24)
    call("rankn_lookup", "state", env["handle"])
    if state["lookup_result"] == 0:
        return failure(), "lookup"
    selected = (state["source_dtype"] in (0, 4) and state["rank"] in (0, 1, 2, 3, 4)
                and state["requires_grad"] == 1 and state["grad_mode"] == 0
                and state["target"] in EXTRA_TARGETS)
    if after:
        call("dptr", "state", state["lookup_result"])
        for address in (env["pointer"], env["pointer"] + 576, env["pointer"] + 32, 4080):
            call(READ_WORD, "state", address)
    if after and selected:
        call("cast_public_to_copy_r48_v1", "state", state["lookup_result"], state["target"], state["mode"])
        call(READ_WORD, "state", 0)
        if env["cast_status"] == 0 and env["backend_result"] != 0:
            call("publish_tensor", "state", env["backend_result"])
        route = "checked_low_rank_real"
    else:
        call("rankn_to_copy_tensor", "state", state["lookup_result"], state["lookup_result"],
             state["mode"], state["target"])
        route = "original_rankn"
    call("rankn_created_result", "state", env["backend_result"], env["startnode"])
    call("rankn_to_copy_emit_response", "state", "out", env["at"], env["created_result"], 0)
    return {"value": env["emitted_end"], "calls": calls}, route


def compare_case(vm, before, after, state, **contracts):
    env = environment(state, **contracts)
    old, new = execute(vm, before, env), execute(vm, after, env)
    expected_old, old_route = oracle(env, False)
    expected_new, new_route = oracle(env, True)
    require(old == expected_old, "complete original command differs from independent contract")
    require(new == expected_new, "complete candidate command differs from independent contract")
    # Only declared added calls and the backend substitution may be removed.
    # Equal synthetic backend returns do not establish kernel equivalence.
    projected = []
    for name, args in new["calls"]:
        if name == "dptr" or (name == READ_WORD and args[1] != 8) or name == "publish_tensor":
            continue
        if name == "cast_public_to_copy_r48_v1":
            name = "rankn_to_copy_tensor"
            args = [args[0], args[1], args[1], args[3], args[2]]
        projected.append([name, args])
    require(projected == old["calls"], "legacy ordered call projection changed")
    if new_route not in ("checked_low_rank_real", "original_rankn"):
        require(old == new, "malformed command or failed lookup complete trace changed")
    return {"state": list(state), "contracts": contracts, "before_route": old_route,
            "after_route": new_route, "before": old, "after": new,
            "legacy_ordered_call_projection_equal": True}


def replace_once(raw, before, after):
    require(raw.count(before) == 1, "unique patch preimage")
    result = raw.replace(before, after, 1)
    require(result.count(after) == 1 and result.replace(after, before, 1) == raw,
            "unique exact patch inverse")
    return result


def inverse_checks(spec):
    require(len(spec["functions"]) == 1 and len(spec["imports"]) == 1
            and len(spec["relocations"]) == 1, "bounded command/import/relocation recipe")
    row = spec["functions"][0]
    require(row["name"] == "rankn_to_copy_command", "complete selected function")
    before, after = row["whole_before"], row["whole_after"]
    require(pin(before) == row["before"] == BEFORE_PIN and pin(after) == row["after"] == AFTER_PIN,
            "independent complete before/after identities")
    patched = before
    for edit in row["edits"]:
        patched = replace_once(patched, edit["before"], edit["after"])
    require(patched == after, "full function forward patch")
    restored = after
    for edit in reversed(row["edits"]):
        restored = replace_once(restored, edit["after"], edit["before"])
    require(restored == before, "full function exact inverse")
    counts = lambda body: {"functions": sum(x.startswith("fn ") for x in body.splitlines()),
                           "blocks": sum(x.startswith("block ") for x in body.splitlines()),
                           "instructions": sum(x.startswith("  ") and " = " in x for x in body.splitlines())}
    bcount, acount = counts(before), counts(after)
    delta = {key: acount[key] - bcount[key] for key in bcount}
    require(delta == spec["delta"] == {"functions": 0, "blocks": 4, "instructions": 41},
            "complete function growth")
    imp, rel = spec["imports"][0], spec["relocations"][0]
    require(imp["function"] == "cast_public_to_copy_r48_v1" and imp["owner"] == row["owner"],
            "one existing callee import")
    require(pin(rel["body"]) == rel["body_pin"] == RELOCATION_PIN,
            "independent unchanged relocation body")
    require(rel["source"] == row["owner"] and rel["source"] != rel["target"],
            "capacity relocation source and target")
    # Recipe fragments are not the full 110-file source assembly.
    fragments = {
        rel["source"]: rel["source_exports_before"] + imp["before"] + before
                       + rel["body"] + rel["source_anchor"],
        rel["target"]: rel["target_exports_before"] + rel["target_external_before"],
    }
    original = dict(fragments)
    fragments[rel["source"]] = replace_once(fragments[rel["source"]], before, after)
    fragments[rel["source"]] = replace_once(fragments[rel["source"]], imp["before"], imp["after"])
    fragments[rel["source"]] = replace_once(fragments[rel["source"]],
                                            rel["body"] + rel["source_anchor"], rel["source_anchor"])
    replacements = ((rel["source"], "source_exports_before", "source_exports_after"),
                    (rel["target"], "target_exports_before", "target_exports_after"),
                    (rel["target"], "target_external_before", "target_external_after"))
    for owner, old, new in replacements:
        fragments[owner] = replace_once(fragments[owner], rel[old], rel[new])
    require(rel["body"] not in fragments[rel["target"]], "unique target relocated body")
    fragments[rel["target"]] += rel["body"]
    fragment_after = {name: pin(raw) for name, raw in fragments.items()}
    require(fragments[rel["target"]].endswith(rel["body"]), "exact relocated tail")
    fragments[rel["target"]] = fragments[rel["target"]][:-len(rel["body"])]
    for owner, old, new in reversed(replacements):
        fragments[owner] = replace_once(fragments[owner], rel[new], rel[old])
    fragments[rel["source"]] = replace_once(fragments[rel["source"]], rel["source_anchor"],
                                            rel["body"] + rel["source_anchor"])
    fragments[rel["source"]] = replace_once(fragments[rel["source"]], imp["after"], imp["before"])
    fragments[rel["source"]] = replace_once(fragments[rel["source"]], after, before)
    require(fragments == original, "all recipe fragments exact inverse")
    return before, after, {"complete_function_before": BEFORE_PIN, "complete_function_after": AFTER_PIN,
                           "complete_function_exact_inverse": True, "delta": delta,
                           "relocated_unchanged_body": RELOCATION_PIN,
                           "recipe_fragment_before": {name: pin(raw) for name, raw in original.items()},
                           "recipe_fragment_after": fragment_after, "recipe_fragment_exact_inverse": True,
                           "full110_source_inverse_claimed_by_this_model": False}


def population():
    states = set()
    dtypes = (*range(19), MASK)
    modes = (0, 1, 2, 3, 4, MASK)
    for source, target, rank, mode in itertools.product(dtypes, dtypes,
                                                       (0, 1, 2, 3, 4, 5, 6, 64, MASK), modes):
        states.add(changed(source_dtype=source, target=target, rank=rank, mode=mode))
    for source, target, rank, mode, req, grad, lookup in itertools.product(
            (0, 4, 7), (0, 2, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 17, 18, MASK),
            (0, 4, 5, MASK), modes, (0, 1, 2, MASK), (0, 1, 2, MASK), (0, 11)):
        states.add(changed(source_dtype=source, target=target, rank=rank, mode=mode,
                           requires_grad=req, grad_mode=grad, lookup_result=lookup))
    for version, action, target, mode, reserved, lookup in itertools.product(
            (0, 1, 2, MASK), (0, 1, 2, MASK), dtypes, modes,
            ((0, 0), (1, 0), (0, 1), (1 << 63, 0), (0, MASK), (MASK, MASK)), (0, 11)):
        states.add(changed(version=version, action=action, target=target, mode=mode,
                           reserved0=reserved[0], reserved1=reserved[1], lookup_result=lookup))
    return sorted(states)


def negative_controls(vm, before, after):
    cases = [
        ("version gate bypass", "known:bool = compare.eq(version,one)",
         'known:bool = const() {"value":true}', changed(version=0), {}),
        ("action gate bypass", "copy:bool = compare.eq(operation,ac_one)",
         'copy:bool = const() {"value":true}', changed(action=2), {}),
        ("unsupported target admitted", "supported:bool = bool.or(first_dtypes,high_dtypes)",
         'supported:bool = const() {"value":true}', changed(target=3), {}),
        ("mode gate bypass", "mode_valid:bool = compare.le(mode,op_one)",
         'mode_valid:bool = const() {"value":true}', changed(mode=4), {}),
        ("reserved field bypass", "clear:bool = compare.eq(reserved_bits,re_zero)",
         'clear:bool = const() {"value":true}', changed(reserved1=MASK), {}),
        ("failed lookup enters metadata", "live:bool = compare.ne(source,lu_zero)",
         'live:bool = const() {"value":true}', changed(lookup_result=0), {}),
        ("source dtype gate bypass", "cmd51_real:bool = bool.or(cmd51_f32,cmd51_f64)",
         'cmd51_real:bool = const() {"value":true}', changed(source_dtype=7), {}),
        ("rank gate bypass", "cmd51_low:bool = compare.le(cmd51_rank,cmd51_four)",
         'cmd51_low:bool = const() {"value":true}', changed(rank=5), {}),
        ("requires grad gate bypass", "cmd51_tracked:bool = compare.eq(cmd51_req,cmd51_one)",
         'cmd51_tracked:bool = const() {"value":true}', changed(requires_grad=0), {}),
        ("grad mode gate bypass", "cmd51_enabled:bool = compare.eq(cmd51_grad,cmd51_zero)",
         'cmd51_enabled:bool = const() {"value":true}', changed(grad_mode=1), {}),
        ("new target gate bypass", "cmd51_target:bool = bool.or(cmd51_half_complex,cmd51_reduced)",
         'cmd51_target:bool = const() {"value":true}', changed(target=2), {}),
        ("new callee target mode swapped", 'call(lc_s,lc_source,lc_dtype,lc_mode) {"function":"cast_public_to_copy_r48_v1"}',
         'call(lc_s,lc_source,lc_mode,lc_dtype) {"function":"cast_public_to_copy_r48_v1"}', BASE, {}),
        ("old callee target mode swapped", 'call(rc_s,rc_source,rc_source,rc_mode,rc_dtype) {"function":"rankn_to_copy_tensor"}',
         'call(rc_s,rc_source,rc_source,rc_dtype,rc_mode) {"function":"rankn_to_copy_tensor"}', changed(source_dtype=5), {}),
        ("startnode propagation lost", 'call(em_s,em_node,em_startnode) {"function":"rankn_created_result"}',
         'call(em_s,em_node,em_node) {"function":"rankn_created_result"}', BASE, {}),
        ("failure response nonzero", 'fa_zero:u64 = const() {"value":0}',
         'fa_zero:u64 = const() {"value":1}', changed(version=0), {}),
        ("metadata before strict lookup", '  source:u64 = call(lu_s,handle) {"function":"rankn_lookup"}',
         '  premature:u64 = call(lu_s,handle) {"function":"dptr"}\n  source:u64 = call(lu_s,handle) {"function":"rankn_lookup"}', BASE, {}),
        ("successful temporary never published", 'pb_handle:u64 = call(pb_s,pb_node) {"function":"publish_tensor"}',
         'pb_handle:u64 = const() {"value":0}', BASE, {}),
        ("publish on native error", "lc_clean:bool = compare.eq(lc_state,lc_zero)",
         'lc_clean:bool = const() {"value":true}', BASE, {"cast_status": 7}),
        ("publish zero node", "lc_nonzero:bool = compare.ne(lc_node,lc_zero)",
         'lc_nonzero:bool = const() {"value":true}', BASE, {"backend_result": 0}),
        ("publisher return replaces original node", "jump cmd51_emit(pb_o,pb_s,pb_at,pb_startnode,pb_node)",
         "jump cmd51_emit(pb_o,pb_s,pb_at,pb_startnode,pb_handle)", BASE, {"publish_result": MASK}),
        ("finish before publish", '  pb_handle:u64 = call(pb_s,pb_node) {"function":"publish_tensor"}',
         '  premature:u64 = call(pb_s,pb_node,pb_startnode) {"function":"rankn_created_result"}\n  pb_handle:u64 = call(pb_s,pb_node) {"function":"publish_tensor"}', BASE, {}),
        ("unexpected publish on original path", '  rc_node:u64 = call(rc_s,rc_source,rc_source,rc_mode,rc_dtype) {"function":"rankn_to_copy_tensor"}',
         '  rc_node:u64 = call(rc_s,rc_source,rc_source,rc_mode,rc_dtype) {"function":"rankn_to_copy_tensor"}\n  unexpected:u64 = call(rc_s,rc_node) {"function":"publish_tensor"}', changed(source_dtype=5), {}),
    ]
    results = []
    for name, old, new, state, contracts in cases:
        mutant = replace_once(after, old, new)
        try:
            compare_case(vm, before, mutant, state, **contracts)
        except (AssertionError, ValueError) as error:
            results.append({"name": name, "detected": True, "mutant": pin(mutant),
                            "state": list(state), "contracts": contracts,
                            "failure_type": type(error).__name__, "failure": str(error)})
        else:
            raise ValueError("undetected negative control: " + name)
    return results


def verify(spec, write_row):
    before, after, inverse = inverse_checks(spec)
    vm = load_vm()
    counts, contract_counts = Counter(), Counter()
    states = population()
    state_digest = hashlib.sha256()
    for state in states:
        row = compare_case(vm, before, after, state)
        counts[row["after_route"]] += 1
        state_digest.update(encoded(list(state)))
        write_row({"kind": "wire_descriptor", **row})
    # Include impossible backend states: even these cannot publish zero/error.
    representative = (BASE, changed(source_dtype=4, target=17, rank=4, mode=3),
                      changed(source_dtype=5), changed(lookup_result=0), changed(version=0))
    for state, status, node in itertools.product(representative, (0, 1, 7, 9, MASK), (0, 1, MASK)):
        row = compare_case(vm, before, after, state, cast_status=status, backend_result=node)
        contract_counts[row["after_route"]] += 1
        write_row({"kind": "publication_lifetime", **row})
    for state, startnode, result, end, published in itertools.product(
            representative, (0, 17, MASK), (0, 456, MASK), (0, 8192, MASK), (0, 1, MASK)):
        row = compare_case(vm, before, after, state, startnode=startnode,
                           created_result=result, emitted_end=end, publish_result=published)
        contract_counts[row["after_route"]] += 1
        write_row({"kind": "callee_result_propagation", **row})
    for state, rec, at, floor, handle, pointer in itertools.product(
            representative, (0, 64), (0, MASK), (0, MASK), (0, MASK), (10000, 50000)):
        row = compare_case(vm, before, after, state, rec=rec, at=at, floor=floor,
                           handle=handle, pointer=pointer)
        contract_counts[row["after_route"]] += 1
        write_row({"kind": "argument_address_propagation", **row})
    controls = negative_controls(vm, before, after)
    for row in controls:
        write_row({"kind": "negative_control", **row})
    return {"schema": "r51.public-real-cast.complete-command-model.v1",
            "status": "PASS_BOUNDED_COMPLETE_COMMAND_DISPATCH_AND_PUBLICATION_MODEL_ONLY",
            "field_order": list(FIELDS), "wire_record_words":
                ["opcode 60018 (selected by caller)", "version", "action", "handle", "target", "mode", "reserved0", "reserved1"],
            "entry_function": "rankn_to_copy_command", "complete_function_execution": True,
            "interpreter": VM_PIN, "inverse": inverse,
            "wire_descriptor_states": len(states), "wire_descriptor_population_sha256": state_digest.hexdigest(),
            "wire_descriptor_routes": dict(counts), "callee_contract_states": sum(contract_counts.values()),
            "callee_contract_routes": dict(contract_counts), "negative_controls": controls,
            "all_complete_call_traces_equal_independent_oracle": True,
            "all_legacy_ordered_call_projections_preserved": True,
            "invalid_command_and_failed_lookup_complete_trace_unchanged": True,
            "metadata_reads_only_after_successful_strict_lookup": True,
            "successful_nonzero_new_output_published_before_created_result": True,
            "failed_or_zero_new_output_never_published": True,
            "original_node_passed_to_created_result_publisher_return_ignored": True,
            "scope": "Bounded synthetic wire/descriptor/callee contracts executing actual frozen IR operations. "
                     "The enclosing opcode dispatcher, callee implementations, conversion kernels, error mutations, "
                     "actual tensor lifetime, native ownership, compiler and numerical observations are not executed. "
                     "Source count and SSA gates alone do not establish instruction legality; this model is not a compiler gate.",
            "numeric_conversion_executed": False, "native_Owner_validated": False,
            "compiler_executed": False, "native_executed": False, "Torch_executed": False,
            "original224_native_qualification": None, "full_PyTorch_qualification": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "use python3 -I -S -B")
    output = args.output.absolute()
    require(not output.exists(), "fresh output directory")
    files = {name: (HERE / name).read_bytes() for name in ("MODEL.py", "FROZEN_VM.py", "PATCH_SPEC.json")}
    spec = json.loads(files["PATCH_SPEC.json"])
    output.mkdir(parents=True)
    trace_path = output / "MODEL.jsonl.zlib"
    digest, byte_count, row_count = hashlib.sha256(), 0, 0
    compressor = zlib.compressobj(9)
    with trace_path.open("xb") as stream:
        def write_row(row):
            nonlocal byte_count, row_count
            raw = encoded(row)
            digest.update(raw)
            byte_count += len(raw)
            row_count += 1
            stream.write(compressor.compress(raw))
        report = verify(spec, write_row)
        stream.write(compressor.flush())
    for name, raw in files.items():
        require((HERE / name).read_bytes() == raw, "input changed during model run: " + name)
    compressed = trace_path.read_bytes()
    readback = zlib.decompress(compressed)
    require(len(readback) == byte_count and hashlib.sha256(readback).hexdigest() == digest.hexdigest()
            and readback.count(b"\n") == row_count, "complete trace compression roundtrip")
    report.update(inputs={name: pin(raw) for name, raw in files.items()},
                  transcript={"file": trace_path.name, "compressed": pin(compressed),
                              "uncompressed": {"bytes": byte_count, "sha256": digest.hexdigest()},
                              "rows": row_count, "full_byte_readback": True})
    (output / "REPORT.json").write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in ("status", "wire_descriptor_states", "wire_descriptor_routes",
                                                 "callee_contract_states", "callee_contract_routes")}))
    print(json.dumps({"negative_controls": len(report["negative_controls"]),
                      "transcript": report["transcript"], "report": pin((output / "REPORT.json").read_bytes())}))


if __name__ == "__main__":
    main()
