"""Reconstruct the exact canonical graph ABI client overlay and recheck its finite recorded qualification."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,re,zlib
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 return b
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def dump(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback")
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def _offline_audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline reader does not execute native/compiler/Torch")
sys.addaudithook(_offline_audit)
CASE_IDS=[1,19,199,217]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--output",required=True,type=pathlib.Path)
 ap.add_argument("--parent-package",type=pathlib.Path)
 ap.add_argument("--owned-axes-parent",type=pathlib.Path)
 ap.add_argument("--byte-import-parent",type=pathlib.Path)
 ap.add_argument("--lowrank-parent",type=pathlib.Path)
 ap.add_argument("--cast-graph-parent",type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent
 parent=(a.parent_package or here.parent/"f64_strided_cast_self_root_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");pkg=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(pkg["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in pkg["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 dep=json.loads(read(here/"PARENT.json"))
 need(len(dep["files"])==42 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete frozen F64 parent42")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"parent member "+n)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 out.mkdir(parents=True);pm=module("frozen_f64_self_root_parent",parent/"materialize.py");argv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  for value,flag in((a.owned_axes_parent,"--parent-package"),(a.byte_import_parent,"--byte-import-parent"),(a.lowrank_parent,"--lowrank-parent"),(a.cast_graph_parent,"--cast-graph-parent")):
   if value:sys.argv+=[flag,str(value.absolute())]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"parent materialization")
 finally:sys.argv=argv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 spec=json.loads(read(here/"SOURCE_ENDPOINTS.json"));groups=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={}
 for g,d in groups:
  need(len(spec["before"][g])==len(spec["after"][g])==(82 if g=="source82"else 14)and set(spec["before"][g])==set(spec["after"][g]),"complete endpoint population")
  before[g]={}
  for n,e in spec["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"complete parent endpoint "+g+"/"+n);before[g][n]=b
 bp="tools/current_runtime/build.py";prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json"
 builder=module("fixed_canonical_graph_builder",out/"parent"/"candidate"/"source82"/bp)
 T=module("canonical_graph_T",here/"source/TRANSFORM.py");V=module("canonical_graph_V",here/"source/INDEPENDENT_VERIFIER.py")
 ts=json.loads(read(here/"source/TRANSFORM_SPEC.json"));bc={g:before[g]for g in("canonical_client14","client14")}
 ac=T.forward(bc,ts);need(T.inverse(ac,ts)==bc,"whole28 inverse");proof=V.verify(bc,ac,ts)
 after={"source82":dict(before["source82"]),**ac}
 need(after["source82"]==before["source82"]and after["client14"]==before["client14"],"all82 source and matching14 unchanged")
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14,"original14 limits")
 for g,d in groups:
  for n,b in after[g].items():
   need(pin(b)==spec["after"][g][n],"whole candidate endpoint "+g+"/"+n)
   if g!="source82":ast.parse(b,n)
   dump(out/"candidate"/d/rel(n),b)
 root=out/"candidate"/"source82"/prefix;source=after["source82"]
 def bind(p,digest):
  b=read(p);need(pin(b)["sha256"]==digest,"typed source bind");return b
 _,units,checked=builder.check_sources(json.loads(source[mp]),root,bind)
 need(len(units)==checked["units_planned"]==64,"original64 units")
 for k in("functions","blocks","instructions"):need(checked[k]==spec["counts"][k],"complete aggregate "+k)
 external=sum(sum(x.decode()not in parsed["definitions"]for x in builder.CALL.findall(body))for ent,raw,parsed in units for body in parsed["definitions"].values())
 need(external==spec["counts"]["external_calls"],"all external calls")
 state=json.loads(read(here/"QUALIFICATION.json"));archive=module("canonical_graph_record_archive",here/"record_archive.py");recorded,archive_fact=archive.load(here,read)
 H=json.loads(recorded(state["handoff"]));SH=json.loads(recorded(state["static_handoff"]));SR=json.loads(recorded(SH["report"]))
 need(all(SR[k]==json.loads(encode(v))for k,v in proof.items()),"original complete static proof")
 ip=SH["complete_inverse"];de=zlib.decompressobj();ib=de.decompress(recorded(ip["file"]),ip["decoded"]["bytes"]+1)
 need(de.eof and not de.unused_data and not de.unconsumed_tail and pin(ib)==ip["decoded"],"complete recorded source/client inverse")
 inv=json.loads(ib)
 need(inv["before"]=={g:{n:b.decode()for n,b in bc[g].items()}for g in bc},"whole prior28")
 need(inv["after"]=={g:{n:b.decode()for n,b in ac[g].items()}for g in ac},"whole new28")
 need(inv["source82_before"]==inv["source82_after"]and inv["limits_before"]==inv["limits_after"]==builder.LIMITS,"source/limits exact inverse")
 need({n:ident(e)for n,e in inv["source82_before"].items()}==spec["before"]["source82"],"all82 source identity")
 VI=module("canonical_graph_record_verifier",here/"verify_records.py");facts=VI.verify(recorded,state,spec)
 for g,d in groups:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"complete final byte reread")
 need(not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))],"no Torch or numerical fallback")
 result=dict(status="PASS_CANONICAL_GRAPH_ABI_SOURCE_AND_RECORDED_ORIGINAL_FOUR",counts=spec["counts"],source_files=82,client_files=28,canonical_changed_files=["heptatorch/_tensor.py","heptatorch/_native.py"],all_source82_unchanged=True,matching14_unchanged=True,whole28_forward_inverse=True,encoder_cases=63,recorded_native=state["native"],recorded_original_four=facts,records=archive_fact,all64_and_original14=True,original_limits=builder.LIMITS,compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_original3043_for_new_client=None,high_rank_matching_graph_fix=None)
 dump(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
