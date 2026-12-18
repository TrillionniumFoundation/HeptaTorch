from pathlib import Path
import hashlib,importlib.util,json,os,sys
C=json.loads(sys.stdin.read());os.umask(0o022);R=Path(C["root"]);R.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,q):
 with p.open("x") as f:f.write(json.dumps(q,sort_keys=True,indent=2)+"\n")
raw=C["make"].encode();assert pin(raw)==C["make_pin"];(R/"Makefile").write_bytes(raw)
previous=C["original"];restored=C["make"]
for e in reversed(C["edits"]):
 at=e["offset"];assert restored[at:at+len(e["after"])]==e["after"];restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
assert restored==previous
sup=Path(C["supervisor"]);assert pin(sup.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
sp=importlib.util.spec_from_file_location("unchanged_make_dry_process",sup);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
rows=[]
for target,script,arguments in C["targets"]:
 logs=R/target;logs.mkdir();argv=["/usr/bin/make","--no-print-directory","-n","-f",str(R/"Makefile"),target,"UNIFIED3294_OUTPUT=/data/preview-only-never-executed","UNIFIED_COMPILER=/data/fixed-compiler","UNIFIED_LINKER=/data/fixed-linker"]
 t=P.execute(argv,logs,30,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t)
 assert t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
 for ch in ("stdout","stderr"):assert pin((logs/("runner."+ch)).read_bytes())==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"])
 output=(logs/"runner.stdout").read_text();assert output.count("python3 -I -S -B")==1 and script in output and all(value in output for value in arguments)
 rows.append(dict(target=target,argv=argv,terminal=t,stdout=output))
assert (R/"Makefile").read_bytes()==raw
report=dict(status="PASS_FOUR_MAKE_DRY_RUNS_ONLY",make=pin(raw),complete_original_inverse=True,native_executed=False,source_composer_executed=False,targets=rows)
save(R/"report.json",report);print(json.dumps(dict(status=report["status"],report=pin((R/"report.json").read_bytes()))),flush=True)
