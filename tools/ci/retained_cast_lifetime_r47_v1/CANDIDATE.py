"""Reconstruct the exact published header and retired-parent repairs on restored822e."""
import copy,hashlib,json,os,re,stat,sys,types,zlib
from pathlib import Path
RT="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def stable(p):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b
def read(e):
 b=stable(e["path"]);assert pin(b)==ident(e);return b
def load(n,b,p):
 m=types.ModuleType(n);m.__file__=str(p);sys.modules[n]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert stable(p)==b;return dict(path=str(p),**pin(b))
def physical_map(root,index):
 assert root.is_absolute()and root.is_dir()
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(index)
 out={}
 for n,e in index.items():
  p=Path(n);assert str(p)==n and not p.is_absolute()and ".."not in p.parts
  b=stable(root/p);assert pin(b)==ident(e);out[n]=b
 return out
def composition(q,reader=read):
 C=json.loads(reader(q["checkpoint"]))["copies"]
 PI=json.loads(reader(q["parent_original_index"]));UE=json.loads(reader(q["unified_endpoints"]))
 assert PI["functions"]==4444 and PI["unit_count"]==64 and PI["limits"]==q["limits"]and len(PI["limits"])==14
 assert UE["HIA_source_index_recorded"]==q["historical_parent_index"]
 groups={}
 for g,d,count in GROUPS:
  index=PI[g]if g=="source82"else UE["after"][g]
  root=Path(q["parent_assembly"])/d if g=="source82"else Path(q["unified_assembly"])/g
  groups[g]=physical_map(root,index);assert len(groups[g])==count
 M=load("_exact_original_builder",groups["source82"]["tools/current_runtime/build.py"],Path(q["parent_assembly"])/"source82/tools/current_runtime/build.py")
 assert pin(groups["source82"]["tools/current_runtime/build.py"])==q["builder"]and M.LIMITS==q["limits"]
 before=groups["source82"];phases=[];source=before
 for prefix,name,manifest_name,counts,helper in(
  ("castDefaultKind43","header","kind43-retained-gradient-binding-r47-v1",(4444,45487,214043,25065),"rankn_previous_private_tensor"),
  ("castDefaultKind43RetiredParent","retired","kind43-retired-parent-dispatch-r47-v1",(4444,45488,214046,25065),"cast_retired_view_metadata_r48_v1")):
  sp=copy.deepcopy(C["castDefaultKind43GradientSpecV1"if name=="header"else prefix+"SpecV1"])
  T=load("_exact_"+name+"_transform",C[prefix+"TransformV1"].encode(),name+"-TRANSFORM.py")
  V=load("_exact_"+name+"_verifier",C[prefix+"VerifierV1"].encode(),name+"-VERIFY.py")
  old,new=sp["whole_before"].encode(),sp["whole_after"].encode();assert pin(old)==sp["before"]and pin(new)==sp["after"]
  op=M.parse_source(source[RT]);ou=M.parse_source(source[sp["owner"]],unit=True)
  assert op["definitions"][sp["function"]]==ou["definitions"][sp["function"]]==old
  after=dict(source)
  for n in(RT,sp["owner"]):assert after[n].count(old)==1;after[n]=after[n].replace(old,new,1)
  if name=="header":
   callee=sp["added_external"];decl=re.sub(rb"entry\([^)]*\)$",b"external()",op["definitions"][callee].split(b"\n",1)[0])+b"\n"
   assert b"external()"in decl;first=M.HEADER.search(after[sp["owner"]]);assert first
   if callee not in ou["signatures"]:
    after[sp["owner"]]=after[sp["owner"]][:first.start()]+decl+after[sp["owner"]][first.start():];added=True
   else:assert ou["imports"][callee]==op["signatures"][callee];added=False
   sp["import_change"]=dict(added=added,declaration=decl.decode(),anchor=source[sp["owner"]][first.start():first.end()].decode())
  else:
   assert op["definitions"][helper]==ou["definitions"][helper]
   sp["import_change"]=dict(added=False,declaration="",anchor="")
  np=M.parse_source(after[RT]);manifest=json.loads(source[MR]);manifest["name"]=manifest_name
  manifest["runtime"].update(sha256=pin(after[RT])["sha256"],functions=np["functions"],blocks=np["blocks"],instructions=np["instructions"])
  manifest.pop("expected_native_sha256",None)
  for e in manifest["units"]:
   if "tools/current_runtime/source/"+e["path"]==sp["owner"]:
    e["sha256"]=pin(after[sp["owner"]])["sha256"];e.pop("expected_object_sha256",None)
  after[MR]=enc(manifest);sp["manifest_before"]=source[MR].decode();sp["manifest_after"]=after[MR].decode()
  assert T.forward(source,sp)==after and T.inverse(after,sp)==source and T.forward(T.inverse(after,sp),sp)==after
  proof=V.verify(source,after,sp,M,op["definitions"][helper])
  root=Path(q["scratch_root"])/name/"source82/tools/current_runtime/source"
  def bind(p,digest):
   b=after["tools/current_runtime/source/"+p.relative_to(root).as_posix()];assert pin(b)["sha256"]==digest;return b
  runtime,units,summary=M.check_sources(manifest,root,bind)
  ext=sum(sum(x.decode()not in parsed["definitions"]for x in M.CALL.findall(body))for _,_,parsed in units for body in parsed["definitions"].values())
  assert runtime==after[RT]and len(units)==64 and (summary["functions"],summary["blocks"],summary["instructions"],ext)==counts
  assert set(n for n in source if source[n]!=after[n])=={RT,MR,sp["owner"]}
  proof.update(counts=dict(functions=counts[0],blocks=counts[1],instructions=counts[2],external_calls=counts[3],unit_count=64),limits=M.LIMITS)
  phases.append(dict(name=name,before=source,after=after,spec=sp,proof=proof,transform=C[prefix+"TransformV1"],verifier=C[prefix+"VerifierV1"]))
  source=after
 final=dict(groups);final["source82"]=source
 assert set(n for n in before if before[n]!=source[n])=={RT,MR,phases[0]["spec"]["owner"],phases[1]["spec"]["owner"]}
 return M,PI,groups,final,phases
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 q=json.loads(sys.stdin.buffer.read());out=Path(q["output"]);assert not out.exists();out.mkdir(parents=True)
 q["scratch_root"]=str(out)
 M,PI,before,after,phases=composition(q)
 maps={}
 for g,d,count in GROUPS:maps[g]={n:write(out/"candidate"/d/n,b)for n,b in after[g].items()}
 I=dict(schema="github-actions.retained-cast-source.r47.v1",status="PASS_STATIC_SOURCE_ONLY",**maps,limits=M.LIMITS,**phases[-1]["proof"]["counts"])
 proof=[]
 for p in phases:
  proof.append(dict(name=p["name"],spec=write(out/p["name"]/"COMPLETE_SPEC.json",enc(p["spec"])),proof=write(out/p["name"]/"PROOF.json",enc(p["proof"])),
   transform=write(out/p["name"]/"TRANSFORM.py",p["transform"].encode()),verifier=write(out/p["name"]/"VERIFY.py",p["verifier"].encode()),
   before82={n:pin(b)for n,b in p["before"].items()},after82={n:pin(b)for n,b in p["after"].items()}))
 inverse=dict(schema="github-actions.retained-cast-two-phase-whole-inverse.r47.v1",before={g:{n:pin(b)for n,b in values.items()}for g,values in before.items()},after={g:{n:pin(b)for n,b in values.items()}for g,values in after.items()},
 phases=[dict(name=p["name"],changed={n:dict(before=p["before"][n].decode(),after=p["after"][n].decode())for n in p["before"]if p["before"][n]!=p["after"][n]})for p in phases])
 raw=enc(inverse);packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw
 ip=write(out/"STATIC_SOURCE_INDEX.json",enc(I));qp=write(out/"REQUEST.raw.json",enc(q))
 inv=write(out/"COMPLETE82_TWO14_FORWARD_INVERSE.json.zlib",packed)
 report=dict(status=I["status"],source_index=ip,source_request=qp,phases=proof,whole_inverse=dict(file=inv,decoded=pin(raw)),
 source_files=82,client_files=28,counts=phases[-1]["proof"]["counts"],limits=M.LIMITS,new_CI_execution=True,
 original_ai395_jobs_recovered=False,compiler_executed=False,native_executed=False,full_SOURCE=None)
 rp=write(out/"REPORT.json",enc(report));hp=write(out/"HANDOFF.json",enc(dict(**report,report=rp)))
 print(json.dumps(dict(status=report["status"],handoff=hp,report=rp,source_index=ip),sort_keys=True),flush=True)
if __name__=="__main__":main()
