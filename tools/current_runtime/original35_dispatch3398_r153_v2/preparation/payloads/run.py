"""Execute every original dispatch source predicate on the exact 8773 subject."""
import ast
import base64
import gzip
import hashlib
import json
import re
import sys
import time
import traceback
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = HERE / "helpers"
OUT = HERE / "actual"
SOURCE = {"bytes": 11133315, "sha256": "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"}
PARENT = {"bytes": 11133259, "sha256": "4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc"}
A38 = {"bytes": 11127081, "sha256": "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"}
CANONICAL = {"bytes": 2664217, "sha256": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}


def need(value, message):
    if not value:
        raise ValueError("actual3398 original dispatch: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(name, value):
    (OUT / name).write_bytes((json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())


def read(name):
    path = HERE / name
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "complete canonical frozen input: " + name)
    return path.read_bytes()


def load(path, name):
    raw = path.read_bytes()
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole helper unchanged during import")
    return module


def functions(raw, count):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    out = {x[1].decode(): x[0] for x in rows}
    need(rows and len(out) == len(rows) == count
         and raw[:rows[0].start()] + b"".join(out.values()) == raw,
         "complete unique ordered function decomposition")
    return out


def source_prefix(raw):
    return raw[:re.search(rb'^fn ', raw, re.M).start()]


def whole_source_bridge(source, a38):
    actual = functions(source, 3398)
    historical = functions(a38, 3397)
    immediate_raw = read("immediate3398-inverse.json")
    immediate = json.loads(immediate_raw)
    need(immediate["schema"] == "heptatorch.sub3398.shared-outplace-immediate-whole-inverse.r153.v1"
         and immediate["effective"] == SOURCE and immediate["original"] == PARENT
         and immediate["changed_functions"] == ["f64binaryad_backward"]
         and immediate["unchanged_complete_functions"] == 3397,
         "complete fixed immediate source inverse")
    name = "f64binaryad_backward"
    current = immediate["effective_function"].encode()
    previous = immediate["original_function"].encode()
    need(actual[name] == current, "whole actual shared-parent backward body")
    before_edit, after_edit = immediate["before"].encode(), immediate["after"].encode()
    need(current.count(after_edit) == previous.count(before_edit) == 1
         and current.replace(after_edit, before_edit, 1) == previous
         and previous.replace(before_edit, after_edit, 1) == current,
         "complete bidirectional immediate body inverse")
    parent = dict(actual)
    parent[name] = previous
    parent_raw = source_prefix(source) + b"".join(parent.values())
    need(pin(parent_raw) == PARENT, "entire exact immediate parent source reconstructed")
    need(sum(actual[n] != parent[n] for n in parent) == 1
         and all(actual[n] == parent[n] for n in parent if n != name),
         "all 3397 other complete bodies unchanged")
    full_raw = read("sub3398-a38-whole-inverses.json")
    full = json.loads(full_raw)
    expected = {"binary", "f64binaryad_backward", "f64binaryad_node_valid",
                "f64binaryad_saved_check", "f64subad_negate_seed"}
    need(set(full) == expected, "all and only four changed bodies plus one new helper")
    restored = dict(parent)
    rows = {}
    for name, row in full.items():
        old_body = row["original_text"].encode()
        new_body = row["effective_text"].encode()
        need(row["complete_inverse"] is True and pin(old_body) == row["original"]
             and pin(new_body) == row["effective"] and parent[name] == new_body,
             "complete fixed body source relation: " + name)
        inverse = new_body
        for edit in reversed(row["edits"]):
            before_edit, after_edit = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] > 0 and inverse.count(after_edit) == edit["count"],
                 "every complete reverse replacement: " + name)
            inverse = inverse.replace(after_edit, before_edit, edit["count"])
        need(inverse == old_body, "whole body inverse equals original bytes: " + name)
        replay = old_body
        for edit in row["edits"]:
            before_edit, after_edit = edit["before"].encode(), edit["after"].encode()
            need(replay.count(before_edit) == edit["count"], "every complete forward replacement: " + name)
            replay = replay.replace(before_edit, after_edit, edit["count"])
        need(replay == new_body, "complete forward round trip: " + name)
        if row["added"]:
            need(name == "f64subad_negate_seed" and name not in historical
                 and old_body == historical["wide_neg_tensor"], "full original added-helper template")
            del restored[name]
        else:
            need(name in historical and historical[name] == old_body, "exact full a38 predecessor body")
            restored[name] = old_body
        rows[name] = dict(original=pin(old_body), effective=pin(new_body),
                          added=row["added"], all_edits=row["edits"],
                          complete_inverse=True, complete_forward_roundtrip=True)
    restored_raw = source_prefix(parent_raw) + b"".join(restored.values())
    need(restored_raw == a38 and pin(restored_raw) == A38
         and list(restored) == list(historical), "entire original a38 bytes and order restored")
    changed = sorted(n for n in historical if historical[n] != actual[n])
    need(changed == ["binary", "f64binaryad_backward", "f64binaryad_node_valid", "f64binaryad_saved_check"],
         "only the four complete changed original functions")
    need(len([n for n in historical if historical[n] == actual[n]]) == 3393,
         "all other 3393 complete original functions unchanged")
    forward = {n: (full[n]["effective_text"].encode() if n in full else historical[n]) for n in parent}
    need(source_prefix(a38) + b"".join(forward.values()) == parent_raw,
         "complete parent forward source reconstruction")
    forward["f64binaryad_backward"] = current
    need(source_prefix(a38) + b"".join(forward.values()) == source,
         "complete actual3398 forward source reconstruction")
    return dict(schema="heptatorch.actual3398-complete-a38-source-bridge.r153.v1",
                source=SOURCE, parent=PARENT, original=A38,
                complete_immediate_inverse=pin(immediate_raw), complete_sub_inverse=pin(full_raw),
                all_3398_functions={n: pin(b) for n, b in actual.items()},
                unchanged_original_functions=3393, changed_original_functions=changed,
                added_functions=["f64subad_negate_seed"], body_relations=rows,
                complete_reverse_and_forward_source_roundtrip=True,
                numeric_behavior_inferred_from_inverse=False,
                original_source_predicates_must_be_reexecuted=True)


