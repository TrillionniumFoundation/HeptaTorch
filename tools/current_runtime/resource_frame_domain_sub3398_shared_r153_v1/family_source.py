"""Conditional source coverage for complete per-entry hardware family traces.

This module deliberately does not claim a global indirect-write theorem. Its
PASS covers source, trial lifetime and the actual ELF ABI required by the trace.
The consumer must independently close every listed runtime trace obligation.
"""
import hashlib
from pathlib import Path
import re
import types

BASIS = dict(bytes=19365, sha256="8e0a063b5de07c427a537d920da4d96eea034ec40de550d5872757b7fb688eda")
ABI = dict(bytes=7736, sha256="aaeb4f5e1e9343268c9f7915f70dcb623cf05880e21bdc3dfe5d1906f82d5be1")
SOURCE = dict(bytes=11133315, sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")
OWNERS = dict(bytes=21232, sha256="deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67")

def need(value, message):
    if not value:
        raise ValueError("resource family trace source coverage: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, bind, expected, name):
    raw = bind(path)
    need(type(raw) is bytes and pin(raw) == expected, "complete frozen helper " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module, raw

def fresh_zero_proof(basis, bodies):
    """Exact modulo512 image of every post-zero initializer write address.

    Since 512 divides 2**64, this argument also covers unsigned wrap. The only
    unknown address input is slots. Its complete residue set is enumerated.
    """
    init = basis.parse(bodies["init_state"])
    sub = basis.parse(bodies["so_state_init"])
    defs = sub["definitions"]
    cache = {}
    def residues(value):
        if value in cache:
            return cache[value]
        if value in sub["params"]:
            need(sub["types"][value] == "u64", "only scalar address formal")
            out = frozenset(range(512))
        else:
            need(value in defs, "complete initializer address definition")
            op, args, attr = defs[value]
            if op == "const":
                need(type(attr.get("value")) is int, "integer address constant")
                out = frozenset([attr["value"] % 512])
            else:
                need(op in {"int.add.wrap", "int.sub.wrap", "int.mul.wrap"}
                     and len(args) == 2 and sub["types"][value] == "u64", "closed unsigned address expression")
                left, right = residues(args[0]), residues(args[1])
                operation = {"int.add.wrap": lambda a, b: a + b,
                             "int.sub.wrap": lambda a, b: a - b,
                             "int.mul.wrap": lambda a, b: a * b}[op]
                out = frozenset(operation(a, b) % 512 for a in left for b in right)
        cache[value] = out
        return out
    calls = [s for s in sub["sites"] if s["op"] == "call"]
    need(len(calls) == 8 and all(s["attr"]["function"] == "so_uput" for s in calls),
         "complete eight-call backing initializer write closure")
    need(not any(s["op"] in basis.WRITE_OPS for s in sub["sites"]), "no other backing initializer primitive")
    writer = basis.parse(bodies["so_uput"])
    stores = [s for s in writer["sites"] if s["op"] in basis.WRITE_OPS]
    need(len(stores) == 1 and stores[0]["op"] == "buffer.store", "one exact byte-store primitive")
    required = (
        'v9:bool = compare.lt(v7,v8)', 'v8:u64 = const() {"value":8}',
        'branch v9 b2(v4,v5,v6,v7) b3(v4)',
        'v18:u64 = const() {"value":139264}',
        'v19:u64 = int.add.wrap(v18,v11)', 'v20:u64 = int.add.wrap(v19,v13)',
        'v24:usize = int.cast(v20) {"mode":"wrap"}', '_ = buffer.store(v10,v24,v25)',
        'v3:u64 = const() {"value":0}', 'jump b1(v0,v1,v2,v3)',
        'v26:u64 = const() {"value":1}', 'v27:u64 = int.add.wrap(v13,v26)',
        'jump b1(v10,v11,v12,v27)',
    )
    need(all(bodies["so_uput"].count(x) == 1 for x in required), "complete eight-iteration shifted-byte store loop")
    family = set(range(4088 % 512, 4096 % 512 or 512))
    rows = []
    for call in calls:
        starts = residues(call["args"][1])
        written = {(139264 + at + byte) % 512 for at in starts for byte in range(8)}
        need(not written & family, "every backing initializer byte avoids family under every slots value")
        rows.append(dict(block=call["block"], line=call["line"], offset_residues=sorted(starts),
                         physical_byte_residues=sorted(written)))
    fills = [s for s in init["sites"] if s["op"] in basis.WRITE_OPS]
    need(len(fills) == 1 and fills[0]["op"] == "buffer.fill_range", "single complete allocation zero fill")
    fill = fills[0]
    need(basis.exact_constants(init, fill["args"][1]) == frozenset([0])
         and basis.exact_constants(init, fill["args"][3]) == frozenset([0]), "zero start and zero byte")
    value = fill["args"][2]
    while init["definitions"][value][0] == "int.cast":
        value = init["definitions"][value][1][0]
    need(init["definitions"][value] == ("buffer.len", [fill["args"][0]], {}), "entire same buffer length zeroed")
    init_calls = [s for s in init["sites"] if s["op"] == "call"]
    need(sorted(s["attr"]["function"] for s in init_calls) == ["putw", "putw", "so_state_init", "so_state_size"],
         "complete initializer call population")
    direct = [s for s in init_calls if s["attr"]["function"] == "putw"]
    offsets = [basis.exact_constants(init, s["args"][1]) for s in direct]
    need(offsets == [frozenset([8]), frozenset([64])], "only direct post-zero header writes at8 and64")
    need(bodies["init_state"].index(fill["line"]) < bodies["init_state"].index(' {"function":"so_state_init"}'),
         "whole zero fill precedes backing/header initialization")
    need(2**64 % 512 == 0 and family == set(range(504, 512)), "wrap-compatible address quotient")
    return dict(status="PASS_COMPLETE_NORMAL_INIT_FAMILY_ZERO", source_functions={name: pin(bodies[name].encode())
                for name in ("init_state", "so_state_init", "so_uput", "putw", "object_address")},
                modulo=512, unsigned_wrap_modulus=2**64, slots_domain=[0, 2**64-1],
                protected_residues=sorted(family), complete_backing_write_sites=rows,
                direct_header_write_intervals=[[8, 16], [64, 72]], zero_fill_complete_allocation=True,
                minimum_allocation_bytes=139264, proof_applies_to_every_normally_completed_init=True,
                earlier_failed_or_trapped_initialization_not_assumed_to_reach_entry=True)

def verify(repository, build_directory, bind):
    repository, build = Path(repository), Path(build_directory)
    basis_path = repository / "tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source_static_basis.py"
    abi_path = repository / "tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/abi_binding.py"
    basis, basis_raw = load(basis_path, bind, BASIS, "fixed_family_static_review")
    review = basis.verify(repository, build, bind)
    need(review["status"] == "BLOCKED_ORIGINAL_RESOURCE_FAMILY_INDIRECT_ADDRESS_PROOF"
         and review["no_intermediate_new_family_for_original_frames"] is None,
         "retain honest original global-static boundary")
    source = basis.stable(build / "runtime.hepta", bind, SOURCE)
    owners = basis.stable(build / "owners.hepta", bind, OWNERS)
    bodies = basis.functions(source)
    initializer = fresh_zero_proof(basis, bodies)
    operations = sorted(set(re.findall(rb"^  [^\n=]+ = ([\w.]+)\(", source, re.M)))
    allowed = {b"bit.and", b"bit.or", b"bit.xor", b"bool.and", b"bool.not", b"bool.or", b"borrow.read",
               b"buffer.copy_range", b"buffer.fill_range", b"buffer.len", b"buffer.load", b"buffer.move_within", b"buffer.store",
               b"call", b"compare.eq", b"compare.ge", b"compare.gt", b"compare.le", b"compare.lt", b"compare.ne", b"const",
               b"int.add.wrap", b"int.cast", b"int.div.checked", b"int.mul.wrap", b"int.rem.checked", b"int.shl.checked",
               b"int.shr.checked", b"int.sub.wrap", b"loan.end", b"select"}
    need(set(operations) == allowed, "complete aggregate has no allocation, resize, drop, pointer construction or unknown operation")
    inventory = review["actual_source_inventory"]
    need(all(not indices for indices in inventory["external_state_parameter_indices"].values()),
         "complete alias propagation passes no state buffer to external helpers")
    additional = {"entry", "ua_frame_family"}
    known = set(inventory["state_parameter_indices"])
    for name in additional:
        calls = set(re.findall(r'\{"function":"([A-Za-z_]\w*)"\}', bodies[name]))
        need(calls <= known | additional, "entry preflight has no unaccounted external delegate")
    owner_bodies = basis.functions(owners)
    need(owners.count(b'{"function":"entry"}') == 1 and
         'm8:mutbuf = borrow.mut(trial8)' in owner_bodies["step_impl"], "single actual trial entry call")
    abi_module, abi_raw = load(abi_path, bind, ABI, "complete_actual_sub3398_shared_abi")
    abi = abi_module.verify(build, bind)
    need(abi["status"] == "PASS_COMPLETE_ACTUAL_SUB3398_SHARED_ENTRY_ABI" and abi["single_entry_owner_call"], "fresh complete actual ABI verification")
    facts = review["proven_narrower_facts"]
    result = dict(schema="heptatorch.resource-family-trace-source-coverage.sub3398.shared.r153.v1",
                  status="PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE",
                  source_sha256=SOURCE["sha256"], owners_sha256=OWNERS["sha256"], native_sha256=abi["native"]["sha256"],
                  fresh_owner_family_zero=True, every_entry_state_minimum_4096=True,
                  every_entry_state_minimum_bytes=facts["object_size_minimum"],
                  clone_and_resize_preserve_family=None,
                  same_capacity_clone_copies_complete_original=facts["same_capacity_clone_copies_complete_original"],
                  resize_clone_copies_first_139264_bytes_before_migration=facts["resize_clone_copies_first_139264_bytes_before_migration"],
                  runtime_entry_initial_family_equals_preframe_required=True,
                  original_opcode_domain=[0, 119], no_intermediate_new_family_for_original_frames=False,
                  runtime_family_trace_required=True, entry_state_base_stable=True,
                  no_untraced_external_state_alias=True, single_entry_owner_call=True,
                  entry_virtual_address=abi["entry_virtual_address"], return_virtual_address=abi["return_virtual_address"],
                  complete_actual_abi=abi, initialization_proof=initializer,
                  complete_aggregate_operations=[x.decode() for x in operations],
                  original_static_review=review,
                  source_coverage_facts=dict(all_entry_calls_use_separate_allocated_trial=True,
                     all_retry_entries_rebind_watch_to_fresh_trial=True, no_state_allocate_resize_or_drop_inside_entry=True,
                     state_base_is_fixed_through_normal_entry_return=True, opaque_external_helpers_receive_no_state_alias=True),
                  runtime_obligations=[
                    "Every original frame has all complete commands in opcode0..119 and an admitted captured preframe Owner.",
                    "The actual native PID remains the same pinned single-threaded ELF; all hardware stops are accounted for until normal return and EOF.",
                    "At every actual entry, including discarded OOM retry trials, capture all64 argument bytes and compare the complete request; state length>=139264 and state+4088 is aligned8.",
                    "At every entry the complete state family word equals the captured original Owner family (zero for an empty Owner); the source migration prefix fact alone is insufficient.",
                    "An execute breakpoint at the verified entry precedes all entry instructions. The8-byte write watchpoint is armed before resumption and remains armed through the verified normal return.",
                    "Every relevant hardware write trap has a complete word read equal to that entry's admitted initial family; transient change and restoration is rejected.",
                    "The verified entry return address equals the captured top-of-stack return and receives its matching return event; unknown signals, lost events, unexpected threads, identity changes and partial captures reject.",
                  ],
                  static_global_indirect_address_proof_complete=False, saved_runtime_evidence_used_as_authority=False,
                  native_or_Torch_executed=False, full_pytorch_rewrite_complete=False)
    need(bind(basis_path) == basis_raw and bind(abi_path) == abi_raw, "all complete code helpers unchanged")
    need(basis.stable(build / "runtime.hepta", bind, SOURCE) == source
         and basis.stable(build / "owners.hepta", bind, OWNERS) == owners, "all complete actual sources unchanged")
    return result
