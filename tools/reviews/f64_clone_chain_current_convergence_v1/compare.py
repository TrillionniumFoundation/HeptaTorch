#!/usr/bin/env python3
"""Read-only whole-function convergence audit. No Torch, native, or source writes."""
import argparse, collections, hashlib, json, re
from pathlib import Path
EXPECTED = {
 "3061": (10020515, "c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"),
 "3125": (10237090, "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"),
}
ROOTS = ["clone","native_memory_format_clone","f64clone_root_backward","f64clone_copy_valid","f64clone_leaf_valid","f64ad_node_valid","f64ad_chain_check","typedclone2711_previous_tensor_row_release","command_argument"]
VERIFIED = {"f64clone_contract_matches":"f64inplacead_contract_matches","f64clone_dispatch_previous_command_argument":"unifiedhalf2876_previous_command_argument","f64clone_previous_clone":"f64mmad2806_previous_clone","f64clone_previous_f64ad_backward":"f64mmad2806_previous_f64ad_backward","f64clone_previous_f64ad_chain_check":"f64mmad2806_previous_f64ad_chain_check","f64clone_previous_f64ad_node_valid":"f64mmad2806_previous_f64ad_node_valid","f64clone_previous_f64ad_step":"f64inplacead_previous_f64ad_step","f64clone_previous_native_memory_format_clone":"native_memory_format_clone","f64clone_previous_tensor_row_release":"trainingf64_previous_typedclone2711_previous_tensor_row_release","unifiedinplace_canonical_clone":"clone","unifiedinplace_canonical_f64ad_backward":"f64ad_backward","unifiedinplace_previous_command_argument":"trainingf64_previous_command_argument","unifiedinplace_previous_f64ad_node_valid":"f64ad_node_valid","f64clone_gradient_copy":"f64inplacead_gradient_copy","f64clone_leaf_valid":"f64inplacead_leaf_valid"}
CALLEE_RENAMES = {"f64clone_gradient_copy":{"f64clone_contract_matches":"f64inplacead_contract_matches"},"f64clone_leaf_valid":{"f64clone_previous_f64ad_node_valid":"f64mmad2806_previous_f64ad_node_valid"}}
FN = re.compile(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", re.M | re.S)
CALL = re.compile(rb'"function":"([A-Za-z0-9_]+)"')
def pin(raw):
 return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def parse(path, label):
 raw = path.read_bytes()
 size, digest = EXPECTED[label]
 assert len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, (label, "whole source mismatch")
 matches = list(FN.finditer(raw))
 assert len(matches) == int(label)
 functions = {}
 cursor = len(b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n")
 assert raw[:cursor] == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
 for m in matches:
  assert m.start() == cursor, (label, "unconsumed top-level bytes", cursor)
  k = m[1].decode()
  assert k not in functions
  functions[k] = m[0]
  cursor = m.end()
 assert cursor == len(raw), (label, "unconsumed suffix", cursor)
 return raw, functions
def decl(raw, name):
 return re.sub(rb"^fn [A-Za-z0-9_]+\(", b"fn " + name.encode() + b"(", raw, count=1)
def calls(raw):
 return sorted(set(x.decode() for x in CALL.findall(raw)))
def closure(f, roots):
 found, external, todo = set(), set(), list(roots)
 while todo:
  k = todo.pop()
  if k in found: continue
  if k not in f: external.add(k); continue
  found.add(k)
  todo.extend(calls(f[k]))
 return sorted(found), sorted(external)
def main():
 p = argparse.ArgumentParser()
 p.add_argument("--old", type=Path, required=True)
 p.add_argument("--current", type=Path, required=True)
 p.add_argument("--output", type=Path, required=True)
 a = p.parse_args()
 oldraw, old = parse(a.old, "3061")
 curraw, cur = parse(a.current, "3125")
 aliases = []
 for left, right in VERIFIED.items():
  raw = decl(old[left], right)
  edits = []
  for x, y in CALLEE_RENAMES.get(left, {}).items():
   before = ('"function":"' + x + '"').encode()
   after = ('"function":"' + y + '"').encode()
   n = raw.count(before); assert n > 0
   raw = raw.replace(before, after)
   edits.append({"before": x, "after": y, "count": n})
  assert raw == cur[right], (left, right, "whole alias mismatch")
  inverse = raw
  for x, y in reversed(list(CALLEE_RENAMES.get(left, {}).items())):
   inverse = inverse.replace(('"function":"' + y + '"').encode(), ('"function":"' + x + '"').encode())
  assert decl(inverse, left) == old[left], (left, "whole inverse mismatch")
  aliases.append({"old":left, "current":right, "old_identity":pin(old[left]), "current_identity":pin(cur[right]), "callee_edits":edits, "whole_inverse":True})
 oldclosure, oldext = closure(old, ROOTS)
 current_roots = sorted(set(VERIFIED.get(k,k) for k in ROOTS if VERIFIED.get(k,k) in cur))
 curclosure, curext = closure(cur, current_roots)
 rows = []
 for k in oldclosure:
  state = "unchanged" if k in cur and cur[k] == old[k] else "changed" if k in cur else "missing"
  rows.append({"name":k,"old":pin(old[k]),"current":pin(cur[k]) if k in cur else None,"status":state,"calls":calls(old[k]),"verified_alias":VERIFIED.get(k)})
 result = {"schema":"heptatorch.clone-chain-convergence-full-source-replay.v1","status":"PASS_SOURCE_COMPARISON_ONLY",
  "inputs":{"old":{"path":str(a.old),**pin(oldraw)},"current":{"path":str(a.current),**pin(curraw)}},
  "aliases":aliases, "old_roots":ROOTS, "old_closure":rows,"old_external":oldext,
  "current_roots":current_roots,"current_closure":[{"name":k,**pin(cur[k]),"calls":calls(cur[k])} for k in curclosure],
  "current_external":curext,"missing_all":sorted(set(old)-set(cur)),
  "changed_all":sorted(k for k in old if k in cur and old[k]!=cur[k]),
  "new_all":sorted(set(cur)-set(old)),
  "native_executed":False,"torch_executed":False,"qualification_transferred":False}
 assert a.old.read_bytes()==oldraw and a.current.read_bytes()==curraw
 a.output.parent.mkdir(parents=True, exist_ok=True)
 with a.output.open("x", encoding="utf-8") as h: json.dump(result,h,indent=2,sort_keys=True); h.write("\n")
 print(json.dumps({"output":str(a.output),"identity":pin(a.output.read_bytes()),"old_closure":len(oldclosure),"current_closure":len(curclosure),"aliases":len(aliases)}))
if __name__ == "__main__":
 main()
