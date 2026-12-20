"""Complete source and unit inverse verifier. No native execution or source33 admission."""
import argparse,hashlib,json,stat,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("basis","candidate","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);watched={}
 def read(p,expected=None):
  ph=lambda s:[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
  s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert ph(s)==ph(p.lstat())
  assert expected is None or sha(b)==expected
  watched[str(p)]=dict(bytes=len(b),sha256=sha(b),physical=ph(s));return b
 B=a.basis.resolve()/"candidate";C=a.candidate.resolve();S=B/"tools/current_runtime/source";T=C/"tools/current_runtime/source"
 raw=read(B/"tools/current_runtime/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
 assert read(C/"tools/current_runtime/build.py")==raw
 m=types.ModuleType("fixed_builder");m.__file__=str(B/"tools/current_runtime/build.py");exec(compile(raw,m.__file__,"exec"),m.__dict__)
 om=json.loads(read(S/"manifest.json","f381e12e8f2b9a7654b2a6a544da49cdb48cc570e29cf2f46a9735e0c07cd86e"))
 nm=json.loads(read(T/"manifest.json","3846566e1010962dc74951e2160e25e8e646232a6d19f0e4ac87b42f8e31a4cd"))
 old,ou,_=m.check_sources(om,S,read);new,nu,_=m.check_sources(nm,T,read)
 assert sha(old)=="6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7"and sha(new)=="e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016"
 q=read(C/"source-request.json");assert q==read(ROOT/"source/source-request.json");q=json.loads(q)
 changes,helpers,moves=q["changes"],q["helpers"],q["complete_body_moves"]
 F=m.parse_source(old)["definitions"];G=m.parse_source(new)["definitions"]
 assert len(F)==3758 and len(G)==3765 and len(changes)==2 and len(helpers)==7 and len(moves)==1
 assert {x["name"]for x in changes}=={"native_targeted_grad_commit_error","memory_formats_previous_command"}
 for x in changes:assert F[x["name"]]==x["before"].encode()and G[x["name"]]==x["after"].encode()
 for x in helpers:assert x["name"]not in F and G[x["name"]]==x["body"].encode()
 assert all(G[n]==b for n,b in F.items()if n not in{x["name"]for x in changes})
 added=b"".join(x["body"].encode()for x in helpers);assert new.endswith(added);inv=new[:-len(added)]
 for x in reversed(changes):assert inv.count(x["after"].encode())==1;inv=inv.replace(x["after"].encode(),x["before"].encode())
 assert inv==old
 assert moves==[{"from":"scan3920v1_22","to":"scan3920v1_23","name":"owned_adam_config","sha256":"0b3c8c5e49c91febdbdcb6bc51c1f3fd3529e72fa3e32213e353bf6c8401bf03"}]
 assert sha(F["owned_adam_config"])==moves[0]["sha256"]and G["owned_adam_config"]==F["owned_adam_config"]
 rows=[];changed=[];calls=0
 for (oe,ob,op),(ne,nb,np)in zip(ou,nu,strict=True):
  name=oe["name"];assert name==ne["name"]and oe["path"]==ne["path"]
  calls+=sum(n.decode()not in np["definitions"]for b in np["definitions"].values()for n in m.CALL.findall(b))
  if ob!=nb:
   changed.append(name);fo=next(x for x in m.HEADER.finditer(ob)if x[5]!=b"external()").start();fn=next(x for x in m.HEADER.finditer(nb)if x[5]!=b"external()").start();inverse=nb[fn:]
   for h in reversed([x for x in helpers if x["unit"]==name]):assert inverse.count(h["body"].encode())==1;inverse=inverse.replace(h["body"].encode(),b"")
   for x in reversed([x for x in moves if x["to"]==name]):assert inverse.count(F[x["name"]])==1;inverse=inverse.replace(F[x["name"]],b"")
   for x in reversed(changes):inverse=inverse.replace(x["after"].encode(),x["before"].encode())
   for x in[x for x in moves if x["from"]==name]:
    at=ob.index(F[x["name"]])-fo;inverse=inverse[:at]+F[x["name"]]+inverse[at:]
   assert ob[:fo]+inverse==ob
  rows.append(dict(name=name,before=sha(ob),after=sha(nb),whole_inverse=True))
 assert len(rows)==31 and len(m.LIMITS)==14 and calls==32640<=32768
 assert set(changed)=={"scan3920v1_05","scan3920v1_14","scan3920v1_18","scan3920v1_22","scan3920v1_23"}
 assert G["unary57_previous_142_commit_error_v1"].replace(b"fn unary57_previous_142_commit_error_v1(",b"fn native_targeted_grad_commit_error(",1)==F["native_targeted_grad_commit_error"]
 x=F["memory_formats_previous_command"];y=G["memory_formats_previous_command"];assert x[x.index(b"\nblock start("):]==y[y.index(b"\nblock start("):]
 for n in("entry","native_targeted_grad_command","native_targeted_grad_error_single_request","native_targeted_grad_error_clear_reply","f64ad_seed","f64binaryad_retain","finish_command"):assert F[n]==G[n]
 for n in("owners.hepta","rng03.hepta"):assert read(S/"units"/n)==read(T/"units"/n)
 for path,pin in list(watched.items()):assert read(Path(path),pin["sha256"])==Path(path).read_bytes()and watched[path]==pin
 result=dict(status="PASS_COMPLETE_SOURCE_AND_31_UNIT_INVERSES",functions=3765,changes=2,helpers=7,external_calls=calls,units=rows,limits=m.LIMITS,inputs=watched,native_executed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps({k:v for k,v in result.items()if k not in("units","inputs","limits")},sort_keys=True))
if __name__=="__main__":main()
