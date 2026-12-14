#!/usr/bin/env python3
"""Port the frozen seeded Half/BF16 VJP into exact common1972; preserve shared GC."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SHA = "958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a"
ORIGINAL_SHA = "44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"
MANIFEST_SHA = "40606c8161afd5610d4639d28de92a8dcc3439198566089934f230efb552c0a5"
ADVIEW_COMPOSER_SHA = "058fc3ad248776f3e1ff44a72898d6e37022949ac6c8fd2ea57568af7542390f"
PREFIX = "u1555_"
FALLBACK = "typed_view_vjp_common_previous_command"
SEED = ("rankn_geometry_count", "rankn_descriptor_valid", "rankn_lookup")
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target:u64 = const() {"value":212}
  selected:bool = compare.eq(opcode,target)
  branch selected vjp(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block vjp(vr:readbuf,vo:mutbuf,vs:mutbuf,vrec:u64,vat:u64,vfloor:u64)
  result:u64 = call(vr,vo,vs,vrec,vat,vfloor) {"function":"u1555_rankn_typed_view_vjp_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"typed_view_vjp_common_previous_command"}
  ret(previous_result)
end
'''

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size,
         "stable whole source read: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed whole source: " + str(path))
    return raw

def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in found}
    need(len(found) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function envelopes")
    return result

def calls(raw, names):
    return CALL.sub(lambda m: m[1] + names.get(m[2].decode(), m[2].decode()).encode() + m[3], raw)

def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one complete declared replacement")
    return raw.replace(before, after, 1)

def rename(raw, before, after):
    old = ("fn " + before + "(").encode()
    need(raw.startswith(old), "exact function declaration")
    return once(raw, old, ("fn " + after + "(").encode())

def closure(bodies, roots):
    seen, todo = set(), list(roots)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        need(name in bodies, "every operation callee exists: " + name)
        seen.add(name)
        todo.extend(m[2].decode() for m in CALL.finditer(bodies[name]))
    return seen

def load_adview(path):
    raw = read(path, ADVIEW_COMPOSER_SHA)
    module = types.ModuleType("fixed_common1972_source_composer")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, identity(raw)

def originals():
    raw = read(HERE / "source-manifest.json", MANIFEST_SHA)
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.typed-view-vjp-common.original-source.v1"
         and manifest["closure_commit"] == "2da292ac2fd80706cd7cdf8889141cf3e19b7738",
         "whole original1555 source manifest")
    need(len(manifest["files"]) == 21
         and {p.name for p in (HERE / "original1555").iterdir()} == set(manifest["files"]),
         "all and only 21 original source files")
    result, inventory = {}, {str(HERE / "source-manifest.json"): identity(raw)}
    for name, row in manifest["files"].items():
        need(Path(name).name == name, "ordinary local original source filename")
        path = HERE / "original1555" / name
        content = read(path, row["sha256"])
        need(len(content) == row["bytes"] and hashlib.sha1(
            b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest() == row["git_blob_sha1"],
            "complete original Git blob: " + name)
        result[name], inventory[str(path)] = content, identity(content)
    return result, inventory

def restore1555(base, closure_raw, inputs, original):
    _, adview, oldproof = base.restore_original(closure_raw, inputs)
    source1542 = closure_raw
    for name in oldproof["changed_originals"]:
        source1542 = once(source1542, inputs[name + ".before.hepta"], inputs[name + ".after.hepta"])
    source1542 += b"".join(inputs[name + ".hepta"] for name in oldproof["added_functions"])
    need(identity(source1542) == dict(bytes=5062247, sha256=base.ORIGINAL_SHA), "whole original1542")
    proof = json.loads(original["whole-derivation.json"])
    need(proof["parent"]["sha256"] == base.ORIGINAL_SHA
         and proof["candidate"]["sha256"] == ORIGINAL_SHA and proof["functions"] == 1555
         and proof["complete_inverse_to1554"] is True and proof["complete_inverse_to1542"] is True,
         "entire frozen1555 derivation")
    need(proof["changed_originals"] == ["command"] and len(proof["added_functions"]) == 13,
         "original1555 finite delta")
    need(original["command.before.hepta"] == adview["command"], "whole original1542 dispatch context")
    original_command = original["command.after.hepta"]
    appended = b"".join(original[name + ".hepta"] for name in proof["added_functions"])
    source1555 = once(source1542, adview["command"], original_command) + appended
    need(identity(source1555) == dict(bytes=5095294, sha256=ORIGINAL_SHA)
         and len(functions(source1555)) == 1555, "entire original1555 reconstructed")
    inverse1542 = once(source1555[:-len(appended)], original_command, adview["command"])
    need(inverse1542 == source1542, "whole1555 to1542 inverse")
    complete = functions(source1555)
    for name in proof["added_functions"]:
        row = proof["added_bodies"][name]
        need(complete[name] == row["text"].encode()
             and identity(complete[name]) == {k: row[k] for k in ("bytes", "sha256")},
             "every complete original appended function")
    lookup = original["rankn_typed_view_vjp_lookup.hepta"]
    need(source1555.endswith(lookup)
         and lookup == proof["helper_after"]["text"].encode()
         and adview["rankn_adview_lookup"] == original["lookup.before.hepta"]
         == proof["helper_before"]["text"].encode(), "entire original read-only lookup derivation")
    previous = once(source1555[:-len(lookup)], original["vjp-command.after.hepta"],
                    original["vjp-command.before.hepta"])
    need(identity(previous) == {k: proof["previous_candidate"][k] for k in ("bytes", "sha256")}
         and len(functions(previous)) == 1554, "entire1555 to1554 inverse")
    for name, row in json.loads(original["lookup-return-map.json"])["complete_originals"].items():
        need(adview[name] == row["text"].encode(), "complete original lookup return-map context")
    return complete, proof

def compose(parent, *, adview_composer=None, closure_source=None):
    parent = Path(parent).resolve(strict=True)
    adview_composer = Path(adview_composer or
        ROOT / "tools/current_runtime/rankn_adview_common_v1/compose.py").resolve(strict=True)
    base, composer_identity = load_adview(adview_composer)
    closure_source = Path(closure_source or base.ROOT /
        "tools/current_runtime/tensor_unified_leaf_where1524_v1/runtime-inactive.hepta").resolve(strict=True)
    parent_raw = read(parent, PARENT_SHA)
    inherited = functions(parent_raw)
    need(len(inherited) == 1972, "exact whole common1972 parent")
    need(not any(re.search(rb'\{"value"\s*:\s*212\}', body)
                 for name, body in inherited.items() if "command" in name), "opcode212 unassigned")
    original, inventory = originals()
    adview_inputs, adview_inventory = base.original_inputs()
    inventory.update(adview_inventory)
    closure_raw = read(closure_source, base.CLOSURE_SHA)
    old, proof = restore1555(base, closure_raw, adview_inputs, original)
    inventory.update({str(parent): identity(parent_raw), str(closure_source): identity(closure_raw),
                      str(adview_composer): composer_identity})
    helpers = [name for name in proof["added_functions"]
               if name != "rankn_typed_view_vjp_previous_command"]
    need(len(helpers) == 12 and set(SEED) <= set(old), "all original VJP functions and strict seed basis")
    existing = {name: ("u1542_" + name if "u1542_" + name in inherited else
                      "u1524_" + name if "u1524_" + name in inherited else name)
                for name in old}
    operation = closure(old, ["rankn_typed_view_vjp_command"])
    numerical = closure(old, ["rankn_typed_view_vjp_tensor"])
    need(len(operation) == 121 and len(numerical) == 72
         and set(proof["operation_data_path_closure"]["bodies"]) == numerical,
         "whole handler/GC closure distinguished from original numerical closure")
    borrowed = sorted(operation - set(helpers))
    rows, differences = {}, set()
    for name in borrowed:
        target = existing[name]
        need(target in inherited, "existing whole dependency: " + name)
        expected = calls(old[name], existing)
        if target != name:
            expected = rename(expected, name, target)
        same = expected == inherited[target]
        rows[name] = dict(current_name=target, original=identity(old[name]),
                          mapped_original=identity(expected), current=identity(inherited[target]),
                          byte_identical_after_symbol_remap=same)
        if not same:
            differences.add(name)
    need(len(borrowed) == 109 and differences ==
         {"rankn_descriptor_valid", "rankn_geometry_count", "to_view_base_release"},
         "all 106 unchanged dependencies and three explicit common-runtime differences")
    release = calls(old["to_view_base_release"], existing)
    release = once(release, b'"function":"u1542_rankn_adview_private_base"',
                   ('"function":"' + base.PRIVATE + '"').encode())
    need(release == inherited["to_view_base_release"]
         and inherited[base.PRIVATE] == base.PRIVATE_BODY,
         "exact current GC private-base gateway preserved")
    names = {name: PREFIX + name for name in helpers + list(SEED)}
    need(len(names) == 15 and not set(names.values()).intersection(inherited)
         and FALLBACK not in inherited, "all new symbols disjoint")
    symbols = dict(existing, **names)
    added, transformations = {}, {}
    for name in helpers + list(SEED):
        target = names[name]
        body = calls(rename(old[name], name, target), symbols)
        if name == "rankn_typed_view_vjp_emit_response":
            body = once(body, b'{"value":166}', b'{"value":212}')
        inverse = body
        if name == "rankn_typed_view_vjp_emit_response":
            inverse = once(inverse, b'{"value":212}', b'{"value":166}')
        inverse = calls(inverse, {value: key for key, value in symbols.items()})
        inverse = rename(inverse, target, name)
        need(inverse == old[name], "entire copied HIA function inverse: " + name)
        added[target] = body
        transformations[target] = dict(original_name=name, original=identity(old[name]),
                                       transformed=identity(body), complete_body_inverse=True)
    added[FALLBACK] = rename(inherited["command"], "command", FALLBACK)
    tail = b"".join(added.values())
    candidate = once(parent_raw, inherited["command"], DISPATCH) + tail
    current = functions(candidate)
    need(len(current) == 1988 and len(added) == 16
         and set(current) == set(inherited) | set(added), "exact complete common1988 function population")
    need([name for name in inherited if inherited[name] != current[name]] == ["command"],
         "every other 1971 whole parent body unchanged")
    need(base.external(current) == base.external(inherited), "no new external runtime dependencies")
    for name, body in {"command": DISPATCH, **added}.items():
        need(list(functions(body)) == [name], "one complete resulting HIA function")
        base.check_ssa(name, body)
    recovered = once(candidate[:-len(tail)], DISPATCH, inherited["command"])
    need(recovered == parent_raw, "entire byte-for-byte common1972 inverse")
    reachable = closure(current, [names["rankn_typed_view_vjp_command"]])
    need(all(names[name] in reachable for name in SEED), "all strict seed helpers are reached")
    for caller, callee in (("rankn_typed_view_vjp_command", "rankn_lookup"),
                           ("rankn_typed_view_vjp_admit", "rankn_descriptor_valid"),
                           ("rankn_lookup", "rankn_descriptor_valid"),
                           ("rankn_descriptor_valid", "rankn_geometry_count")):
        targets = {m[2].decode() for m in CALL.finditer(added[names[caller]])}
        need(names[callee] in targets and callee not in targets,
             "only original private seed validation at the declared call site")
    for spelling, entry in inventory.items():
        need(identity(read(Path(spelling), entry["sha256"])) == entry, "every source input unchanged")

    report = dict(schema="heptatorch.typed-view-vjp-common.source.v1",
        status="PASS_COMPLETE_COMMON1972_AND_ORIGINAL1555_SOURCE_INVERSES",
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=1988,
        parent_source_sha256=PARENT_SHA, parent_functions=1972, unchanged_parent_functions=1971,
        changed_parent_functions=["command"], added_functions=list(added),
        imported_VJP_helpers=12, private_original_seed_helpers=list(SEED),
        original_source_sha256=ORIGINAL_SHA, original_source_bytes=5095294, original_functions=1555,
        complete_parent_inverse=True, complete_original1555_reconstruction=True,
        complete_original1555_to1542_inverse=True, complete_original1555_to1554_inverse=True,
        imported_function_inverses=transformations, borrowed_dependency_classification=rows,
        original_handler_closure_functions=121, original_numerical_closure_functions=72,
        current_handler_closure_functions=len(reachable),
        current_numerical_closure_functions=len(closure(current, [names["rankn_typed_view_vjp_tensor"]])),
        unchanged_borrowed_dependencies=106, classified_common_differences=sorted(differences),
        seed_early_lookup_and_descriptor_refusals_preserved=True,
        current_shared_GC_and_private_base_gateway_preserved=True,
        common_AD_geometry_retains_parent_empty_geometry_repair=True,
        all_other_common_operations_delegated_to_complete_parent=True,
        opcode=212, original_opcode=166, protocol_version=1,
        input_dtypes=[5, 6], base_and_view_rank_domain=[5, 64],
        base_domain="strict enabled leaf; nonempty C-contiguous; at most 262144 elements",
        view_domain="nonempty injective positive-stride geometry within visible base",
        seed_domain="original noAD descriptor, same shape/dtype as view, independent Storage and Version",
        output_domain="independent noAD contiguous full-base gradient, zero offset and initial Version 0",
        numerical_algorithm="zero output then copy original raw16 seed words to distinct base-relative positions",
        input_grad_accumulation=False, automatic_backward=False, multi_edge_autograd=False,
        readonly_original_lookup_preserved=True, native_allocator_failure_qualified=False,
        numerical_reference_cases_planned=24, original_native_qualification_inherited=False,
        parent_native_acceptance_inherited=False, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, inputs=inventory)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--adview-composer", type=Path)
    parser.add_argument("--closure-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    raw, report = compose(args.parent, adview_composer=args.adview_composer,
                          closure_source=args.closure_source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(raw)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "source_bytes", "functions",
          "unchanged_parent_functions", "current_handler_closure_functions",
          "current_numerical_closure_functions", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
