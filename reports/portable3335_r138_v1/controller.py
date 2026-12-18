from pathlib import Path
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
C=json.loads(sys.stdin.read());os.umask(0o022);R=Path(C["root"]);R.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));return raw
def save(p,q):
 with p.open("x") as f:f.write(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n")
(R/"controller.py").write_text(C.pop("controller_code"));overlay=C.pop("overlay");copies=C.pop("copy_plan");save(R/"request.json",C)
base=Path(C["base"]);repo=R/"repository";repo.mkdir();originals={}
for row in copies:
 rel=row["path"];assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
 src=Path(row.get("source",str(base/rel)));raw=read(src);assert pin(raw)==row["pin"] and stat.S_IMODE(src.stat().st_mode)==row["mode"]
 if row.get("blob"):assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"]
 dst=repo/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as f:f.write(raw)
 dst.chmod(row["mode"]);assert pin(read(dst))==row["pin"];originals[str(src)]=row
for row in overlay:
 rel=row["path"];assert not Path(rel).is_absolute() and ".." not in Path(rel).parts
 raw=row["text"].encode();assert pin(raw)==row["pin"] and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"]
 dst=repo/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 with dst.open("xb") as f:f.write(raw)
 dst.chmod(0o644)
 if dst.suffix==".py":ast.parse(raw)
inventory={str(p.relative_to(repo)):dict(mode=stat.S_IMODE(p.stat().st_mode),**pin(read(p))) for p in sorted(repo.rglob("*")) if p.is_file()}
assert len(inventory)==len(copies)+len(overlay)==761;save(R/"checkout-files.json",inventory)
sup=repo/"tools/current_runtime/unified_profiles_r126_v1/process.py";assert pin(read(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("portable3335_unchanged_process",sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
make_checks=[]
for target,script in (("unified3335-source","compose.py"),("unified3335-runtime","build.py")):
 md=R/"make-checks"/target;md.mkdir(parents=True,exist_ok=False)
 ma=["/usr/bin/make","--no-print-directory","-n",target,"UNIFIED3335_OUTPUT="+str(R/"make-output"),"UNIFIED_COMPILER="+C["compiler"],"UNIFIED_LINKER="+C["linker"]]
 save(md/"request.json",dict(argv=ma,cwd=str(repo),timeout_seconds=60))
 mt=P.execute(ma,md,60,cwd=repo,mirror_stderr=True);save(md/"terminal.json",mt)
 for ch in ("stdout","stderr"):assert pin(read(md/("runner."+ch)))==dict(bytes=mt[ch+"_bytes"],sha256=mt[ch+"_sha256"])
 assert mt["started"] and mt["exit_code"]==0 and mt["stdout_EOF"] and mt["stderr_EOF"] and mt["stderr_bytes"]==0 and not any(mt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 text=read(md/"runner.stdout").decode()
 assert "python3 -I -S -B tools/current_runtime/portable3335_r138_v1/"+script in text and str(R/"make-output") in text
 make_checks.append(dict(target=target,terminal=mt))
argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/portable3335_r138_v1/build.py"),"--compiler",C["compiler"],"--linker",C["linker"],"--output",str(R/"paired")]
logs=R/"process";logs.mkdir();save(logs/"intent.json",dict(argv=argv,cwd=str(repo),timeout_seconds=3000))
result=dict(schema="heptatorch.portable3335.checkout-and-paired-controller.r138.v1",status="FAIL",error=None,materialized_files=len(inventory),all_original_source_bytes_preserved=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
try:
 t=P.execute(argv,logs,3000,cwd=repo,mirror_stderr=True);result["process"]=t;save(logs/"terminal.json",t)
 for ch in ("stdout","stderr"):assert pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"])
 assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 raw=read(R/"paired/report.json");r=json.loads(raw)
 assert r["status"]=="PASS_COMPLETE_SOURCE_AND_ORIGINAL_CANONICAL_COLD_PAIR" and r["source_from_complete_checkout_only"] and r["functions"]==3335 and r["complete_products_identical"] and r["all_inputs_unchanged"]
 assert r["source"]==C["expected"]["source"] and r["native"]==C["expected"]["native"]
 for path,row in originals.items():assert pin(read(path))==row["pin"] and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"]
 after={str(p.relative_to(repo)):dict(mode=stat.S_IMODE(p.stat().st_mode),**pin(read(p))) for p in sorted(repo.rglob("*")) if p.is_file()}
 assert after==inventory
 result.update(status="PASS_COMPLETE_CHECKOUT_AND_ORIGINAL_CANONICAL_COLD_PAIR",source=r["source"],native=r["native"],paired_report=pin(raw),source_admission=pin(read(R/"paired/composed/source-admission.json")),all_original_source_bytes_preserved=True,all_checkout_bytes_and_modes_unchanged=True,make_checks=make_checks)
except BaseException:result["error"]=traceback.format_exc()
save(R/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","source","native","error")}),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_CHECKOUT_AND_ORIGINAL_CANONICAL_COLD_PAIR"))
