"""Copy and execute the unchanged 226 finite regression assertions once."""
import hashlib,json,os,pathlib,stat,subprocess,sys,time
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-nested-view-v1")
C=pathlib.Path("/var/tmp/HeptaTorch-unary-integral-getter-compat-v1/cold-v1")
O=R/"regression226-new-v2";O.mkdir()
image=R/"cold-candidate-v2-v1/native/heptatorch";image_sha="daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0"
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat()
 fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 assert fields(a)==fields(b)
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical=fields(a))
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
originals={};copies={};at=time.monotonic()
def copy(p,q):
 before=pin(p);raw=p.read_bytes();assert before==pin(p)
 write(q,raw,stat.S_IMODE(before["physical"][2]));after=pin(q)
 assert (before["bytes"],before["sha256"])==(after["bytes"],after["sha256"])
 originals[str(p)]=before;copies[str(q)]=after;return raw
def tree(p,q):
 for f in sorted(p.rglob("*")):
  if f.is_file():copy(f,q/f.relative_to(p))
inputs=O/"inputs";inputs.mkdir()
for name in ["run.py","matrix.json","freeze_matrix.py","record_tools.py","execute.py","oracle.py","fixture-derivation.json"]:copy(C/"inputs/unary"/name,inputs/"unary"/name)
tree(C/"inputs/unary/bindings",inputs/"unary/bindings")
tree(C/"inputs/frozen/bindings",inputs/"frozen/bindings")
for name in ["run_mean.py","run_regressions.py"]:copy(C/"inputs/tests"/name,inputs/"tests"/name)
for name in ["run_extra.py","check_tools.py"]:copy(C/"inputs/extra"/name,inputs/"extra"/name)
for name in ["run_layout.py","check_tools.py","execute_command.py"]:copy(C/"source"/name,inputs/"source"/name)
reg=inputs/"regression-root";reg.mkdir()
copy(C/"actual-v1/regression-root/execute_command.py",reg/"execute_command.py")
tree(C/"actual-v1/regression-root/frozen/bindings",reg/"frozen/bindings")
oldspec=copy(C/"actual-v1/regression-root/frozen/regression-inputs.json",inputs/"regression-inputs-original.json")
new=oldspec;bindings=[]
for row in json.loads(oldspec):
 old=pathlib.Path(row["path"]);dest=inputs/"frozen/regressions"/row["name"]/"run.py"
 copy(old,dest);assert pin(dest)["sha256"]==row["sha256"]
 before=str(old).encode();after=str(dest).encode();assert new.count(before)==1;new=new.replace(before,after)
 bindings.append(dict(before=str(old),after=str(dest),source_sha256=row["sha256"]))
inverse=new
for row in reversed(bindings):inverse=inverse.replace(row["after"].encode(),row["before"].encode())
assert inverse==oldspec
write(reg/"frozen/regression-inputs.json",new);copies[str(reg/"frozen/regression-inputs.json")]=pin(reg/"frozen/regression-inputs.json")
write(inputs/"regression-path-inverse.json",enc(dict(status="PASS_COMPLETE_FOUR_PATH_INVERSE",bindings=bindings,all_assertions_unchanged=True)))
originals[str(image)]=pin(image);assert originals[str(image)]["sha256"]==image_sha
write(O/"original-inputs-before.json",enc(originals));write(O/"copied-inputs-before.json",enc(copies))

actual=O/"actual";actual.mkdir();controls=O/"processes";controls.mkdir();stages=[]
py=[sys.executable,"-I","-S","-B"];binding=inputs/"frozen/bindings/python"
commands=[("unary7",7,[inputs/"unary/run.py","--binary",image,"--sha256",image_sha,"--matrix-sha256","00c0fd4273ebfa3203beb3548de33be22a3f8fea2626d495e7596444e1aa647a","--output",actual/"unary7"],600)]
for name,total,script in[("layout4",4,inputs/"source/run_layout.py"),("mean41",41,inputs/"tests/run_mean.py"),("extra6",6,inputs/"extra/run_extra.py")]:
 commands.append((name,total,[script,"--binary",image,"--sha256",image_sha,"--bindings",binding,"--output",actual/name],600))
commands.append(("regressions168",168,[inputs/"tests/run_regressions.py","--root",reg,"--binary",image,"--sha256",image_sha,"--output",actual/"regressions168"],1200))
for name,total,args,timeout in commands:
 command=py+[str(x)for x in args]
 outer=py+[str(inputs/"source/execute_command.py"),"--output",str(controls/name),"--cwd",str(inputs),"--timeout",str(timeout),"--"]+command
 result=subprocess.run(outer,capture_output=True,timeout=timeout+45)
 write(controls/(name+".controller.stdout.bin"),result.stdout);write(controls/(name+".controller.stderr.bin"),result.stderr)
 terminal=json.loads((controls/name/"terminal.json").read_bytes())
 assert result.returncode==terminal["exit_code"]and not terminal["timed_out"]and terminal["all_inputs_unchanged"]
 report=json.loads((actual/name/"report.json").read_bytes())
 stage=dict(name=name,expected_total=total,passed=report["passed"],total=report["total"],status=report["status"],controller_exit=result.returncode,terminal=terminal,report=pin(actual/name/"report.json"))
 stages.append(stage);write(controls/(name+".stage.json"),enc(stage))
 print(json.dumps({k:v for k,v in stage.items()if k not in("terminal","report")},sort_keys=True),flush=True)
for path,before in originals.items():assert pin(pathlib.Path(path))==before
for path,before in copies.items():assert pin(pathlib.Path(path))==before
write(O/"original-inputs-after.json",enc({p:pin(pathlib.Path(p))for p in originals}))
write(O/"copied-inputs-after.json",enc({p:pin(pathlib.Path(p))for p in copies}))
passed=all(s["controller_exit"]==0 and s["status"]=="PASS"and s["passed"]==s["total"]==s["expected_total"]for s in stages)
report=dict(status="PASS"if passed else"FAIL",passed=sum(s["passed"]for s in stages),total=sum(s["total"]for s in stages),expected_total=226,stages=stages,
 original_inputs_physically_unchanged=True,copied_inputs_physically_unchanged=True,original_inputs=len(originals),copied_inputs=len(copies),native_image=originals[str(image)],elapsed_seconds=time.monotonic()-at,
 source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False)
write(O/"report.json",enc(report));print(json.dumps({k:v for k,v in report.items()if k not in("stages","native_image")},sort_keys=True),flush=True)
raise SystemExit(0 if passed else 1)
