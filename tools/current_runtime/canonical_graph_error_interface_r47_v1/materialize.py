"""Reconstruct canonical interfaces and recompute the complete recorded original3043 comparisons."""
import argparse,ast,base64,contextlib,hashlib,io,json,lzma,os,pathlib,stat,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read");return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);need(not any(x.is_symlink()for x in(p,*p.parents)),"regular output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output readback")
def module(name,p):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(read(p),str(p),"exec"),m.__dict__);return m
def records(here):
 ix=json.loads(read(here/"records/INDEX.json"));files={};seen=set()
 for name,row in ix["members"].items():
  rel(name);parts=[]
  for part in row["parts"]:
   need(part["name"]not in seen,"unique transport part");seen.add(part["name"]);b=read(here/rel(part["name"]))
   need(pin(b)==part["identity"]and len(b)<=45000,"bounded complete part");parts.append(base64.b64decode(b,validate=True))
  packed=b"".join(parts);need(pin(packed)==row["xz"],"complete compressed record")
  d=lzma.LZMADecompressor();raw=d.decompress(packed,max_length=row["original"]["bytes"]+1)
  need(d.eof and not d.unused_data and pin(raw)==ident(row["original"]),"complete original record")
  files[name]=raw
 need(seen==set(ix["parts"])and len(files)==ix["logical_files"]and sum(map(len,files.values()))==ix["logical_bytes"],"whole archive population")
 return files
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"highrank_f64_cast_nograd_fill_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");manifest=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in manifest["files"].items():need(pin(read(here/rel(n)))==e,"complete package "+n)
 dep=json.loads(read(here/"PARENT.json"));need(len(dep["files"])==56,"published E56 parent")
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"exact parent members")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"complete parent "+n)
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source and record verification only")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical fallback")
 sys.addaudithook(audit);out.mkdir(parents=True)
 pm=module("frozen_E_parent",parent/"materialize.py");oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"complete original parent reconstruction")
 finally:sys.argv=oldargv
 put(out/"PARENT.stdout.log",log.getvalue().encode())
 EP=json.loads(read(here/"ENDPOINTS.json"));GS=json.loads(read(here/"source/GRAPH_SPEC.json"));ES=json.loads(read(here/"source/ERROR_SPEC.json"))
 dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={}
 for g,d in dirs:
  need(len(EP["before"][g])==(82 if g=="source82"else 14)and set(EP["before"][g])==set(EP["after"][g]),"complete110 members")
  before[g]={}
  for n,e in EP["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"complete frozen E endpoint");before[g][n]=b
 GT=module("published_graph_transform",here/"source/GRAPH_TRANSFORM.py");GV=module("published_graph_verifier",here/"source/GRAPH_VERIFIER.py");AP=module("canonical_graph_error_composition",here/"source/APPLY.py")
 after,proof=AP.apply(before,GT,GV,GS,ES)
 for g,d in dirs:
  for n,b in after[g].items():
   need(pin(b)==EP["after"][g][n],"whole final110 endpoint")
   if g!="source82":ast.parse(b,n)
   put(out/"candidate"/d/rel(n),b)
 graph=GT.forward({g:before[g]for g in("client14","canonical_client14")},GS)
 F=records(here);RV=module("canonical_record_verifier",here/"records.py")
 result=RV.verify(F,before,graph,after,pm.evidence(parent),read(here/"source/STRICT_SCALAR_PROTOCOL_COMPARE.py"))
 need(result["remaining_original_mismatches"]==2868 and result["full_SOURCE_admission"]is None and result["full_PyTorch_qualification"]is None,"limited recorded qualification")
 for g,d in dirs:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"final whole110 reread")
 put(out/"SOURCE_INVERSE_REPORT.json",enc(proof));put(out/"RECORD_VERIFICATION.json",enc(result))
 report=dict(status=result["status"],source_files=82,client_files=28,changed_client_files=["canonical/heptatorch/_native.py","canonical/heptatorch/_tensor.py"],whole110_forward_inverse=True,all_HIA_source_and_native_unchanged=True,matching14_unchanged=True,recorded_native=result["recorded_native"],recorded_original3043=result["qualifications"]["final"]["counts"],graph_newly_matched=98,error_methods_newly_matched=53,matching_canonical_all3043_observation_bytes_equal=True,recorded_frames=184471,recorded_Owner_reads=12957,raw_owner_and_wire_files_in_package=False,native_executed=False,compiler_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 put(out/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