def original_statement_inverse():
    original = (H / "run.py").read_text()
    start = original.index(' d=load(H/"command_dispatch.py"')
    end = original.index('\n assert all(pin(Path(p).read_bytes())==expected', start)
    old_block = original[start:end]
    current = read("run.py").decode()
    marker_start = "# BEGIN COMPLETE ORIGINAL13 STATEMENTS\n"
    marker_end = "\n# END COMPLETE ORIGINAL13 STATEMENTS"
    new_block = current[current.index(marker_start) + len(marker_start):current.index(marker_end)]
    journal = json.loads(read("original13-statements-inverse.json"))
    need(pin(original.encode()) == journal["original_controller"]
         and pin(old_block.encode()) == journal["original_block"]
         and pin(new_block.encode()) == journal["derived_block"],
         "complete original controller statement block identities")
    restored = new_block
    for edit in reversed(journal["edits"]):
        need(edit["count"] == 1 and restored.count(edit["after"]) == 1,
             "one complete original controller inverse edit")
        restored = restored.replace(edit["after"], edit["before"], 1)
    need(restored == old_block, "every original source predicate and control statement retained")
    def stages(text):
        return [ast.dump(n.value, include_attributes=False)
                for n in ast.walk(ast.parse(text))
                if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                and isinstance(n.value.func, ast.Name) and n.value.func.id == "stage"]
    old_stages, new_stages = stages(original), stages(current)
    need(len(old_stages) == len(new_stages) == 13 and old_stages == new_stages,
         "all thirteen original complete stage-call ASTs unchanged")
    return dict(journal=journal, original_stage_calls=len(old_stages),
                complete_original_stage_call_ASTs_equal=True, complete_block_inverse=True)


result = dict(schema="heptatorch.actual3398-original13-dispatch-execution.r153.v1",
              status="RUNNING", native_executed=False, Torch_executed=False,
              original33_qualified=False, original35_qualified=False,
              family_unconditional_source_gate_closed=False,
              complete_runtime_Owner_lookup_Hold_observations_still_required=True,
              original_numeric_cases_still_required=True,
              no_automatic_qualification_transfer_to_other_source=True)
OUT.mkdir(exist_ok=False)
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
      "frozen isolated interpreter policy")
 request_raw = read("request.json")
 request = json.loads(request_raw)
 need(request["schema"] == "heptatorch.actual3398-original13-source-request.r153.v1"
      and request["source"] == SOURCE and request["canonical"] == CANONICAL,
      "exact new source proof request")
 before = {name: pin(read(name)) for name in request["inputs"]}
 need(before == request["inputs"], "every complete frozen input before execution")
 source, canonical, a38 = read("actual3398.hepta"), read("canonical800.hepta"), read("actual3397.hepta")
 need(pin(source) == SOURCE and pin(canonical) == CANONICAL and pin(a38) == A38,
      "all three exact complete source subjects")
 result["whole_source_bridge"] = whole_source_bridge(source, a38)
 result["original_statement_inverse"] = original_statement_inverse()
 actual, old = functions(source, 3398), functions(canonical, 800)
