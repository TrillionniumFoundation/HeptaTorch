"""Materialize one matching-client method and verify complete recorded original3043 evidence."""
import argparse,ast,base64,contextlib,hashlib,io,json,lzma,os,pathlib,stat,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(s):
 p=pathlib.PurePosixPath(s);need(str(p)==s and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read");return b
def put(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"regular output");p.parent.mkdir(parents=True,exist_ok=True)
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
   need(pin(b)==part["identity"]and len(b)<=900000,"whole bounded UTF8 part");parts.append(base64.b64decode(b.rstrip(b"\n"),validate=True))
  packed=b"".join(parts);need(pin(packed)==row["xz"],"whole compressed record")
  d=lzma.LZMADecompressor();raw=d.decompress(packed,max_length=row["original"]["bytes"]+1)
  need(d.eof and not d.unused_data and pin(raw)==ident(row["original"]),"complete original record")
  files[name]=raw
 need(len(files)==ix["logical_files"]and sum(len(b)for b in files.values())==ix["logical_bytes"],"complete record population")
 need(seen==set(ix["parts"]),"no omitted or extra part")
 return files
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"owned_rankn_accumulator_export_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");manifest=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in manifest["files"].items():need(pin(read(here/rel(n)))==e,"whole package file "+n)
 dep=json.loads(read(here/"PARENT.json"));need(len(dep["files"])==57,"frozen published parent57")
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete frozen parent")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"whole parent "+n)
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source and record verification only")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise AssertionError("no numerical fallback")
 sys.addaudithook(audit);out.mkdir(parents=True)
 pm=module("fixed_backward_error_parent",parent/"materialize.py");oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"whole original parent materialization")
 finally:sys.argv=oldargv
 put(out/"PARENT.stdout.log",log.getvalue().encode())
 endpoints=json.loads(read(here/"ENDPOINTS.json"));spec=json.loads(read(here/"source/PATCH_SPEC.json"))
 T=module("seed_error_exact_transform",here/"source/TRANSFORM.py");V=module("seed_error_independent_verifier",here/"source/INDEPENDENT_VERIFIER.py")
 dirs=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={};after={};proof=None
 for g,d in dirs:
  need(set(endpoints["before"][g])==set(endpoints["after"][g])and len(endpoints["before"][g])==(82 if g=="source82"else 14),"whole110 members")
  before[g]={};after[g]={}
  for n,e in endpoints["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"exact parent endpoint");before[g][n]=b
   if g=="client14"and n=="heptatorch/_tensor.py":v=T.apply(b,spec);need(T.inverse(v,spec)==b,"full inverse");proof=V.verify(b,v,spec)
   else:v=b
   need(pin(v)==endpoints["after"][g][n],"complete current endpoint");after[g][n]=v
   if g!="source82":ast.parse(v,n)
   put(out/"candidate"/d/rel(n),v)
 files=records(here);RV=module("complete_backward_error_record_verifier",here/"records.py");record_result=RV.verify(files,before,after,spec,T,V)
 need(json.loads(files["PARENT_SOURCE_INDEX.json"])["limits"]==endpoints["limits"],"original14 limits")
 qualification=json.loads(read(here/"QUALIFICATION.json"))
 need(qualification["full_SOURCE"]is None and qualification["full_PyTorch_qualification"]is False and qualification["counts"]==record_result["counts"]and qualification["newly_matched_ids"]==[2788,2789,2790,2791],"limited recorded qualification")
 for g,d in dirs:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"complete final110 reread")
 result=dict(status="PASS_HIGH_RANK_BACKWARD_SEED_ERRORS_SOURCE_AND_RECORDED3043",changed_methods=["matching.Tensor.backward"],source_files=82,client_files=28,all82_sources_and27_clients_byte_equal=True,whole_method_inverse=True,method_verification=proof,recorded_native=qualification["native"],recorded3043=record_result["counts"],parent3043=record_result["parent_counts"],newly_matched_ids=record_result["newly_matched_ids"],other3039_observations_byte_equal=True,regressed_ids=[],recorded_frames=record_result["recorded_frames"],recorded_Owner_reads=record_result["recorded_Owner_reads"],original14_limits=endpoints["limits"],raw_frame_and_owner_files_in_package=False,compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE=None,full_PyTorch_qualification=False)
 put(out/"RECORD_VERIFICATION.json",enc(record_result));put(out/"MATERIALIZATION_REPORT.json",enc(result))
 print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
