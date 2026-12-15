#!/usr/bin/env python3
"""Integrate the complete bounded mixed-view donor with the exact dual training image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2330
PREFIX = "hianesteddual"
BASE = dict(bytes=6837493, sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d")
DONOR = dict(bytes=6896057, sha256="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd")
MODULES = {
    "dual_options_training_v1/compose.py": "8736e9b1974ef0285fd13afe9b57cdf9b7c01e07e400c09924e1bf02ddffdcfe",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "cross_family_views_v1/compose.py": "7cbab8f54fce74bcc37683d8bfa6eb9c896aa998ba8ff73c8283d60b797ce750",
    "cross_family_views_v1/emit.py": "9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb",
    "cross_family_views_v2/compose.py": "aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418",
    "cross_family_views_v3/compose.py": "9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf",
    "cross_family_contract_v1/compose.py": "3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c",
    "cross_family_contract_v1/kernels.hepta": "6464461170fb30d44a05114ca76bae313e3669ac12c9c6e4df1cfce8ef1e767c",
}
ACTUAL = {
    "canonical", "exact_storage", "gradient_contract", "leaf_contract", "existing_view_contract",
    "metadata", "view_meta", "leaf_valid", "chain_current", "attach217", "backward",
    "leaf_lookup", "gradient_lookup", "create220", "create217", "command", "emit_response",
    "gradient_canonical", "gradient_exact_storage",
}
CALL_EDITS = {
    "view_meta": {"cross217220_previous_tb221_view_meta": ("tb221_view_meta", 1)},
    "leaf_valid": {"cross217220_previous_tb221_leaf_valid": ("tb221_leaf_valid", 1)},
    "chain_current": {"tb221_source_leaf": ("cross217220_source_leaf", 1)},
    "attach217": {"tb221_source_leaf": ("cross217220_source_leaf", 1),
                  "tb221_chain_leaf": ("cross217220_chain_leaf", 1)},
    "backward": {"tb221_chain_leaf": ("cross217220_chain_leaf", 1)},
    "create220": {"tb221_source_leaf": ("cross217220_source_leaf", 1),
                  "tb221_create": ("cross217220_create_core", 1)},
    "command": {"tb221_lookup": ("cross217220_lookup", 4)},
    # The old opt-in image had no optimizer ownership. Its empty leaf gate
    # used the zero-private-reference predecessor directly. Admit the exact
    # current complete owned/unowned base policy, then check the entire
    # inherited unbound layout; the original binding and geometry checks below
    # remain unchanged. No training, numerical or release body is modified.
    "leaf_contract": {"tb220_previous_base_valid": ("u1542_rankn_adview_base_valid", 1),
                      "typed_autograd217_base_structure": ("tosgd_unbound_layout", 1)},
}
CLONES = {
    "cross217220_chain_leaf": ("tb221_chain_leaf", {
        "tb221_view_meta": ("cross217220_view_meta", 2),
        "tb221_leaf_valid": ("cross217220_leaf_valid", 1)}),
    "cross217220_source_leaf": ("tb221_source_leaf", {
        "tb221_leaf_valid": ("cross217220_leaf_valid", 1),
        "tb221_chain_leaf": ("cross217220_chain_leaf", 1)}),
    "cross217220_create_core": ("tb221_create", {
        "tb221_source_leaf": ("cross217220_source_leaf", 1),
        "tb221_chain_leaf": ("cross217220_chain_leaf", 1)}),
}
LOOKUP_BEFORE = b'  b7:u64 = call(b5,b6) {"function":"tb221_source_valid"}\n'
LOOKUP_AFTER = b'''  nested_zero:u64 = const() {"value":0}
  nested_leaf:u64 = call(b5,b6,nested_zero) {"function":"cross217220_source_leaf"}
  nested_valid:bool = compare.ne(nested_leaf,nested_zero)
  nested_one:u64 = const() {"value":1}
  b7:u64 = select(nested_valid,nested_one,nested_zero)
'''


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "complete ordinary single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and len(raw) == before.st_size,
         "whole source input stable")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def adapted(original, name, destination, mapping, primitives):
    body = primitives.rename(original, name, destination) if name != destination else original
    edits = []
    for old, (new, count) in mapping.items():
        before = ('"function":"' + old + '"').encode()
        after = ('"function":"' + new + '"').encode()
        need(body.count(before) == count and before != after and after not in body,
             "exact declared complete callee adaptation: " + destination + "/" + old)
        body = body.replace(before, after)
        edits.append(dict(before=before.decode(), after=after.decode(), count=count))
    inverse = body
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == edit["count"], "exact full callee inverse")
        inverse = inverse.replace(after, before)
    if name != destination:
        inverse = primitives.rename(inverse, destination, name)
    need(inverse == original, "whole original function recovered: " + destination)
    return body, dict(original=name, destination=destination, before=identity(original), after=identity(body),
                      callee_edits=edits, whole_body_inverse=True)


def command(emitter):
    types = ["readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64"]
    f = emitter.F("command", types)
    r, response, state, at, to, length = f.args
    opcode = f.call("getr", r, at)
    f.br(f.cmp("eq", opcode, f.c(2300)), "nested", f.args, "previous", f.args)
    values = f.block("nested", types)
    f.ret(f.call("cross217220_command", *values))
    values = f.block("previous", types)
    f.ret(f.call("cross217220_previous_command", *values))
    return f.finish().encode()


def compose(parent, parent_admission, base, donor, donor_admission):
    paths = {n: Path(p).resolve(strict=True) for n, p in (
        ("parent", parent), ("parent_admission", parent_admission),
        ("base", base), ("donor", donor), ("donor_admission", donor_admission))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[k] == v for k, v in expected.items()), "whole exact input: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "unchanged repeated source")
        inputs[str(path)] = fact
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "nested_dual_complete_source")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "nested_dual_complete_ssa")
    call_checker = load(CURRENT / "rankn_roll_actual_v1/compose.py", "nested_dual_complete_calls")
    predecessor = load(CURRENT / "dual_options_training_v1/compose.py", "nested_dual_exact_training")
    cross = load(CURRENT / "cross_family_views_v3/compose.py", "nested_dual_exact_cross2230")
    emitter = load(CURRENT / "cross_family_views_v1/emit.py", "nested_dual_fixed_emitter")

    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    keys = ("parent", "parent_admission", "base", "training")
    rebuilt, proof = predecessor.compose(*(Path(parent_proof["arguments"][key]) for key in keys))
    need(rebuilt == parent_raw and proof == parent_proof and proof["functions"] == 2307,
         "entire exact dual-options2307 composition and every ancestor inverse reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    base_raw = capture(paths["base"], BASE)
    need(identity(base_raw) == parent_proof["isolated_training_base"], "same complete2191 source ancestry")
    donor_raw = capture(paths["donor"], DONOR)
    donor_proof = json.loads(capture(paths["donor_admission"]))
    role = Path(donor_proof["parent"]["path"])
    rebuilt_donor, proof_donor = cross.compose(paths["base"], role)
    need(rebuilt_donor == donor_raw and proof_donor == donor_proof,
         "whole exact depth2230 donor and original2230/2228/2191 source inverses reexecuted")
    capture(role)
    role_proof = json.loads(capture(role.parent / "source-admission.json"))
    first = Path(role_proof["parent"]["path"])
    capture(first)
    capture(first.parent / "source-admission.json")

    p, b, x = (primitives.functions(raw) for raw in (parent_raw, base_raw, donor_raw))
    need((len(p), len(b), len(x)) == (2307, 2191, 2230), "all three whole function populations")
    gates = set(emitter.COMMON_GATEWAYS) | {"command", "state_header", "ua_frame_family"}
    aliases = {"cross217220_previous_" + name for name in gates}
    actual = {"cross217220_" + name for name in ACTUAL}
    need(len(gates) == len(aliases) == 20 and len(actual) == 19,
         "exact frozen mixed-view gateway/helper census")
    need(set(x) - set(b) == aliases | actual and not (aliases | actual) & set(p),
         "all39 donor additions accounted for; no receiving-name collision")
    need({n for n in b if x[n] != b[n]} == gates, "exact20 obsolete global-mode gateways")
    replacements, _ = emitter.generate({n: body.decode() for n, body in b.items()})
    need(all(x[n] == replacements[n].encode() for n in gates),
         "complete original mode-specific gateways regenerated, never installed")
    need(all(x["cross217220_previous_" + n] == primitives.rename(b[n], n, "cross217220_previous_" + n)
             for n in gates), "every original whole predecessor alias")
    base_inverse = HEADER + b"".join(
        primitives.rename(x["cross217220_previous_" + n], "cross217220_previous_" + n, n)
        if n in gates else x[n] for n in b)
    need(base_inverse == base_raw, "entire original2191 inverse from the complete donor")

    merged = dict(p)
    body_proofs = {}
    for name in x:
        if name not in actual or name == "cross217220_metadata":
            continue
        suffix = name.removeprefix("cross217220_")
        merged[name], body_proofs[name] = adapted(x[name], name, name, CALL_EDITS.get(suffix, {}), primitives)
    merged["cross217220_previous_command"] = primitives.rename(p["command"], "command", "cross217220_previous_command")
    for destination, (original, mapping) in CLONES.items():
        merged[destination], body_proofs[destination] = adapted(p[original], original, destination, mapping, primitives)
    lookup = primitives.rename(p["tb221_lookup"], "tb221_lookup", "cross217220_lookup")
    need(lookup.count(LOOKUP_BEFORE) == 1 and LOOKUP_AFTER not in lookup, "one exact complete lookup admission")
    lookup = lookup.replace(LOOKUP_BEFORE, LOOKUP_AFTER, 1)
    recovered_lookup = primitives.rename(lookup.replace(LOOKUP_AFTER, LOOKUP_BEFORE, 1),
                                         "cross217220_lookup", "tb221_lookup")
    need(recovered_lookup == p["tb221_lookup"], "whole original public lookup recovered")
    merged["cross217220_lookup"] = lookup
    body_proofs["cross217220_lookup"] = dict(original="tb221_lookup", before=identity(p["tb221_lookup"]),
        after=identity(lookup), before_context=LOOKUP_BEFORE.decode(), after_context=LOOKUP_AFTER.decode(),
        whole_body_inverse=True, stale_version_read_and_release_allowed=True,
        canonical_rank_count_depth_and_all_parent_identity_constraints=True)
    merged["tb221_metadata"] = primitives.rename(x["cross217220_metadata"], "cross217220_metadata", "tb221_metadata")
    merged["command"] = command(emitter)
    added = set(merged) - set(p)
    need(len(merged) == FUNCTIONS and len(added) == 23 and
         {n for n in p if merged[n] != p[n]} == {"command", "tb221_metadata"},
         "exact23 additions and only dispatcher/provenance-recognizer replacements")
    need(all(merged[n] == p[n] for n in p if n not in {"command", "tb221_metadata"}),
         "every complete existing numeric, VJP, training, layout, gradient, Owner and release body unchanged")
    for name in ("tb221_view_meta", "tb221_leaf_valid", "tb221_chain_leaf", "tb221_source_leaf",
                 "tb221_create", "tb221_lookup", "tb221_backward", "tb221_vjp_tensor",
                 "tb221_graph_node_release_ordered", "state_header", "entry"):
        need(merged[name] == p[name], "legacy entry and operation domain preserved: " + name)
    need(not any(n.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for n in merged),
         "no session-family implementation imported")
    family = {n: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for n, body in merged.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [n for n, body in merged.items() if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not offsets, "whole candidate contains no Owner mode selector or compatibility shim")

    candidate = HEADER + b"".join(merged.values())
    need(primitives.functions(candidate) == merged, "complete candidate extent and ordered declarations")
    parent_inverse = HEADER + b"".join(
        primitives.rename(merged["cross217220_previous_command"], "cross217220_previous_command", "command")
        if n == "command" else p[n] if n == "tb221_metadata" else merged[n] for n in p)
    need(parent_inverse == parent_raw, "complete2307 image recovered byte for byte")
    restored = {}
    for name in x:
        if name in b:
            restored[name] = replacements[name].encode() if name in gates else b[name]
        elif name in aliases:
            original = name.removeprefix("cross217220_previous_")
            restored[name] = primitives.rename(b[original], original, name)
        elif name == "cross217220_metadata":
            restored[name] = primitives.rename(merged["tb221_metadata"], "tb221_metadata", name)
        else:
            body = merged[name]
            for edit in reversed(body_proofs[name]["callee_edits"]):
                a, z = edit["before"].encode(), edit["after"].encode()
                need(body.count(z) == edit["count"], "whole donor callee inverse")
                body = body.replace(z, a)
            restored[name] = body
    donor_inverse = HEADER + b"".join(restored.values())
    need(donor_inverse == donor_raw, "entire2230 donor recovered from emitted helpers and original mode ancestry")
    need(primitives.external(merged) == primitives.external(p), "no new external native dependency")
    for name, body in merged.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete native ABI bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = call_checker.audit(merged, call_checker.functions(rng))
    dependencies = {}
    for name in sorted(actual):
        for callee in primitives.direct(x[name]):
            if callee in p and callee in x:
                need(primitives.abi(p[callee]) == primitives.abi(x[callee]), "complete inherited callee ABI")
                dependencies[callee] = dict(donor=identity(x[callee]), receiving=identity(p[callee]),
                    receiving_body_preserved=merged[callee] == p[callee],
                    same_body=x[callee] == p[callee])
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "whole source producer/input unchanged")
    report = dict(schema="heptatorch.nested-dual-options.source.v1",
        status="PASS_COMPLETE_NESTED_DUAL_OPTIONS_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], arguments={k: str(v) for k, v in paths.items()},
        parent=identity(parent_raw), donor=identity(donor_raw), base=identity(base_raw),
        changed_parent_functions=["command", "tb221_metadata"], added_functions=sorted(added),
        complete_parent_inverse=True, complete_donor_inverse=True, complete_base_inverse=True,
        complete_parent_and_donor_admissions_reexecuted=True, scoped_body_inverses=body_proofs,
        scoped_lookup_prevents_legacy_domain_leak=True,
        old_global_mode_gateways_imported=False, old_family_refusal_qualification_transferred=False,
        complete_original_training_numeric_state_owner_and_release_bodies_unchanged=True,
        existing_view_and_leaf_validator_bodies_unchanged=True,
        only_new_opcode2300_uses_canonical_and_depth8_contract=True,
        owned_empty_leaf_uses_current_complete_base_and_original_owned_unbound_layout=True,
        shared_gradient_role_contracts_and_binding_checks_preserved=True,
        per_node_provenance_metadata=dict(bytes=64, creator217_magic=str(emitter.MAGIC_217),
            creator220_magic=str(emitter.MAGIC_220), all_original_self_parent_leaf_incarnations_checked=True),
        no_session_family_selector=True,
        selector_census=dict(functions=len(merged), family_callees=family, selector_offset_functions=offsets),
        new_opcodes=[2300], new_optimizer_kinds=[], new_request_modes=[],
        complete_direct_callee_abi_dependencies=dependencies, complete_call_audit=call_audit, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        mixed_training_coupling_qualified=False, nested_runtime_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "parent-admission", "base", "donor", "donor-admission", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "complete source assertions enabled")
    source, report = compose(args.parent, args.parent_admission, args.base, args.donor, args.donor_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "whole emitted source readback")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
