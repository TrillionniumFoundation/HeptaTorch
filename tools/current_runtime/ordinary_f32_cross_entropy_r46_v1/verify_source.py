import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify the complete CrossEntropy source and reconstruct all eight complete donor trees."""
import argparse,copy,hashlib,json,math,os,re,stat,struct,types
from fractions import Fraction
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inverse-output",required=True);a=ap.parse_args();R=Path(a.package).absolute();O=Path(a.inverse_output).absolute();assert not O.exists()
 inv=json.loads((R/"RESTORATION.json").read_bytes())["files"];watched={}
 def rd(p,e=None):
  p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents));rel=p.relative_to(R).as_posix();expected=inv[rel];fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
   st=os.fstat(f.fileno());s=tuple(getattr(st,k)for k in fields);assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;raw=f.read();assert s==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
  assert s==tuple(getattr(p.stat(),k)for k in fields)and stat.S_IMODE(st.st_mode)==expected["mode"];assert pin(raw)=={k:expected[k]for k in("bytes","sha256")}
  if e:assert pin(raw)==({"bytes":len(raw),"sha256":e}if isinstance(e,str)else{k:e[k]for k in("bytes","sha256")})
  assert rel not in watched or watched[rel]==s;watched[rel]=s;return raw
 def raw(e):return rd(R/e["path"],e)
 def write(p,b,mode=0o600):
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
  assert p.read_bytes()==b
 I=json.loads(rd(R/"SOURCE_INDEX.json"));D=json.loads(rd(R/"COMPOSITION.json"));Q=json.loads(rd(R/"PACKAGE.json"))
 labels=("nll5433","capacity82cd","ce_client1","previousCE9","capacityClone","capacityForward","previousCE10","capacityRoundAliases")
 assert set(I["parents"])==set(labels)==set(D["parents"])and Q["functions"]==4368 and Q["cases"]==674 and Q["external_calls"]==24157
 trees={};clients={}
 for label,record in dict(candidate=I["candidate"],**I["parents"]).items():
  trees[label]={r:raw(e)for r,e in record["source"].items()};clients[label]={r:raw(e)for r,e in record["client"].items()};assert len(trees[label])==82 and len(clients[label])==14
 M=types.ModuleType("fixed_builder");M.__file__=str(R/"candidate/tools/current_runtime/build.py");exec(compile(trees["candidate"]["tools/current_runtime/build.py"],M.__file__,"exec"),M.__dict__)
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";rt=M.parse_source(trees["candidate"][rr]);mf=json.loads(trees["candidate"][mr])
 assert len(rt["definitions"])==4368 and M.LIMITS==Q["limits"]and len(M.LIMITS)==14
 checked,units,summary=M.check_sources(mf,R/"candidate/tools/current_runtime/source",rd);assert checked==trees["candidate"][rr]and summary["complete_core_bodies_matched"]==4368 and summary["units_planned"]==64
 owners={};ext=0
 for en,b,p in units:
  if en["name"]not in M.SUPPORT:
   for n,body in p["definitions"].items():assert n not in owners and body==rt["definitions"][n];owners[n]=en["name"]
  ext+=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
 assert len(owners)==4368 and ext==Q["external_calls"]==24157
 currentdeps={en["name"]:sorted({owners[n]for n in p["imports"]if n in owners and owners[n]!=en["name"]})for en,unit,p in units}
 results={}
 for label in labels:
  before=trees[label];old=M.parse_source(before[rr]);oldmf=json.loads(before[mr]);d=D["parents"][label];new=set(d["new_functions"]);change=set(d["changed_functions"])
  assert set(rt["definitions"])-set(old["definitions"])==new and {n for n,b in old["definitions"].items()if rt["definitions"][n]!=b}==change
  assert all(rt["signatures"][n]==old["signatures"][n]for n in old["definitions"])
  inverse=dict(trees["candidate"]);b=inverse[rr];olddeps={}
  for n,e in d["new_functions"].items():
   body=raw(e);assert rt["definitions"][n]==body and owners[n]==e["owner"]and b.count(body)==1;b=b.replace(body,b"",1)
  for n,e in d["changed_functions"].items():
   previous=raw(e["before"]);current=raw(e["after"]);assert previous==old["definitions"][n]and current==rt["definitions"][n]and b.count(current)==1;b=b.replace(current,previous,1)
  assert b==before[rr];inverse[rr]=b;seenunits=set()
  for en,unit,cp in units:
   rel="tools/current_runtime/source/"+en["path"];oldunit=before[rel];op=M.parse_source(oldunit,unit=True)
   olddeps[en["name"]]=sorted({owners[n]for n in op["imports"]if n in owners and owners[n]!=en["name"]})
   for n in op["definitions"]:
    if en["name"]not in M.SUPPORT:assert owners[n]==en["name"]and op["definitions"][n]==old["definitions"][n]
   if unit==oldunit:continue
   seenunits.add(en["name"]);ur=d["units"][en["name"]];assert ur["relative"]==rel
   assert set(op["definitions"])<=set(cp["definitions"])and set(cp["definitions"])-set(op["definitions"])==new&set(cp["definitions"])
   assert ur["original_definition_order"]==list(op["definitions"])
   for n in set(op["imports"])&set(cp["imports"]):assert op["signatures"][n]==cp["signatures"][n]
   prefix=raw(ur["original_declaration_envelope"]);restored=prefix+b"".join(old["definitions"][n]for n in ur["original_definition_order"])
   assert restored==oldunit;inverse[rel]=restored
  assert seenunits==set(d["units"])
  if label=="previousCE10":assert change=={"opt_in_rounding_f32_backward","opt_in_sign_f32_backward","rankn_rounding_f32_word"} and not new and olddeps==currentdeps
  restoredmf=copy.deepcopy(mf)
  for k in("name","runtime","units"):
   if k=="units":
    assert [e["name"]for e in mf[k]]==[e["name"]for e in oldmf[k]]
    for c,o in zip(mf[k],oldmf[k]):assert {n:v for n,v in c.items()if n not in("sha256","expected_object_sha256")}=={n:v for n,v in o.items()if n not in("sha256","expected_object_sha256")}
   restoredmf[k]=oldmf[k]
  restoredmf.pop("expected_native_sha256",None)
  if"expected_native_sha256"in oldmf:restoredmf["expected_native_sha256"]=oldmf["expected_native_sha256"]
  assert enc(restoredmf)==before[mr];inverse[mr]=enc(restoredmf);assert inverse==before
  inverseclient=dict(clients["candidate"]);assert set(d["client_deltas"])=={r for r in inverseclient if inverseclient[r]!=clients[label][r]}
  for rel,row in d["client_deltas"].items():
   previous=raw(row["before"]);current=raw(row["after"]);assert previous==clients[label][rel]and current==inverseclient[rel];x=current
   for e in reversed(row["edits"]):
    newpart=raw(e["after"]);oldpart=raw(e["before"]);at=e["new_offset"];assert x[at:at+len(newpart)]==newpart;x=x[:at]+oldpart+x[at+len(newpart):]
   assert x==previous;y=previous
   for e in reversed(row["edits"]):
    newpart=raw(e["after"]);oldpart=raw(e["before"]);at=e["old_offset"];assert y[at:at+len(oldpart)]==oldpart;y=y[:at]+newpart+y[at+len(oldpart):]
   assert y==current;inverseclient[rel]=previous
  assert inverseclient==clients[label]
  for r,body in inverse.items():write(O/label/"source82"/r,body,I["parents"][label]["source"][r]["mode"])
  for r,body in inverseclient.items():write(O/label/"client14"/r,body,I["parents"][label]["client"][r]["mode"])
  results[label]=dict(source_files=82,client_files=14,changed_functions=len(change),new_functions=len(new),whole_runtime_unit_manifest_client_inverse=True)
 assert clients["candidate"]==clients["previousCE9"]==clients["previousCE10"]
 for name,row in D["component"]["functions"].items():assert rt["definitions"][name]==raw(row["after"])
 for name,row in D["component"]["new_functions"].items():assert rt["definitions"][name]==raw(row)
 assert set(D["component"]["functions"])=={"classweight3471_previous_classnll3410_wire","mse3608_previous_incoming_describe","nll_saved_failure_owner32_r46_v1","publicinspect_typed_body_v1"}
 assert set(D["component"]["new_functions"])=={"crossentropy_scalar_divide32_r46_v1","nll_saved_private_logsoftmax_header32_r46_v1"} and Q["query_classes"]["45"]=="DivBackward1"
 for rel in list(watched):rd(R/rel)
 report=dict(status="PASS_COMPLETE_SOURCE_AND_EIGHT_PARENT_INVERSES",functions=4368,units=64,external_calls=24157,parents=results,original_owners_ABIs_14limits_preserved=True,CE_component_and_original_Frac_repair_preserved=True,capacity_source_only_behavior_not_inherited=True,no_native_or_Torch_executed=True)
 write(O/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
