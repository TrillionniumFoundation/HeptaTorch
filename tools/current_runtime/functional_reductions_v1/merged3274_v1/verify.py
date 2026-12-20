"""Verify the merged 23-entry Python surface against a real native3274 run."""
import argparse,base64,gzip,hashlib,importlib.util,io,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
NS="tools/current_runtime/functional_reductions_v1/merged3274_v1"
BASIS_NS="tools/current_runtime/functional_reductions_v1/actual4fac_v1"
IMAGE={"bytes":13836288,"sha256":"3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2"}
SOURCE="f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903"
ARCHIVE={"bytes":217041,"sha256":"5fc30feb13ef8a75002eacf22a59b9824d1080d752ed8dfe4d1783dafc75e9f0"}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(n):
 p=PurePosixPath(n);assert p.parts and not p.is_absolute()and p.as_posix()==n and all(x not in(".","..","")for x in p.parts)
 return p
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def norm(x):
 if x.get("status")=="fulfilled":x=x["value"]
 assert not x.get("isError",False)
 return x["structuredContent"]if x.get("structuredContent")is not None else json.loads("".join(c["text"]for c in x["content"]if c["type"]=="text"))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);p.add_argument("--basis-package",type=Path)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 root=Path(__file__).resolve().parent;basis=(a.basis_package or root.parent/"actual4fac_v1").resolve()
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic();inputs={}
 def read(path):
  path=path.resolve();before=physical(path);b=path.read_bytes();assert before==physical(path)
  row={"physical":before,**pin(b)}
  if str(path)in inputs:assert inputs[str(path)]==row
  else:inputs[str(path)]=row
  return b
 def jp(path):return json.loads(read(path))
 manifest=jp(root/"publication-manifest.json")
 assert manifest["schema"]=="heptatorch.functional-reductions.merged3274.publication.v1"
 for row in manifest["files"]:
  path=root/safe(row["path"]);b=read(path);assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  assert stat.S_IMODE(path.stat().st_mode)==(int(row["mode"],8)&0o777)
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 basis_manifest=read(basis/"publication-manifest.json")
 assert pin(basis_manifest)=={"bytes":43966,"sha256":"4b9f55985a41bea288efde65fdd2e3ced338dcb90a950e47249d7442b5a72425"}
 for row in json.loads(basis_manifest)["files"]:
  if row["path"].startswith(BASIS_NS+"/"):path=basis/safe(row["path"][len(BASIS_NS)+1:])
  else:
   assert row["path"]in["bindings/python/heptatorch/"+n for n in("__init__.py","_functional.py","_tensor.py")]
   path=basis/"bindings/heptatorch"/Path(row["path"]).name
  b=read(path);assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
  assert stat.S_IMODE(path.stat().st_mode)==(int(row["mode"],8)&0o777)
 def child(name,argv):
  ctrl=out/name;ctrl.mkdir()
  begin=time.monotonic();r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  save(ctrl/"stdout.bin",r.stdout);save(ctrl/"stderr.bin",r.stderr)
  t={"argv":argv,"exit_code":r.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(r.stdout),"stderr":pin(r.stderr),"elapsed_seconds":time.monotonic()-begin}
  save(ctrl/"terminal.json",enc(t));assert r.returncode==0 and r.stderr==b"",t
  return t
 basis_output=out/"basis-readback"
 child("basis-control",[sys.executable,"-I","-S","-B",str(basis/"verify.py"),"--output",str(basis_output)])
 R=basis_output/"originals";br=jp(basis_output/"report.json")
 assert br["status"]=="COMPLETE_ORIGINALS_AND_RECORD_REPLAY_PASS"and br["comparison_checks"]==1418 and br["comparison_mismatches"]==0
 idx=jp(root/"archive/archive-index.json");assert idx["archive"]==ARCHIVE and idx["logical_files"]==680 and idx["logical_bytes"]==1778933
 downloads={}
 base="/var/tmp/HeptaTorch-functional-reductions-merged3274-records-v1/"
 for path in sorted((root/"retrieval-sdk").glob("*.json")):
  data=norm(jp(path));assert data["truncated"]is False
  for row in data["files"]:
   b=row["text"].encode();assert row["eof"]and pin(b)=={"bytes":row["size"],"sha256":row["sha256"]}and row["path"].startswith(base)
   name=safe(row["path"][len(base):]).as_posix()
   if name in downloads:assert downloads[name]==b
   downloads[name]=b;assert read(root/"archive"/name)==b
 assert set(downloads)=={"archive-index.json","report.json","executed-sealer.py",*(x["path"]for x in idx["parts"])}
 archive=bytearray()
 for row in idx["parts"]:
  raw=read(root/"archive"/safe(row["path"]));assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
  decoded=base64.b64decode(raw,validate=False);assert base64.b64encode(decoded)+b"\n"==raw and pin(decoded)==row["decoded"]and row["decoded_offset"]==len(archive)
  archive.extend(decoded)
 assert pin(archive)==ARCHIVE;tar=gzip.decompress(archive);assert pin(tar)==idx["tar"]
 save(out/"native-originals.tar.gz",archive);restored=out/"native-originals";restored.mkdir();seen=set()
 with tarfile.open(fileobj=io.BytesIO(tar),mode="r:")as tf:
  it=iter(tf);first=next(it);assert first.isreg()and first.name=="manifest.json"
  mr=tf.extractfile(first).read();assert pin(mr)==idx["manifest"];original_manifest=json.loads(mr)
  assert original_manifest["schema"]=="heptatorch.functional-reductions.remote-originals.v1"
  rows={safe(x["path"]).as_posix():x for x in original_manifest["files"]};assert len(rows)==len(original_manifest["files"])==680
  for member in it:
   assert member.isreg()and member.name.startswith("originals/")
   name=safe(member.name[10:]).as_posix();assert name in rows and name not in seen;row=rows[name]
   b=tf.extractfile(member).read();assert pin(b)=={k:row[k]for k in("bytes","sha256")}and member.size==row["bytes"]and member.mode==row["mode"]
   assert row["mode"]&~0o777==0
   target=restored/name;save(target,b,row["mode"]);assert read(target)==b and stat.S_IMODE(target.stat().st_mode)==row["mode"];seen.add(name)
 assert seen==set(rows)and sum(x["bytes"]for x in rows.values())==1778933
 save(out/"native-original-manifest.json",mr)
 def sdk_terminal(directory,expected_job):
  rq=jp(directory/"request.json");start=norm(jp(directory/"start-sdk.json"));s=norm(jp(directory/"status-sdk.json"));streams=norm(jp(directory/"streams-sdk.json"))
  assert start["job"]["id"]==s["job_id"]==streams["job_id"]==expected_job
  assert start["job"]["args"]==rq["args"]and start["job"]["executable"]==rq["executable"]and start["job"]["cwd"]==rq["cwd"]
  assert s["exit_code"]==0 and s["state"]=="succeeded"and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]
  for name in("stdout","stderr"):
   z=streams[name];b=bytes.fromhex(z["bytes_hex"])
   assert z["eof"]and z["offset"]==0 and b==z["text"].encode()and len(b)==z["size"]==z["next_offset"]
   assert s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]==len(b)
   assert s["log_synced"][name]and not s["log_truncated"][name]and s["log_errors"][name]is None
  assert streams["stderr"]["size"]==0
  return rq,s
 native=restored/"native-merged3274";actual=native/"actual"
 native_request,native_status=sdk_terminal(root/"actual-sdk","1a294febe85-d253-9bb")
 seal_request,seal_status=sdk_terminal(root/"seal-sdk","1a2950412e5-d253-a0b")
 assert native_request["args"][-1].encode()==read(native/"executed-controller.py")
 assert seal_request["args"][-1].encode()==read(root/"archive/executed-sealer.py")
 seal=jp(root/"archive/report.json");assert seal["status"]=="PASS_COMPLETE_REMOTE_ORIGINALS_ARCHIVE"and seal["archive"]==ARCHIVE and seal["all_originals_physically_unchanged"]
 profile=jp(native/"image-profile.json");assert profile=={"image":IMAGE,"source_sha256":SOURCE,"qualification_transferred":False}
 payload=jp(native/"request-input.json");assert payload["profile"]==profile and len(payload["files"])==10
 for row in payload["files"]:
  raw=row["text"].encode();assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
  assert read(native/safe(row["path"]))==raw
 assert read(native/"run_native_canonical_v1.py")==read(R/"run_native_canonical_v1.py")
 assert read(native/"cases-canonical-v1.json")==read(R/"cases-canonical-v1.json")
 bindings=basis/"bindings/heptatorch";tested=native/"bindings/heptatorch"
 assert {p.name for p in tested.glob("*.py")}=={p.name for p in bindings.glob("*.py")}
 for path in tested.glob("*.py"):assert read(path)==read(bindings/path.name)==read(actual/"executed-source/bindings"/path.name)
 report=jp(actual/"report.json");assert report["status"]=="PASS"and report["image"]==IMAGE
 assert report["cases"]==report["passed_cases"]==74 and report["probes"]==18 and report["sessions"]==92 and report["frames"]==1902 and not report["failures"]
 assert read(actual/"inputs-before.json")==read(actual/"inputs-after.json")
 external=0;source_inputs=0;old_native="/var/tmp/HeptaTorch-functional-reductions-native-root-v3/"
 for row in jp(actual/"inputs-before.json"):
  expected={k:row[k]for k in("bytes","sha256")}
  if expected==IMAGE:external+=1;assert row["path"]==payload["binary"];continue
  assert row["path"].startswith(old_native);name=safe(row["path"][len(old_native):]);path=native/name
  assert pin(read(path))==expected and stat.S_IMODE(path.stat().st_mode)==row["mode"]
  original_row=rows["native-merged3274/"+name.as_posix()];assert original_row["physical"]==row["physical"]and original_row["mode"]==row["mode"];source_inputs+=1
 assert external==1 and source_inputs==11
 input_rows=jp(actual/"inputs-before.json");assert len(input_rows)==len({x["path"]for x in input_rows})==12
 assert {x["path"]for x in input_rows}=={payload["binary"],old_native+"image-profile.json",*(old_native+x["path"]for x in payload["files"])}
 old=read(R/"compare_native_torch_v1.py").decode();new=old;edits=[]
 def replace(before,after):
  nonlocal new
  assert new.count(before)==1;new=new.replace(before,after);edits.append({"before":before,"after":after})
 replace('R=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/functional-reductions-v1")',"R=Path("+repr(str(R))+")")
 comparison_out=out/"comparison"
 replace('OUT=R/"native-torch-comparison-v1";OUT.mkdir(exist_ok=False)',"OUT=Path("+repr(str(comparison_out))+");OUT.mkdir(exist_ok=False)")
 first=old.index("at=time.monotonic();native_files={};retrieval=[]");last=old.index('nreport=nfile("actual/report.json")')
 original_ingest=old[first:last]
 new_ingest="at=time.monotonic();native_files={};retrieval=[]\nremote="+repr(old_native)+"\nnative_root=Path("+repr(str(native))+")\n"
 new_ingest+="for p in sorted(native_root.rglob('*')):\n if p.is_file():\n  b=read(p);name=p.relative_to(native_root).as_posix();native_files[remote+name]=b;retrieval.append({'original_path':remote+name,'recovered_bytes':pin(b)})\n"
 new_ingest+='def nfile(name):return json.loads(native_files[remote+name])\n'
 replace(original_ingest,new_ingest)
 replace('R/"remote-native-v2/status-sdk.json"',"Path("+repr(str(root/"actual-sdk/status-sdk.json"))+")")
 replace('R/"remote-native-v2/streams-sdk.json"',"Path("+repr(str(root/"actual-sdk/streams-sdk.json"))+")")
 replace('"1a294d4b1a9-d253-787"','"1a294febe85-d253-9bb"')
 numerical=old[old.index('formats={"float32"'):old.index('save("checks.json"')]
 assert new[new.index('formats={"float32"'):new.index('save("checks.json"')]==numerical
 undo=new
 for change in reversed(edits):
  assert undo.count(change["after"])==1;undo=undo.replace(change["after"],change["before"])
 assert undo==old
 comparison=out/"compare-current.py";save(comparison,new.encode())
 save(out/"comparison-adaptation.json",enc({"original":pin(old.encode()),"derived":pin(new.encode()),"changes":edits,"whole_inverse_exact":True,"all_numerical_checks_and_tolerances_unchanged":True,"numerical_body":pin(numerical.encode()),"new_ingest":"complete newly restored native originals, linked to authoritative H SDK and full archive"}))
 child("comparison-control",[sys.executable,"-I","-S","-B",str(comparison)])
 comp=jp(comparison_out/"report.json");assert comp["checks"]==1418 and comp["mismatches"]==0 and comp["native_image"]==IMAGE
 replay_out=out/"record-replay"
 child("replay-control",[sys.executable,"-I","-S","-B",str(root/"replay_current.py"),"--basis-replay",str(basis/"replay_records.py"),"--actual",str(actual),"--bindings",str(bindings),"--output",str(replay_out)])
 replay=jp(replay_out/"report.json");assert replay["status"]=="PASS_MERGED3274_COMPLETE_RECORD_REPLAY"and replay["sessions"]==92 and replay["frames"]==1902
 for path in list(inputs):read(Path(path))
 save(out/"complete-input-identities.json",enc(inputs))
 result={"status":"PASS_MERGED3274_COMPLETE_ORIGINALS_AND_FINITE_COMPARISON","native_image":IMAGE,"source_sha256":SOURCE,
 "original_files":680,"original_logical_bytes":1778933,"archive":ARCHIVE,"all_original_bytes_and_modes_verified":True,
 "cases":74,"probes":18,"sessions":92,"frames":1902,"comparison_checks":1418,"comparison_mismatches":0,
 "all_recorded_requests_and_case_assertions_replayed":True,"all_ten_source_inputs_rebound_to_whole_bytes":True,"generated_image_profile_rebound":True,"all_twelve_execution_inputs_accounted_for":True,"all_archived_execution_input_physical_identities_exact":True,
 "all_eight_shape_nine_basic_six_reduction_exports_preserved":True,"basis_public_manifest_sha256":hashlib.sha256(basis_manifest).hexdigest(),
 "external_native_image":"full original ELF is pinned; it is not one of this archive's 680 record files",
 "actual_native_job":"1a294febe85-d253-9bb","actual_native_outer_elapsed_seconds":jp(native/"terminal.json")["elapsed_seconds"],
 "native_executed_by_this_reader":False,"Torch_executed_by_this_reader":False,"fixed_Torch_reference_version":"2.15.0+cpu",
 "fixed_Torch_reference_git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","original_physical_identities_not_transferred":True,
 "all_reader_inputs_physically_unchanged":True,"complete_installed_distribution_qualified":False,"source33_qualified":False,
 "original35_qualified":False,"default_promoted":False,"full_rewrite_complete":False,"elapsed_seconds":time.monotonic()-started}
 save(out/"report.json",enc(result));print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
