import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify the complete Adam source and reconstruct both complete parent trees."""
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
 assert set(I["parents"])=={"fa36","immediate"}and Q["functions"]==4359 and Q["cases"]==96
 trees={};clients={}
 for label,record in dict(candidate=I["candidate"],**I["parents"]).items():
  trees[label]={r:raw(e)for r,e in record["source"].items()};clients[label]={r:raw(e)for r,e in record["client"].items()};assert len(trees[label])==82 and len(clients[label])==14
 M=types.ModuleType("fixed_builder");M.__file__=str(R/"candidate/tools/current_runtime/build.py");exec(compile(trees["candidate"]["tools/current_runtime/build.py"],M.__file__,"exec"),M.__dict__)
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";rt=M.parse_source(trees["candidate"][rr]);mf=json.loads(trees["candidate"][mr])
 assert len(rt["definitions"])==4359 and M.LIMITS==Q["limits"]and len(M.LIMITS)==14
 checked,units,summary=M.check_sources(mf,R/"candidate/tools/current_runtime/source",rd);assert checked==trees["candidate"][rr]and summary["complete_core_bodies_matched"]==4359 and summary["units_planned"]==64
 owners={};ext=0
 for en,b,p in units:
  if en["name"]not in M.SUPPORT:
   for n,body in p["definitions"].items():assert n not in owners and body==rt["definitions"][n];owners[n]=en["name"]
  ext+=sum(sum(t.decode()not in p["definitions"]for t in M.CALL.findall(body))for body in p["definitions"].values())
 assert len(owners)==4359 and ext==Q["external_calls"]==23950
 results={}
 for label in("immediate","fa36"):
  before=trees[label];old=M.parse_source(before[rr]);oldmf=json.loads(before[mr]);d=D["parents"][label];new=set(d["new_functions"]);change=set(d["changed_functions"])
  assert set(rt["definitions"])-set(old["definitions"])==new and {n for n,b in old["definitions"].items()if rt["definitions"][n]!=b}==change
  assert all(rt["signatures"][n]==old["signatures"][n]for n in old["definitions"])
  inverse=dict(trees["candidate"]);b=inverse[rr]
  for n,e in d["new_functions"].items():
   body=raw(e);assert rt["definitions"][n]==body and owners[n]==e["owner"]and b.count(body)==1;b=b.replace(body,b"",1)
  for n,e in d["changed_functions"].items():
   previous=raw(e["before"]);current=raw(e["after"]);assert previous==old["definitions"][n]and current==rt["definitions"][n]and b.count(current)==1;b=b.replace(current,previous,1)
  assert b==before[rr];inverse[rr]=b
  for en,unit,cp in units:
   rel="tools/current_runtime/source/"+en["path"];oldunit=before[rel];op=M.parse_source(oldunit,unit=True)
   for n in op["definitions"]:
    if en["name"]not in M.SUPPORT:assert owners[n]==en["name"]and op["definitions"][n]==old["definitions"][n]
   if unit==oldunit:continue
   assert set(op["definitions"])<=set(cp["definitions"])and set(cp["definitions"])-set(op["definitions"])==new&set(cp["definitions"])
   head=unit.split(b"\n",1)[0]+b"\n";assert head==oldunit.split(b"\n",1)[0]+b"\n"
   exports=[n for n in cp["exports"]if n not in new];assert exports==op["exports"]
   assert set(op["imports"])<=set(cp["imports"])and all(op["imports"][n]==cp["imports"][n]for n in op["imports"])
   declarations=b"".join(h[0]for h in M.HEADER.finditer(unit)if h[5]==b"external()"and h[1].decode()in op["imports"])
   bodies=[]
   for n,body in cp["definitions"].items():
    if n in new:continue
    bodies.append(old["definitions"][n]if n in change else body)
   restored=head+("exports("+",".join(exports)+")\n").encode()+declarations+b"".join(bodies);assert restored==oldunit;inverse[rel]=restored
  restoredmf=copy.deepcopy(mf)
  for k in("name","runtime","units"):
   if k=="units":
    assert [e["name"]for e in mf[k]]==[e["name"]for e in oldmf[k]]
    for c,o in zip(mf[k],oldmf[k]):assert {n:v for n,v in c.items()if n not in("sha256","expected_object_sha256")}=={n:v for n,v in o.items()if n not in("sha256","expected_object_sha256")}
   restoredmf[k]=oldmf[k]
  restoredmf.pop("expected_native_sha256",None)
  if"expected_native_sha256"in oldmf:restoredmf["expected_native_sha256"]=oldmf["expected_native_sha256"]
  assert enc(restoredmf)==before[mr];inverse[mr]=enc(restoredmf);assert inverse==before
  inverseclient=dict(clients["candidate"])
  if label=="fa36":
   opt="heptatorch/optim.py";append=raw(D["client_append"]);assert inverseclient[opt]==clients[label][opt]+append;inverseclient[opt]=inverseclient[opt][:-len(append)]
  assert inverseclient==clients[label]
  for r,body in inverse.items():write(O/label/"source82"/r,body,I["parents"][label]["source"][r]["mode"])
  for r,body in inverseclient.items():write(O/label/"client14"/r,body,I["parents"][label]["client"][r]["mode"])
  results[label]=dict(source_files=82,client_files=14,changed_functions=len(change),new_functions=len(new),whole_runtime_unit_manifest_client_inverse=True)
 mathdata=D["math"];env={"json":json,"defs":M.parse_source(trees["immediate"][rr])["definitions"],"packedwords":json.loads(raw(mathdata["packed_words"]))}
 exec(compile(raw(mathdata["generator"]),"frozen-Adam-math-generator","exec"),env)
 assert set(env["newmath"])==set(D["parents"]["immediate"]["new_functions"])and all(rt["definitions"][n]==b for n,b in env["newmath"].items())
 assert all(rt["definitions"][n]==b for n,b in env["changedmath"].items())and json.loads(raw(mathdata["bitmap_blocks"]))==env["bitmap_blocks"]
 interpreter={"json":json,"struct":struct,"math":math,"Fraction":Fraction,"re":re,"newmath":env["newmath"]};exec(compile(raw(mathdata["interpreter"]),"frozen-HIA-arithmetic-interpreter","exec"),interpreter);run=interpreter["run_math"]
 bins=json.loads(raw(mathdata["bins"]));assert len(bins)==8192
 rows=[]
 for i,expected in enumerate(bins):
  normalized=0x3f800000+i*2048;seed=run("adam_f32_rsqrt_quantized_r46_v1",normalized&0x7fffff,i//4096);code=run("adam_f32_rsqrt_correction_r46_v1",i);assert code in(0,1,2)
  corrected=seed+{0:0,1:2048,2:-2048}[code];assert corrected==expected;rows.append([i,seed,code,corrected])
 assert rows==json.loads(raw(mathdata["seed_rows"]))
 observed=json.loads(raw(mathdata["observed"]));assert len(observed)==156
 for row in observed:assert run("adam_f32_sqrt_exha_r46_v1",row["input"])==row["sqrt"]
 for rel in list(watched):rd(R/rel)
 report=dict(status="PASS_COMPLETE_SOURCE_AND_BOTH_PARENT_INVERSES",functions=4359,units=64,external_calls=23950,parents=results,original_owners_ABIs_14limits_preserved=True,all8192_normalized_seed_bins_rederived=True,all156_original_sqrt_words_equal=True,no_native_or_Torch_executed=True)
 write(O/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
