#!/usr/bin/env python3
"""Finite ordinary Git object-transfer probe; no candidate execution."""
import hashlib,json,os,shutil,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
ROOT=Path("/tmp/heptatorch-validation2829-native-batches-probe-c10d-v1")
SOURCE=Path("/tmp/heptatorch-final3485-validation-git-c10d-v3/validation_git_transport_v3.py")
BASIS=Path("/tmp/heptatorch-final3485-validation-transport-c10d-v1/data-v1/basis")
SEED=Path("/tmp/heptatorch-final3485-validation-transport-c10d-v1/data-v1/validation/README.md")
TARGETS=("8b88170ddd0223f67d80be7e6e7dc660ce0c14cf","a642c235917f2215e320ca11ecb0bc83aba1814a")
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert tuple(sys.version_info[:3])==(3,12,16)
assert not ROOT.exists()
ROOT.mkdir(mode=0o700)
code=Path(__file__).read_bytes()
(ROOT/"executed.py").write_bytes(code)
raw=SOURCE.read_bytes()
assert len(raw)==13571 and hashlib.sha256(raw).hexdigest()=="ffc80f7c500e0e8f24fe6039c4b677806bc567b1ad8fae822b74bd4edf0eadce"
M=types.ModuleType("unchanged_validation_git_v3");M.__file__=str(SOURCE)
exec(compile(raw,str(SOURCE),"exec",dont_inherit=True,optimize=0),M.__dict__)
report=dict(schema="heptatorch.validation2829.native-fixed-blob-batch-probe.v1",status="FAIL",processes=[],targets=list(TARGETS),credential_values_read_or_printed=False,compiler_executed=False,native_executed=False,Torch_executed=False,complete_validation_qualification=False)
try:
 fixed={}
 for name,(size,digest,blob)in M.BASIS.items():
  b,p=M.stable(BASIS/name);assert len(b)==size and M.sha(b)==digest and M.git(b)==blob
  fixed[str(BASIS/name)]=dict(bytes=size,sha256=digest,git_blob_sha1=blob,physical=p)
 reader=types.ModuleType("original_reader");reader.__file__=str(BASIS/"validation_inputs.py")
 exec(compile(M.stable(BASIS/"validation_inputs.py")[0],reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
 manifest=json.loads(M.stable(BASIS/"frozen-validation-tree.json")[0]);files=reader.verify_manifest(manifest)
 unique={r["sha"]:r for r in files.values()}
 assert all(unique[s]["size"]==22 for s in TARGETS)
 seed,seed_phys=M.stable(SEED);assert len(seed)==32428 and M.git(seed)=="217c5e92c00836bf22180668a6c5aa824861855a"
 git=shutil.which("git");gh=shutil.which("gh");assert git and gh
 env=os.environ.copy()
 for k in list(env):
  if k.startswith("GIT_TRACE") or k=="GIT_CURL_VERBOSE":env.pop(k)
 env["GIT_TERMINAL_PROMPT"]="0"
 common=[git,"-c","credential.helper=","-c","credential.helper=!"+gh+" auth git-credential","-c","core.hooksPath=/dev/null","-c","core.autocrlf=false"]
 def command(label,args,body=None,timeout=120):
  d=ROOT/label;d.mkdir()
  argv=common+args;M.dump(d/"request.json",dict(argv=argv,timeout_seconds=timeout))
  if body is not None:M.put(d/"stdin",body)
  start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL if body is None else subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,process_group=0)
  timed=False
  try:out,err=p.communicate(body,timeout=timeout)
  except subprocess.TimeoutExpired:
   timed=True
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   out,err=p.communicate()
  M.put(d/"stdout",out);M.put(d/"stderr",err)
  row=dict(label=label,argv=argv,exit_code=p.returncode,timed_out=timed,stdout_bytes=len(out),stdout_sha256=M.sha(out),stderr_bytes=len(err),stderr_sha256=M.sha(err),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start)
  M.dump(d/"terminal.json",row);report["processes"].append(row);print(json.dumps(row),flush=True)
  assert p.returncode==0 and not timed
  return out
 repo=ROOT/"git-repository";command("01-init",["init","--template=",str(repo)])
 prefix=["-C",str(repo)]
 command("02-origin",prefix+["remote","add","origin","https://github.com/"+M.REPOSITORY+".git"])
 command("03-promisor",prefix+["config","remote.origin.promisor","true"])
 command("04-filter",prefix+["config","remote.origin.partialclonefilter","blob:none"])
 seed_input=(json.dumps(str(SEED))+"\n").encode("ascii")
 assert command("05-seed-object",prefix+["hash-object","-w","--no-filters","--stdin-paths"],seed_input)==(M.git(seed)+"\n").encode("ascii")
 command("06-fixed-blob-batch",prefix+["-c","fetch.negotiationAlgorithm=noop","fetch","origin","--no-tags","--no-write-fetch-head","--recurse-submodules=no","--filter=blob:none","--stdin"],("\n".join(TARGETS)+"\n").encode("ascii"),600)
 ids=[M.git(seed),*TARGETS]
 payload=command("07-full-payload",prefix+["cat-file","--batch"],("\n".join(ids)+"\n").encode("ascii"))
 at=0;objects=[]
 for oid in ids:
  size=32428 if oid==M.git(seed) else unique[oid]["size"];end=payload.index(b"\n",at)
  assert payload[at:end]==(oid+" blob "+str(size)).encode("ascii")
  b=payload[end+1:end+1+size];assert len(b)==size and M.git(b)==oid and payload[end+1+size:end+2+size]==b"\n"
  at=end+2+size;objects.append(dict(git_blob_sha1=oid,bytes=size,sha256=M.sha(b)))
 assert at==len(payload)
 assert M.stable(SEED)==(seed,seed_phys)
 for p,row in fixed.items():
  b,ph=M.stable(Path(p));assert ph==row["physical"] and M.sha(b)==row["sha256"] and M.git(b)==row["git_blob_sha1"]
 assert M.stable(SOURCE)[0]==raw and Path(__file__).read_bytes()==code
 report.update(status="PASS_FINITE_FIXED_BLOB_BATCH_INTERFACE_ONLY",objects=objects,fixed_sources=fixed,seed_source_physical=seed_phys,seed_source_unchanged=True,full_original_manifest_checked=True)
except BaseException:report["error"]=traceback.format_exc()
M.dump(ROOT/"report.json",report)
print(json.dumps(dict(status=report["status"],report_bytes=(ROOT/"report.json").stat().st_size,report_sha256=M.sha((ROOT/"report.json").read_bytes()))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
