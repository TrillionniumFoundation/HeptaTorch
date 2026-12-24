import argparse,hashlib,json,os,pathlib,stat,sys,time,traceback
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def safe(n):
 p=pathlib.Path(n);assert not p.is_absolute()and p.as_posix()==n and all(c not in("..",".","")for c in p.parts),n;return p
ap=argparse.ArgumentParser();ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P=pathlib.Path(__file__).resolve().parent;repo=P.parents[2];O=pathlib.Path(a.output).absolute();assert not O.exists()and not O.is_relative_to(repo);O.mkdir(parents=True)
R=dict(schema="heptatorch.f64norm.public-package-verification.r46.v1",status="FAIL_PRESERVED")
try:
 I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));actual={p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()};assert actual==set(I["files"])|{"INPUTS.json"}
 for n,e in I["files"].items():
  read(P/safe(n),e).decode("utf-8");actual_mode=stat.S_IMODE((P/n).stat().st_mode);assert (0o755 if actual_mode&0o111 else 0o644)==e["mode"] and ("100755" if actual_mode&0o111 else "100644")==e["git_mode"],n
 E=json.loads(read(P/"EVIDENCE_INDEX.json",I["files"]["EVIDENCE_INDEX.json"]));assert len(E["groups"])==22 and E["files"]==157799 and E["bytes"]==2191924870
 artifacts=0;archive_bytes=0;source_files=0;source_bytes=0;artifact_paths=set()
 for name,e in sorted(E["groups"].items()):
  path=repo/safe(e["repository_path"]);A=json.loads(read(path,e));assert A["group"]==name and A["files"]==e["files"]and A["bytes"]==e["source_bytes"]and A["archive"]==e["archive"]
  artifact_paths.add(path);artifacts+=1;source_files+=A["files"];source_bytes+=A["bytes"];archive_bytes+=A["archive"]["bytes"]
  for n,v in A["parts"].items():
   p=path.parent/safe(n);read(p,v).decode("ascii");artifact_paths.add(p);artifacts+=1
 assert source_files==E["files"]and source_bytes==E["bytes"]
 artifact_root=repo/"artifacts/current_runtime/f64_normalization_r46_v1/evidence"
 assert{p for p in artifact_root.rglob("*")if p.is_file()}==artifact_paths
 C=json.loads(read(P/"CONTRACT.json"));Q=json.loads(read(P/"QUALIFICATION.json"));assert C["image"]==Q["native"]and C["counts"]==Q["counts"]
 assert Q["Saved24"]["passed"]==12 and Q["Saved24"]["cases"]==24 and Q["Saved24"]["qualified"]is False and Q["original_long35_qualified"]is False and Q["full_pytorch_rewrite_complete"]is False
 for p,e in list(watch.items()):read(p,e)
 R.update(status="PASS_COMPLETE_PUBLIC_PACKAGE_BYTES_AND_GIT_MODES",package_files=len(actual),evidence_files=artifacts,total_bound_files=len(watch),total_bound_bytes=sum(x["bytes"]for x in watch.values()),archived_source_files=source_files,archived_source_bytes=source_bytes,compressed_archive_bytes=archive_bytes,package_inputs=dict(path=str(P/"INPUTS.json"),**pin(read(P/"INPUTS.json"))),all_files_complete_utf8=True,all_bytes_and_nine_fields_stable=True,no_native_or_numeric_test_rerun=True)
except Exception as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
b=enc(R)
with(O/"REPORT.json").open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert(O/"REPORT.json").read_bytes()==b
print(json.dumps(dict(status=R["status"],report=dict(path=str(O/"REPORT.json"),**pin(b)),package_files=R.get("package_files"),evidence_files=R.get("evidence_files"),error=R.get("error")),sort_keys=True));sys.exit(0 if R["status"].startswith("PASS_")else 1)
