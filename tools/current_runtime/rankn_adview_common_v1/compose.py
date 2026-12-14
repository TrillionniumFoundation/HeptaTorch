#!/usr/bin/env python3
"""Compose strict Half/BF16 AD views into the complete fixed 1952 runtime.

Every imported HIA body is reversibly renamed. Complete source inverses recover
the 1952 parent and the original 1542 implementation. This is not runtime proof.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SHA = "458ba1a03ea22cc7f81da031feb2281f609d61f9054de9238b598521548e7fbb"
CLOSURE_SHA = "9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"
ORIGINAL_SHA = "329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1"
MANIFEST_SHA = "c2e4cb109b298605516602b565231bca84f908dd281a6660cddce0be754830d8"
PREFIX = "u1542_"
FALLBACK = "rankn_adview_common_previous_command"
QUERY = "rankn_adview_common_write_query"
PRIVATE = "rankn_adview_common_private_base"
VIEWS = ("to_view_base_node", "to_view_base_release")
CHANGES = ("rankn_fill_lookup", "rankn_fill_admit", "so_audit", "rankn_geometry_hold_valid",
           "retained_row_release_original", "half_dtype_audit", "scalar_previous_dtype_audit")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
DISPATCH = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  view_opcode:u64 = const() {"value":211}
  selected:bool = compare.eq(opcode,view_opcode)
  branch selected view(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block view(vr:readbuf,vo:mutbuf,vs:mutbuf,vrec:u64,vat:u64,vfloor:u64)
  result:u64 = call(vr,vo,vs,vrec,vat,vfloor) {"function":"u1542_rankn_adview_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"rankn_adview_common_previous_command"}
  ret(previous_result)
end
'''
PRIVATE_BODY = b'''fn rankn_adview_common_private_base(s:mutbuf,node:u64,incarnation:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,incarnation:u64)
  original:u64 = call(s,node,incarnation) {"function":"rankn_views_base_private"}
  zero:u64 = const() {"value":0}
  present:bool = compare.ne(original,zero)
  branch present accepted(original) adview(s,node,incarnation)
block accepted(pointer:u64)
  ret(pointer)
block adview(ad_s:mutbuf,ad_node:u64,ad_incarnation:u64)
  extended:u64 = call(ad_s,ad_node,ad_incarnation) {"function":"u1542_rankn_adview_private_base"}
  ret(extended)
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
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary whole input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(raw) == before.st_size, "stable complete input: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed complete input: " + str(path))
    return raw

def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {match[1].decode(): match[0] for match in found}
    need(len(result) == len(found) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA functions")
    return result

def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one declared replacement: " + repr(before[:96]))
    return raw.replace(before, after, 1)

def rename(raw, old, new):
    before = ("fn " + old + "(").encode()
    need(raw.startswith(before), "whole function declaration: " + old)
    return once(raw, before, ("fn " + new + "(").encode())

def calls(raw, names):
    return CALL.sub(lambda m: m[1] + names.get(m[2].decode(), m[2].decode()).encode() + m[3], raw)

def external(bodies):
    return {m[2].decode() for body in bodies.values() for m in CALL.finditer(body) if m[2].decode() not in bodies}

def check_ssa(name, body):
    results = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
    parameters = [p.split(b":", 1)[0] for block in re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
                  for p in block.split(b",") if p]
    need(len(results + parameters) == len(set(results + parameters)), "unique SSA definitions: " + name)

def original_inputs():
    raw = read(HERE / "source-manifest.json", MANIFEST_SHA)
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.adview-common.original-source.v1"
         and manifest["closure_commit"] == "2da292ac2fd80706cd7cdf8889141cf3e19b7738", "fixed source manifest")
    originals, inventory = {}, {str(HERE / "source-manifest.json"): identity(raw)}
    for name, entry in manifest["files"].items():
        need(Path(name).name == name and name not in ("", ".", ".."), "local original filename")
        path = HERE / "original1542" / name
        value = read(path, entry["sha256"])
        need(len(value) == entry["bytes"], "complete original " + name)
        blob = hashlib.sha1(b"blob " + str(len(value)).encode() + b"\0" + value).hexdigest()
        need(blob == entry["git_blob_sha1"], "whole imported Git blob: " + name)
        originals[name], inventory[str(path)] = value, identity(value)
    return originals, inventory

def restore_original(closure, originals):
    old = functions(closure)
    need(sha(closure) == CLOSURE_SHA and len(old) == 1524, "complete closure1524")
    proof = json.loads(originals["whole-derivation.json"])
    need(proof["parent"]["sha256"] == CLOSURE_SHA and proof["candidate"]["sha256"] == ORIGINAL_SHA
         and proof["functions"] == 1542 and proof["whole_parent_inverse"] is True, "whole original derivation")
    changes, added = proof["changed_originals"], proof["added_functions"]
    need(set(changes) == {"command", *CHANGES, *VIEWS} and len(added) == 18
         and "rankn_adview_previous_command" in added, "all original changes and additions")
    result = closure
    for name in changes:
        before, after = originals[name + ".before.hepta"], originals[name + ".after.hepta"]
        need(old[name] == before, "whole original before-context: " + name)
        result = once(result, before, after)
    tail = b"".join(originals[name + ".hepta"] for name in added)
    result += tail
    need(identity(result) == dict(bytes=5062247, sha256=ORIGINAL_SHA)
         and len(functions(result)) == 1542, "entire original1542 reconstructed byte for byte")
    inverse = result[:-len(tail)]
    for name in reversed(changes):
        inverse = once(inverse, originals[name + ".after.hepta"], originals[name + ".before.hepta"])
    need(inverse == closure, "complete original1542 to1524 inverse")
    complete = functions(result)
    for item in proof["derivations"]:
        before, after = item["before"]["text"].encode(), item["after"]["text"].encode()
        need(old[item["source"]] == before
             and identity(before) == {k: item["before"][k] for k in ("bytes", "sha256")}, "whole original basis")
        derived = before
        for edit in item["edits"]:
            derived = once(derived, edit["before"].encode(), edit["after"].encode())
        need(derived == after == complete[item["name"]], "whole original derivation replay")
    return old, complete, proof

def compose(parent, closure_source=None):
    parent = Path(parent).resolve(strict=True)
    closure_source = Path(closure_source or ROOT / "tools/current_runtime/tensor_unified_leaf_where1524_v1/runtime-inactive.hepta").resolve(strict=True)
    raw = read(parent, PARENT_SHA)
    inherited = functions(raw)
    need(len(inherited) == 1952, "complete fixed1952 parent")
    need(not any(re.search(rb'\{"value"\s*:\s*211\}', body) for name, body in inherited.items()
                 if "command" in name), "opcode211 unassigned in inherited dispatchers")
    originals, inventory = original_inputs()
    closure = read(closure_source, CLOSURE_SHA)
    previous, original, proof = restore_original(closure, originals)
    inventory[str(parent)], inventory[str(closure_source)] = identity(raw), identity(closure)
    private = {name: "u1524_" + name for name in previous if "u1524_" + name in inherited}
    need(len(private) == 178, "all imported closure private symbols")
    original_names = [name for name in proof["added_functions"] if name != "rankn_adview_previous_command"]
    names = {name: PREFIX + name for name in original_names}
    need(not set(names.values()).intersection(inherited) and not {QUERY, PRIVATE, FALLBACK}.intersection(inherited),
         "all new symbols disjoint from parent")
    symbols, added, transformations = dict(private, **names), {}, {}
    for name in original_names:
        body = calls(rename(original[name], name, names[name]), symbols)
        body = calls(body, {"rankn_write_query": QUERY})
        if name == "rankn_adview_emit_response":
            body = once(body, b'{"value":165}', b'{"value":211}')
        inverse = body
        if name == "rankn_adview_emit_response":
            inverse = once(inverse, b'{"value":211}', b'{"value":165}')
        inverse = calls(inverse, {QUERY: "rankn_write_query"})
        inverse = calls(inverse, {v: k for k, v in symbols.items()})
        inverse = rename(inverse, names[name], name)
        need(inverse == original[name], "whole imported implementation inverse: " + name)
        added[names[name]] = body
        transformations[names[name]] = dict(original=name, before=identity(original[name]), after=identity(body),
                                            entire_body_inverse=True)
    query = originals["rankn_write_query.hepta"]
    need(query == previous["rankn_write_query"], "original query ABI")
    current_query = once(query, b'  v37:u64 = call(s,v36) {"function":"getw"}\n',
                         b'  v37:u64 = call(s,node) {"function":"rankn_views_base_handle"}\n')
    need(inherited["rankn_write_query"] == current_query, "whole existing float query preserved")
    added[QUERY] = rename(query, "rankn_write_query", QUERY)
    added[PRIVATE] = PRIVATE_BODY
    added[FALLBACK] = rename(inherited["command"], "command", FALLBACK)
    before, changed = {}, {}
    for name in CHANGES:
        selected = private.get(name, name)
        expected = calls(previous[name], private)
        if selected != name:
            expected = rename(expected, name, selected)
        need(inherited[selected] == expected, "whole common before-context: " + selected)
        body = calls(original[name], symbols)
        if selected != name:
            body = rename(body, name, selected)
        before[selected], changed[selected] = expected, body
    for name in VIEWS:
        expected = once(previous[name], b'"function":"private_tensor"', b'"function":"rankn_views_base_private"')
        need(inherited[name] == expected, "whole current float private-view method: " + name)
        before[name] = expected
        changed[name] = once(expected, b'"function":"rankn_views_base_private"', ('"function":"' + PRIVATE + '"').encode())
    before["command"], changed["command"] = inherited["command"], DISPATCH
    need(len(added) == 20 and len(changed) == 10, "exact finite integration change set")
    candidate = raw
    for name, body in changed.items():
        candidate = once(candidate, before[name], body)
    tail = b"".join(added.values())
    candidate += tail
    current = functions(candidate)
    need(len(current) == 1972 and set(current) == set(inherited) | set(added), "complete common1972 population")
    need({name for name in inherited if current[name] != inherited[name]} == set(changed)
         and external(current) == external(inherited), "all1942 other inherited bodies and dependencies unchanged")
    for name, body in {**changed, **added}.items():
        need(list(functions(body)) == [name], "one complete resulting HIA function")
        check_ssa(name, body)
    inverse = candidate[:-len(tail)]
    for name in reversed(changed):
        inverse = once(inverse, changed[name], before[name])
    need(inverse == raw, "complete byte-for-byte inverse to1952")
    for spelling, entry in inventory.items():
        need(identity(read(Path(spelling), entry["sha256"])) == entry, "all complete source inputs unchanged")

    report = dict(schema="heptatorch.rankn-adview-common.source.v1", status="PASS_COMPLETE_SOURCE_INVERSES",
        source_sha256=sha(candidate), source_bytes=len(candidate), functions=1972, parent_functions=1952,
        parent_source_sha256=PARENT_SHA, original_source_sha256=ORIGINAL_SHA, original_source_bytes=5062247,
        original_source_functions=1542, original_closure_source_sha256=CLOSURE_SHA,
        complete_parent_inverse=True, complete_original1542_reconstruction=True,
        original_derivation_count=len(proof["derivations"]), changed_parent_functions=list(changed),
        unchanged_parent_functions=1942, added_functions=list(added), imported_implementation_functions=17,
        entire_imported_function_inverses=transformations, shared_float_query_unchanged=True,
        shared_float_private_gateway_unchanged=True, opcode=211, original_opcode=165, protocol_version=1,
        original_fill_opcode=163, current_fill_opcode=201, original_leaf_opcode=164, current_leaf_opcode=202,
        original_cases=[36, 37, 38, 39], input_dtypes=[5, 6], ranks=[5, 64],
        view_base="strict ordinary requires-grad leaf; no nested or nonleaf bases",
        mutation="grad-enabled leaf-view fill refuses; no_grad fill preserves both real base references",
        typed_numerical_backward=False, native_allocator_failure_qualified=False, native_executed=False,
        runtime_qualified=False, parent_native_acceptance_inherited=False, full_pytorch_rewrite_complete=False,
        inputs=inventory)
    return candidate, report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--closure-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent, args.closure_source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source_sha256", "source_bytes", "functions",
                                          "changed_parent_functions", "unchanged_parent_functions",
                                          "native_executed")}, sort_keys=True))

if __name__ == "__main__":
    main()
