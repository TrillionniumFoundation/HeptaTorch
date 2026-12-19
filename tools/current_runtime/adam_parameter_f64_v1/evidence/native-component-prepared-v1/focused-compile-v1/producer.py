#!/usr/bin/env python3
"""Compile the frozen focused module once with the exact production ABI3 compiler."""
import hashlib,json,os,stat,struct,subprocess,time,traceback
from pathlib import Path
ROOT=Path("/run/heptatorch-optimizer-successor-recovery-v2/adam-f64-parameter")
PACKAGE=ROOT/"focused-package-v1"
COMPILER=Path("/run/heptatorch-integration-workbench/exact-toolchain-from-fixed-Git-v1/toolchain/stack-module-compiler")
OUTPUT=ROOT/"focused-compile-v1"
CP=dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
SP=dict(bytes=57782,sha256="452373559f89969461230e080786bf848d5fcac36ade3d1d87b35961035eb3af")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(name,raw):
 p=OUTPUT/name;p.write_bytes(raw);p.chmod(0o644)
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1
 raw=path.read_bytes();after=path.lstat()
 assert tuple(getattr(before,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns"))==tuple(getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns"))
 return raw
os.umask(0o022);OUTPUT.mkdir(parents=True,exist_ok=False)
report=dict(schema="heptatorch.adam-f64-parameter.focused-native-compile.v1",status="FAIL",whole_runtime_compiled=False,native_numeric_executed=False,Torch_executed=False,numerically_qualified=False)
try:
 compiler=read(COMPILER);source=read(PACKAGE/"focused-unit.hepta")
 assert pin(compiler)==CP and stat.S_IMODE(COMPILER.stat().st_mode)==0o500 and pin(source)==SP
 request=dict(argv=[str(COMPILER)],cwd=str(OUTPUT),env={"PATH":""},timeout_seconds=120,input=SP,compiler=CP)
 save("request.json",encode(request));save("source.hepta",source)
 started=time.monotonic()
 try:
  p=subprocess.run([str(COMPILER)],input=source,capture_output=True,cwd=OUTPUT,env={"PATH":""},timeout=120)
  stdout,stderr=p.stdout,p.stderr
  terminal=dict(started=True,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False,elapsed_seconds=time.monotonic()-started)
 except subprocess.TimeoutExpired as e:
  stdout,stderr=e.stdout or b"",e.stderr or b""
  terminal=dict(started=True,timed_out=True,elapsed_seconds=time.monotonic()-started,stdout_EOF=False,stderr_EOF=False)
 save("compiler.stdout",stdout);save("compiler.stderr",stderr)
 terminal.update(stdout=pin(stdout),stderr=pin(stderr));save("terminal.json",encode(terminal))
 assert not terminal["timed_out"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not stderr
 assert len(stdout)>=64 and stdout[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<HH",stdout,16)==(1,62)
 assert read(COMPILER)==compiler and read(PACKAGE/"focused-unit.hepta")==source
 report.update(status="PASS_FOCUSED_ABI3_OBJECT_COMPILE_ONLY",compiler=CP,source=SP,object=pin(stdout),terminal=terminal,
               frozen_inputs_unchanged=True,compiler_executed=True,HIA_native_type_effect_and_ownership_checker_executed=True,private_descriptor_ABI=3)
except BaseException:report["error"]=traceback.format_exc()
save("report.json",encode(report));print(json.dumps(report),flush=True)
raise SystemExit(int(report["status"]!="PASS_FOCUSED_ABI3_OBJECT_COMPILE_ONLY"))