# BEGIN COMPLETE ORIGINAL13 STATEMENTS
 d=load(H/"command_dispatch.py","audit_actual3397_complete_dispatch")
 basis=d.load(H/"command_routes_basis.py",d.BASIS,"audit_original_dispatch_basis")
 guard=d.load(H/"bounded_guard.py",d.GUARD,"audit_original_dispatch_guard")
 changed=(H/"command_dispatch_r147.py").read_bytes();prior=(H/"command_dispatch_r146.py").read_bytes()
 inverse=json.loads((H/"command-dispatch-r147-inverse.json").read_bytes())
 assert pin(changed)==inverse["derived"] and pin(prior)==inverse["original"]
 restored=changed.decode()
 for e in reversed(inverse["edits"]):
  off=e["offset"];assert restored[off:off+len(e["after"])]==e["after"]
  restored=restored[:off]+e["before"]+restored[off+len(e["after"]):]
 assert restored.encode()==prior
 derivation_chain=[]
 for current_name,previous_name,inverse_name in (
  ("command_dispatch.py","basis-command-dispatch-v1.py","command-dispatch-r153-v2-inverse.json"),
  ("basis-command-dispatch-v1.py","basis-command-dispatch-a38.py","command-dispatch-r153-inverse.json"),
  ("basis-command-dispatch-a38.py","command_dispatch_r147.py","command-dispatch-r150-inverse.json"),
  ("binary_prefix.py","basis-binary-prefix-a38.py","binary-prefix-r153-inverse.json"),
  ("basis-binary-prefix-a38.py","binary-prefix-r147.py","binary-prefix-r150-inverse.json"),
  ("publisher_domain.py","basis-publisher-domain-a38.py","publisher-domain-r153-inverse.json"),
  ("basis-publisher-domain-a38.py","publisher-domain-r149.py","publisher-domain-r150-inverse.json"),
  ("f64_clone_guard.py","previous-f64-clone-guard.py","f64-helper-inverse.json"),
  ("run.py","previous-driver-r147.py","driver-r150-inverse.json")):
  current_raw=(H/current_name).read_bytes();previous_raw=(H/previous_name).read_bytes()
  journal=json.loads((H/inverse_name).read_bytes())
  assert pin(current_raw)==journal["derived"] and pin(previous_raw)==journal.get("original",journal.get("previous"))
  back=current_raw.decode()
  for edit in reversed(journal["edits"]):
   if "offset" in edit:
    off=edit["offset"];assert back[off:off+len(edit["after"])]==edit["after"]
    back=back[:off]+edit["before"]+back[off+len(edit["after"]):]
   else:
    assert back.count(edit["after"])==1;back=back.replace(edit["after"],edit["before"],1)
  assert back.encode()==previous_raw
  replay=previous_raw.decode()
  for edit in journal["edits"]:
   if "offset" in edit:
    off=edit["offset"];assert replay[off:off+len(edit["before"])]==edit["before"]
    replay=replay[:off]+edit["after"]+replay[off+len(edit["before"]):]
   else:
    assert replay.count(edit["before"])==1;replay=replay.replace(edit["before"],edit["after"],1)
  assert replay.encode()==current_raw
  derivation_chain.append(dict(current=current_name,previous=previous_name,journal=inverse_name,
   current_pin=pin(current_raw),previous_pin=pin(previous_raw),whole_inverse=True,whole_forward_roundtrip=True))
 def function_ast(path,name):
  return ast.dump(next(n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.FunctionDef) and n.name==name),include_attributes=False)
 unchanged_names=("retained_bodies","command_prefixes","command_family_suffix","frame_family_induction",
  "entry_protocol","lookup_domains","command_argument_domain")
 assert all(function_ast(H/"command_dispatch.py",n)==function_ast(H/"command_dispatch_r147.py",n) for n in unchanged_names)
 result["derivation_chain"]=derivation_chain
 result["unchanged_original_predicate_ASTs"]=list(unchanged_names)
 result.update(stages=[],source=pin(source),canonical=pin(canonical),all_thirteen_original_components_retained=True,complete_dispatch_whole_inverse=inverse)
 def stage(name,fn):
  started=time.monotonic();row=dict(name=name,status="FAIL")
  try:row["result"]=fn();row["status"]="PASS_SOURCE_PREDICATE_ONLY"
  except BaseException:row["traceback"]=traceback.format_exc()
  row["seconds"]=time.monotonic()-started;result["stages"].append(row)
  save("report.json",result);print(json.dumps({k:row[k] for k in ("name","status","seconds")},sort_keys=True),flush=True)
 def primitives():
  names=("getr","getw","object_address","dptr","so_uget","tensor_dtype","frame_valid")
  assert all(actual[n]==old[n] for n in names)
  return {n:pin(actual[n]) for n in names}
 stage("all-original-primitive-bodies",primitives)
 stage("retained-whole-body-inverses",lambda:d.actual_retained_bodies(actual,old,basis))
 stage("actual-outer-command-prefixes",lambda:d.command_prefixes(actual,guard))
 stage("actual-family-tail",lambda:d.command_family_suffix(actual,guard,basis))
 stage("actual-frame-family-induction",lambda:d.frame_family_induction(actual,old,guard,basis))
 stage("actual-entry",lambda:d.entry_protocol(actual,old,basis))
 stage("actual-lookup-original-domain",lambda:d.lookup_domains(actual,old,guard))
 stage("actual-command-argument",lambda:d.actual_argument_domain(actual,old,basis))
 stage("original-predicate-delegations",lambda:basis.predicate_routes(actual))
 stage("original-to-command-delegations",lambda:basis.to_command_routes(actual["to_command"],old["to_command"]))
 stage("original-logical-dispatch",lambda:basis.logical_previous_route(actual,old))
 stage("original-owner-offset",lambda:basis.original_owner_offset_path(actual,old))
 stage("original-resource-binary",lambda:d.actual_resource_binary(actual,old,basis))

 binary_controls=[]
 corruptions=[
  ("new-binary-dtype-guard","binary",(
   (b'v17:u64 = const() {"value":4}',b'v17:u64 = const() {"value":0}'),
   (b'v22:u64 = const() {"value":4}',b'v22:u64 = const() {"value":0}'))),
  ("new-binary-original-argument-order","binary",(
   (b'call(previous_s,previous_operation,previous_left,previous_right)',
    b'call(previous_s,previous_operation,previous_right,previous_left)'),)),
  ("new-binary-first-failure-return","binary",(
   (b'v60:u64 = const() {"value":0}',b'v60:u64 = const() {"value":1}'),)),
  ("retained-binary-validation-effect","f64binaryad_previous_binary",(
   (b'{"function":"valid"}',b'{"function":"terror"}'),))]
 for label,name,changes in corruptions:
  bad=dict(actual);body=actual[name]
  for before_edit,after_edit in changes:
   assert before_edit in body;body=body.replace(before_edit,after_edit,1)
  assert body!=actual[name];bad[name]=body
  try:d.actual_resource_binary(bad,old,basis)
  except (ValueError,AssertionError,KeyError) as exc:
   binary_controls.append(dict(name=label,function=name,rejected=True,error=str(exc),
    original=pin(actual[name]),altered=pin(body)))
  else:raise AssertionError("unrejected binary semantic corruption: "+label)
 save("four-binary-controls.json",binary_controls)
 result["new_binary_controls_rejected"]=len(binary_controls)
 result["new_binary_controls"]=pin((OUT/"four-binary-controls.json").read_bytes())

