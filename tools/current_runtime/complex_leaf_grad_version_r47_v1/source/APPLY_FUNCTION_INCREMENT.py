"""Exact whole-function source82 overlay; no compiler/native invocation."""
import hashlib,json
from pathlib import Path
RUNTIME="tools/current_runtime/source/runtime.hepta"
OWNER="tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta"
MANIFEST="tools/current_runtime/source/manifest.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def apply(source82,builder,transform,verifier,source_root,limits):
 assert len(source82)==82 and builder.LIMITS==limits and len(limits)==14
 before=dict(source82);root=Path(source_root);manifest=json.loads(before[MANIFEST])
 def binding(values):
  def read(path,sha):
   key="tools/current_runtime/source/"+path.relative_to(root).as_posix();raw=values[key]
   assert pin(raw)["sha256"]==sha;return raw
  return read
 _,oldunits,oldsummary=builder.check_sources(manifest,root,binding(before))
 old=builder.parse_source(before[RUNTIME]);body=old["definitions"][transform.NAME]
 replacement=transform.apply(body);assert transform.inverse(replacement)==body
 proof=verifier.verify(body,replacement,old["signatures"])
 assert before[RUNTIME].count(body)==before[OWNER].count(body)==1
 after=dict(before);after[RUNTIME]=before[RUNTIME].replace(body,replacement,1);after[OWNER]=before[OWNER].replace(body,replacement,1)
 assert "expected_native_sha256"not in manifest and all("expected_object_sha256"not in u for u in manifest["units"])
 amended=json.loads(before[MANIFEST]);amended["runtime"]["sha256"]=pin(after[RUNTIME])["sha256"];amended["runtime"]["instructions"]+=12;amended["runtime"]["blocks"]+=2
 selected=[x for x in amended["units"]if x["name"]=="complex_ad_high_r46_v1"];assert len(selected)==1
 selected[0]["sha256"]=pin(after[OWNER])["sha256"];after[MANIFEST]=encode(amended)
 _,newunits,newsummary=builder.check_sources(amended,root,binding(after));new=builder.parse_source(after[RUNTIME])
 assert set(old["definitions"])==set(new["definitions"])
 assert [n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]]==[transform.NAME]
 assert old["signatures"]==new["signatures"]
 assert new["functions"]==old["functions"]and new["blocks"]==old["blocks"]+2 and new["instructions"]==old["instructions"]+12
 assert len(oldunits)==len(newunits)==64 and oldsummary["module_dependencies"]==newsummary["module_dependencies"]
 for (a,raw,p),(b,changed,t)in zip(oldunits,newunits):
  assert a["name"]==b["name"]and all(p[k]==t[k]for k in("signatures","imports","exports"))
  if a["name"]=="complex_ad_high_r46_v1":assert changed.replace(replacement,body,1)==raw
  else:assert changed==raw and p["calls"]==t["calls"]
 external=lambda us:sum(sum(x.decode()not in parsed["definitions"]for x in builder.CALL.findall(body))for entry,raw,parsed in us for body in parsed["definitions"].values())
 assert external(newunits)==external(oldunits)+4
 assert {k for k in before if before[k]!=after[k]}=={RUNTIME,OWNER,MANIFEST}
 return after,proof
def inverse(after,before,builder,transform,verifier,source_root,limits):
 expected,proof=apply(before,builder,transform,verifier,source_root,limits)
 assert expected==after
 return dict(before)
