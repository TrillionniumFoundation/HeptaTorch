"""Verify complete native tensor-path derivations and their full byte inverse."""
import difflib,json
from pathlib import Path
def observe(p,parent):
 report=json.loads(p.read(p.HERE/"kernel-derivation.json"))
 originals={p.sha(raw):raw for raw in p.bodies(parent).values()}
 kernels={name:p.read(p.HERE/name) for name in p.KERNELS}
 for name in ("unary.hepta","forward.hepta","backward.hepta","layout.hepta"):
  raw=p.read(p.HERE/("derivation-inputs/expm1-"+name));originals[p.sha(raw)]=raw
 actual={p.sha(raw):raw for raw in kernels.values()}
 for raw in p.bodies(b"".join(kernels.values()),aggregate=False).values():
  actual[p.sha(raw)]=raw;originals[p.sha(raw)]=raw
 rows=[]
 for record in report["edits"]:
  before=originals[record["original_sha256"]];after=actual[record["derived_sha256"]]
  expected=before.decode()
  for step in record["steps"]:
   kind=step.get("kind")
   if kind=="closed-name-renames":
    for old,new in step["mapping"].items():expected=expected.replace(old,new)
   elif kind=="name-and-new-dispatch":
    expected=expected.replace(step["old_prefix"],step["new_prefix"])
    for role in ("wire","graph"):
     old,new=step[role];expected=expected.replace('"value":'+str(old),'"value":'+str(new))
   else:
    a,b=step["before"],step["after"]
    if kind!="name-prefix":
     p.need(expected.count(a)==step.get("count",1),"exact recorded tensor derivation occurrence")
    expected=expected.replace(a,b)
  p.need(expected.encode()==after,"complete actual native body equals recorded derivation: "+record["name"])
  patches=[];inverse=after
  for tag,a,b,c,d in difflib.SequenceMatcher(None,before,after,autojunk=False).get_opcodes():
   if tag!="equal":patches.append(dict(before_start=a,before_end=b,after_start=c,after_end=d,before_hex=before[a:b].hex(),after_hex=after[c:d].hex()))
  for item in reversed(patches):
   a,b=item["after_start"],item["after_end"]
   p.need(inverse[a:b]==bytes.fromhex(item["after_hex"]),"complete inverse edit bytes")
   inverse=inverse[:a]+bytes.fromhex(item["before_hex"])+inverse[b:]
  p.need(inverse==before,"all original tensor bytes inversely restored")
  rows.append(dict(name=record["name"],before_sha256=p.sha(before),after_sha256=p.sha(after),byte_inverse=patches,complete_original_bytes_restored=True))
 return dict(status="PASS_COMPLETE_RECORDED_TENSOR_SOURCE_INVERSE_ONLY",derivations=rows,new_arithmetic_and_seed_layout_are_new_HIA=True,native_executed=False)