# END COMPLETE ORIGINAL13 STATEMENTS
 need(len(result["stages"]) == 13 and result["new_binary_controls_rejected"] == 4,
      "complete original component and semantic-control populations")
 after = {name: pin(read(name)) for name in request["inputs"]}
 need(after == before and read("request.json") == request_raw,
      "all complete frozen inputs unchanged after the original source predicates")
 result["whole_input_before_after"] = before
 result["all_complete_inputs_unchanged"] = True
 failures = [row["name"] for row in result["stages"] if row["status"] != "PASS_SOURCE_PREDICATE_ONLY"]
 result["failures"] = failures
 result["status"] = "FAIL_ACTUAL_SOURCE_DOMAIN_RETAINED" if failures else "PASS_ALL_ORIGINAL_DISPATCH_COMPONENTS_SOURCE_ONLY"
 save("report.json", result)
except BaseException:
 result.update(status="FAIL_DISPATCH_CONTROLLER_RETAINED", traceback=traceback.format_exc())
 save("report.json", result)
 print(result["traceback"], file=sys.stderr, flush=True)
 raise
full = (OUT / "report.json").read_bytes()
packed = gzip.compress(full, compresslevel=9, mtime=0)
(OUT / "report.json.gz").write_bytes(packed)
(OUT / "report.json.gz.base64").write_bytes(base64.b64encode(packed) + b"\n")
summary = dict(status=result["status"], source=SOURCE, canonical=CANONICAL,
               stages=len(result["stages"]), passed=len(result["stages"])-len(failures),
               failed=len(failures), failures=failures, report=pin(full), gzip=pin(packed),
               all_complete_inputs_unchanged=True, native_executed=False, Torch_executed=False,
               original33_qualified=False, original35_qualified=False,
               family_unconditional_source_gate_closed=False)
save("summary.json", summary)
print(json.dumps(summary, sort_keys=True), flush=True)
raise SystemExit(int(bool(failures)))
