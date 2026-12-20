"""Bind the actual ffb9 cold product, run the frozen peer eight, and seal all finite observations."""
import base64,gzip,hashlib,json,os,re,signal,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/var/tmp/HeptaTorch-f64-unary-seven-compat-v1/successor-v3/actual-v1")
NATIVE=BASE/"native-first/heptatorch"
BUILD=BASE/"native-first/build.json"
SOURCE=BASE/"candidate/tools/current_runtime/source/runtime.hepta"
IMAGE="ffb9a927c99e05d05262207268f19c41eeb57d051682e67749184c58e1958be3"
SOURCE_SHA="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1"
BUILD_SHA="63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796"
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
 with Path(p).open("xb") as f:f.write(enc(v));f.flush();os.fsync(f.fileno())
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(path):
 path=Path(path);h=hashlib.sha256();size=0
 with path.open("rb") as f:
  before=physical(os.fstat(f.fileno()))
  while b:=f.read(65536):h.update(b);size+=len(b)
  after=physical(os.fstat(f.fileno()))
 assert before==after and size==before[4]
 return dict(path=str(path),resolved_path=str(path.resolve()),bytes=size,sha256=h.hexdigest(),physical=before,
             mode=stat.S_IMODE(before[2]))
def main():
 report=dict(schema="heptatorch.relu-sqrt.peer-eight.native-controller.v1",status="FAIL_SETUP",
   native_executed=False,torch_executed=False,source33_qualified=False,default_promoted=False,
   original35_qualified=False,global_owner_qualified=False,strict_pair_reperformed=False)
 try:
  raw=BUILD.read_bytes();assert hashlib.sha256(raw).hexdigest()==BUILD_SHA
  assert raw==(ROOT/"native-build-source.json").read_bytes()
  build=json.loads(raw)
  assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["link_exit"]==0
  assert build["source_sha256"]==SOURCE_SHA and build["native_sha256"]==IMAGE
  assert build["limits"]==LIMITS and not build["objects_reused"] and build["all_inputs_unchanged"]
  assert len(build["processes"])==32 and len(build["units"])==31
  assert all(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 for p in build["processes"])
  assert len({p["name"] for p in build["processes"]})==32
  assert {p["name"] for p in build["processes"]}=={u["name"] for u in build["units"]}|{"link"}
  source_pin=pin(SOURCE);native_pin=pin(NATIVE)
  assert source_pin["sha256"]==SOURCE_SHA and native_pin["sha256"]==IMAGE and native_pin["bytes"]==13869056
  assert source_pin["bytes"]==build["inputs"][str(SOURCE)]["bytes"]
  text=SOURCE.read_text();protocol=ROOT/"protocol-current-bodies";protocol.mkdir()
  expected=json.loads((ROOT/"protocol-baseline-bodies/index.json").read_bytes());functions=[]
  for row in expected:
   name=row["name"];matches=list(re.finditer(r"^fn "+re.escape(name)+r"\(",text,re.M));assert len(matches)==1
   start=matches[0].start();end=text.index("\nend\n",start)+5;b=text[start:end].encode()
   assert len(b)==row["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]
   assert b==(ROOT/"protocol-baseline-bodies"/(name+".hepta")).read_bytes()
   target=protocol/(name+".hepta");target.write_bytes(b);functions.append(dict(name=name,**pin(target)))
  save(protocol/"index.json",dict(actual_source=source_pin,functions=functions,
    complete_functions_equal_baseline=True,protocol=[201,1,1,"alias_handle","raw_f64_word",1,0,0],
    no_grad_one_bypasses_tracked_write_refusal=True,version_bump_actual_body="bump_version",
    limited_to_test_adapter_binding=True,full_command_domain_proof=False))
  del text
  object_paths=[]
  for unit in build["units"]:
   matches=list(NATIVE.parent.rglob(unit["name"]+".o"));assert len(matches)==1,(unit["name"],[str(x) for x in matches])
   p=matches[0];q=pin(p)
   assert (q["bytes"],q["sha256"])==(unit["object_bytes"],unit["object_sha256"])
   source_path=BASE/"candidate/tools/current_runtime/source/units"/(unit["name"]+".hepta")
   source_unit=pin(source_path);assert source_unit["sha256"]==unit["source_sha256"]
   object_paths.extend([p,source_path])
  external=[NATIVE,BUILD,SOURCE,BASE/"candidate/tools/current_runtime/source/manifest.json",Path(sys.executable),*object_paths]
  local=[p for p in sorted(ROOT.rglob("*")) if p.is_file()]
  before={str(p):pin(p) for p in [*external,*local]}
  save(ROOT/"inputs-before.json",before)
  control=ROOT/"native-control-v1";control.mkdir()
  command=[sys.executable,"-I","-S","-B",str(ROOT/"native_observe.py"),"--binary",str(NATIVE),
           "--source",str(SOURCE),"--build",str(BUILD),"--output",str(ROOT/"native-v1")]
  save(control/"request.json",dict(argv=command,timeout_seconds=300,original_matrix_unchanged=True))
  start=time.monotonic();timed_out=False
  with (control/"stdout.bin").open("xb") as stdout,(control/"stderr.bin").open("xb") as stderr:
   child=subprocess.Popen(command,stdout=stdout,stderr=stderr,start_new_session=True)
   report["native_executed"]=True
   try:code=child.wait(timeout=300)
   except subprocess.TimeoutExpired:
    timed_out=True;os.killpg(child.pid,signal.SIGTERM)
    try:code=child.wait(timeout=5)
    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
  terminal=dict(argv=command,pid=child.pid,exit_code=code,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
    stdout_eof=True,stderr_eof=True,stdout=pin(control/"stdout.bin"),stderr=pin(control/"stderr.bin"))
  save(control/"terminal.json",terminal)
  after={p:pin(p) for p in before};assert before==after
  save(ROOT/"inputs-after.json",after)
  report.update(status="FAIL_FINITE_NATIVE",process=terminal,all_inputs_physical_unchanged=True,
    build=pin(BUILD),native=pin(NATIVE),source=pin(SOURCE),unit_count=31,recorded_cold_tool_processes=32,
    actual_object_and_unit_bytes_read_back=62)
  result_path=ROOT/"native-v1/report.json"
  if result_path.exists():
   result=json.loads(result_path.read_bytes());assert result["total"]==8
   report.update(native_report=pin(result_path),native_status=result["status"],passed=result["passed"],total=result["total"],
      frames=result["total_frames"],checks=result["total_checks"])
   if code==0 and not timed_out and result["status"]=="PASS":report["status"]="PASS_FINITE_NATIVE_OBSERVATIONS"
 except BaseException:
  report["error"]=traceback.format_exc()
 save(ROOT/"report.json",report)
 files=[p for p in sorted(ROOT.rglob("*")) if p.is_file()]
 rows=[dict(relative=p.relative_to(ROOT).as_posix(),**pin(p)) for p in files]
 export=ROOT/"export-v1";export.mkdir();archive=export/"originals.tar.gz"
 with archive.open("xb") as output:
  with gzip.GzipFile(fileobj=output,mode="wb",mtime=0,filename="",compresslevel=6) as gz:
   with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for row in rows:
     p=Path(row["path"]);info=tarfile.TarInfo(row["relative"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0
     with p.open("rb") as f:tar.addfile(info,f)
  output.flush();os.fsync(output.fileno())
 found=set();lookup={r["relative"]:r for r in rows}
 with tarfile.open(archive,"r|gz") as tar:
  for m in tar:
   b=tar.extractfile(m).read();r=lookup[m.name]
   assert m.isfile() and m.mode==r["mode"] and len(b)==r["bytes"] and hashlib.sha256(b).hexdigest()==r["sha256"]
   assert b==Path(r["path"]).read_bytes() and pin(r["path"])=={k:v for k,v in r.items() if k!="relative"}
   assert m.name not in found;found.add(m.name)
 assert found==set(lookup)
 save(export/"members.json",dict(files=rows,count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),
   complete_whole_bytes_modes_and_original_physical_unchanged=True))
 parts=[]
 with archive.open("rb") as f:
  offset=0
  while b:=f.read(48000):
   name="part-"+str(len(parts)).zfill(5)+".b64";encoded=base64.b64encode(b)+b"\n";(export/name).write_bytes(encoded)
   parts.append(dict(file=name,offset=offset,bytes=len(encoded),sha256=hashlib.sha256(encoded).hexdigest(),
      decoded_bytes=len(b),decoded_sha256=hashlib.sha256(b).hexdigest()));offset+=len(b)
 save(export/"manifest.json",dict(status=report["status"],archive=pin(archive),members=pin(export/"members.json"),
   parts=parts,member_count=len(rows),logical_bytes=sum(r["bytes"] for r in rows),report=pin(ROOT/"report.json")))
 print(json.dumps(dict(status=report["status"],passed=report.get("passed"),total=report.get("total"),
   manifest=pin(export/"manifest.json"),report=pin(ROOT/"report.json")),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_FINITE_NATIVE_OBSERVATIONS" else 1
if __name__=="__main__":raise SystemExit(main())
