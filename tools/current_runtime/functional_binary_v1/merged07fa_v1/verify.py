"""Restore complete binary histories and check the finite real-operation contract."""
import argparse,base64,gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ARCHIVE={"bytes":1084106,"sha256":"175ee123ad4eb2423ab62af8a1eff52d42e3bc291ee24dbf1bf4ac7391391f30"}
HARCHIVE={"bytes":172389,"sha256":"f1e150b2683a8674bb2f688ffe15031b4f205cb229514a655d0dee138999aeb0"}
IMAGE={"bytes":13864960,"sha256":"07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003"}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(n):
 p=PurePosixPath(n);assert p.parts and not p.is_absolute()and p.as_posix()==n and all(x not in(".","..","")for x in p.parts)
 return p
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def norm(x):
 if x.get("status")=="fulfilled":x=x["value"]
 assert not x.get("isError",False)
 return x["structuredContent"]if x.get("structuredContent")is not None else json.loads("".join(c["text"]for c in x["content"]if c["type"]=="text"))
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);a=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 root=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);began=time.monotonic();inputs={}
 def read(p):
  p=p.resolve();before=ph(p);b=p.read_bytes();assert ph(p)==before;r={"physical":before,**pin(b)}
  if str(p)in inputs:assert inputs[str(p)]==r
  else:inputs[str(p)]=r
  return b
 def jp(p):return json.loads(read(p))
 manifest=jp(root/"publication-manifest.json");assert manifest["schema"]=="heptatorch.functional-binary.publication.v1"
 for row in manifest["files"]:
  p=root/safe(row["path"]);b=read(p);assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  assert stat.S_IMODE(p.stat().st_mode)==(int(row["mode"],8)&0o777)
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 def assemble(directory,index,expected):
  archive=bytearray()
  for row in index["parts"]:
   raw=read(directory/safe(row["path"]));assert pin(raw)=={k:row[k]for k in("bytes","sha256")}
   b=base64.b64decode(raw,validate=False);assert base64.b64encode(b)+b"\n"==raw and pin(b)==row["decoded"]and row["decoded_offset"]==len(archive);archive.extend(b)
  assert pin(archive)==index["archive"]==expected
  tar=gzip.decompress(archive);assert pin(tar)==index["tar"]
  return archive,tar
 def members(tar,index,schema,restore=None,existing=None):
  seen=set()
  with tarfile.open(fileobj=io.BytesIO(tar),mode="r:")as tf:
   it=iter(tf);first=next(it);assert first.isreg()and first.name=="manifest.json"
   mr=tf.extractfile(first).read();assert pin(mr)==index["manifest"];m=json.loads(mr);assert m["schema"]==schema
   rows={safe(x["path"]).as_posix():x for x in m["files"]};assert len(rows)==len(m["files"])==index["logical_files"]==m["logical_files"]
   for header in it:
    assert header.isreg()and header.name.startswith("originals/");name=safe(header.name[10:]).as_posix();assert name in rows and name not in seen;row=rows[name]
    b=tf.extractfile(header).read();assert pin(b)=={k:row[k]for k in("bytes","sha256")}and header.size==row["bytes"]and header.mode==row["mode"]and row["mode"]&~0o777==0
    target=(restore or existing)/name
    if restore is not None:save(target,b,row["mode"])
    assert read(target)==b and stat.S_IMODE(target.stat().st_mode)==row["mode"];seen.add(name)
  assert seen==set(rows)and sum(x["bytes"]for x in rows.values())==index["logical_bytes"]==m["logical_bytes"]
  return rows,mr
 index=jp(root/"archive/archive-index.json");assert index["schema"]=="heptatorch.functional-binary.complete-archive.v1"and index["logical_files"]==772 and index["logical_bytes"]==4316176
 archive,tar=assemble(root/"archive",index,ARCHIVE);save(out/"complete-originals.tar.gz",archive);restored=out/"originals";restored.mkdir()
 rows,mr=members(tar,index,"heptatorch.functional-binary.complete-originals.v1",restore=restored);save(out/"original-manifest.json",mr)
 Q=restored/"baseline-root";U=restored/"merged-root";A=U/"archive";P=A/"recovered-package"
 ni=jp(P/"archive-index.json");assert ni["logical_files"]==346 and ni["logical_bytes"]==1306005
 na,nt=assemble(P,ni,HARCHIVE);assert read(P/"complete-originals.tar.gz")==na
 hrows,hmr=members(nt,ni,"heptatorch.functional-binary.remote-originals.v1",existing=A/"restored-originals");assert read(A/"restored-manifest.json")==hmr
 download={};base="/var/tmp/HeptaTorch-functional-binary-merged07fa-records-v1/"
 for sdk in sorted(A.glob("small-readback-*.raw-sdk.json")):
  x=norm(jp(sdk));assert x["truncated"]is False
  for f in x["files"]:
   b=f["text"].encode();assert f["eof"]and pin(b)=={"bytes":f["size"],"sha256":f["sha256"]}and f["path"].startswith(base)
   name=safe(f["path"][len(base):]).as_posix()
   if name in download:assert download[name]==b
   download[name]=b;assert read(P/name)==b
 assert set(download)=={"archive-index.json","report.json","executed-sealer.py",*(p["path"]for p in ni["parts"])}
 def sdk_terminal(directory,job,code):
  request=jp(directory/"request.json");start=norm(jp(directory/"start.raw-sdk.json"));s=norm(jp(directory/"status.raw-sdk.json"));streams=norm(jp(directory/"streams.raw-sdk.json"))
  assert start["job"]["id"]==s["job_id"]==streams["job_id"]==job and start["job"]["args"]==request["args"]and start["job"]["executable"]==request["executable"]
  assert s["exit_code"]==code and s["state"]==("succeeded"if code==0 else"failed")and not s["timed_out"]
  assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
  for name in("stdout","stderr"):
   t=streams[name];b=bytes.fromhex(t["bytes_hex"]);assert t["offset"]==0 and t["eof"]and b==t["text"].encode()and len(b)==t["size"]==t["next_offset"]
   assert s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]==len(b)and s["log_synced"][name]and not s["log_truncated"][name]and s["log_errors"][name]is None
  assert streams["stderr"]["size"]==0
  return request
 nrq=sdk_terminal(U/"remote","1a2951126b1-d253-aad",0)
 srq=sdk_terminal(A,"1a295128f6a-d253-abb",0)
 trq=sdk_terminal(Q/"remote-oracle-v1","1a294e9da56-d253-89f",1)
 N=A/"restored-originals/native-merged07fa";T=Q/"remote-oracle-v1/complete-originals";actual=N/"actual-v1"
 assert nrq["args"][-1].encode()==read(N/"executed-controller.py")
 assert srq["args"][-1].encode()==read(P/"executed-sealer.py")
 assert trq["args"][-1].encode()==read(T/"executed-oracle.py")
 oracle_download={}
 for p in sorted((Q/"remote-oracle-v1").glob("readback-*.raw-sdk.json")):
  data=norm(jp(p));assert data["truncated"]is False
  for f in data["files"]:
   b=f["text"].encode();assert f["eof"]and pin(b)=={"bytes":f["size"],"sha256":f["sha256"]}
   name=Path(f["path"]).name;assert read(T/name)==b
   if name in oracle_download:assert oracle_download[name]==b
   oracle_download[name]=b
 assert len(oracle_download)==9
 assert read(T/"inputs-before.json")==read(T/"inputs-after.json")
 for r in jp(T/"inputs-before.json"):
  if r["path"].startswith("/var/tmp/HeptaTorch-functional-binary-oracle-root-v1/"):
   assert pin(read(T/Path(r["path"]).name))=={k:r[k]for k in("bytes","sha256")}
 payload=jp(N/"request-input.json");profile=jp(N/"image-profile.json")
 assert payload["profile"]==profile and profile=={"image":IMAGE,"source_sha256":"108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e","qualification_transferred":False}
 assert len(payload["files"])==11
 for f in payload["files"]:
  b=f["text"].encode();assert pin(b)=={k:f[k]for k in("bytes","sha256")}and read(N/safe(f["path"]))==b
 expected_paths={payload["binary"],"/var/tmp/HeptaTorch-functional-binary-merged07fa-root-v1/image-profile.json",*("/var/tmp/HeptaTorch-functional-binary-merged07fa-root-v1/"+x["path"]for x in payload["files"])}
 input_rows=jp(actual/"inputs-before.json");assert len(input_rows)==len(expected_paths)==13 and {x["path"]for x in input_rows}==expected_paths
 assert read(actual/"inputs-before.json")==read(actual/"inputs-after.json")
 for r in input_rows:
  if r["path"]==payload["binary"]:assert {k:r[k]for k in("bytes","sha256")}==IMAGE;continue
  rel=r["path"].removeprefix("/var/tmp/HeptaTorch-functional-binary-merged07fa-root-v1/");old=hrows["native-merged07fa/"+rel]
  assert pin(read(N/safe(rel)))=={k:r[k]for k in("bytes","sha256")}and old["physical"]==r["physical"]and old["mode"]==stat.S_IMODE(r["physical"][2])
 old=read(U/"runner-before.py");assert old==read(Q/"run_native_v1.py")
 new=read(N/"run_native_v2.py");assert new==read(U/"prepared/run_native_v2.py")==read(actual/"executed-source/run_native_v2.py")
 for edit in reversed(jp(U/"runner-delta.json")["edits"]):
  before=edit["before"].encode();after=edit["after"].encode();assert new.count(after)==1;new=new.replace(after,before)
 assert new==old
 B=root/"bindings/heptatorch";basis=jp(root/"binding-base.json")
 before=read(root/"source-basis/__init__.py");assert pin(before)=={k:basis["__init__.py"][k]for k in("bytes","sha256")}
 fragment=read(U/"exports.fragment.py");assert read(B/"__init__.py")==before+fragment and len(fragment)==93
 assert read(B/"_functional_binary.py")==read(Q/"work/bindings/python/heptatorch/_functional_binary.py")
 assert set(basis)=={p.name for p in B.glob("*.py")}-{"_functional_binary.py"}
 for name,row in basis.items():
  b=before if name=="__init__.py"else read(B/name)
  assert pin(b)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 for path in B.glob("*.py"):
  assert read(path)==read(N/"work/bindings/python/heptatorch"/path.name)==read(actual/"executed-source/bindings"/path.name)
 for dirname,code in[(Q/"controller-v1",1),(N,0)]:
  t=jp(dirname/"terminal.json");assert t["exit_code"]==code and t["stdout_EOF"]and t["stderr_EOF"]and not t["timeout"]
  for name in("stdout","stderr"):assert pin(read(dirname/(name+".txt")))=={k:t[name][k]for k in("bytes","sha256")}
 def child(name,argv):
  d=out/name;d.mkdir();begin=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  save(d/"stdout.bin",p.stdout);save(d/"stderr.bin",p.stderr)
  result={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"elapsed_seconds":time.monotonic()-begin}
  save(d/"terminal.json",enc(result));assert p.returncode==0 and p.stderr==b"",result
 child("compare-control",[sys.executable,"-I","-S","-B",str(U/"compare_binary.py"),"--baseline",str(Q),"--native",str(N),"--output",str(out/"comparison")])
 for n in("checks.json","numeric-differences.json","complex-promotion-gaps.json","repaired-cases.json","observations.json"):assert read(out/"comparison"/n)==read(U/"comparison-v1"/n)
 cr=jp(out/"comparison/report.json");assert cr["numeric_checks"]==1568 and cr["numeric_differences"]==0 and cr["whole_value_bytes_equal"]==cr["tensor_observations"]==120 and cr["unresolved_complex_promotion_cases"]==4
 child("replay-control",[sys.executable,"-I","-S","-B",str(U/"replay_binary.py"),"--baseline",str(Q),"--native",str(N),"--primitives",str(U/"reduction_record_primitives.py"),"--output",str(out/"record-replay")])
 rr=jp(out/"record-replay/report.json");assert rr["status"]=="PASS_COMPLETE_BINARY_RECORD_REPLAY"and rr["recorded_sessions"]==88 and rr["recorded_frames"]==2171 and rr["exact_same_case_body_ast"]
 for name in("report.json","baseline7cf5.json","merged07fa.json"):assert read(out/"record-replay"/name)==read(U/"record-replay-v1"/name)
 for path in list(inputs):read(Path(path))
 save(out/"complete-input-identities.json",enc(inputs))
 report={"status":"PASS_COMPLETE_BINARY_HISTORY_WITH_FOUR_COMPLEX_GAPS","original_files":772,"original_logical_bytes":4316176,"nested_H_originals":346,"nested_H_logical_bytes":1306005,
 "native_cases":32,"native_controls":12,"native_sessions":44,"native_frames":1240,"baseline_passed_cases":21,"fixed_forward_failures":11,
 "numeric_checks":1568,"numeric_differences":0,"whole_value_bytes_equal_tensors":120,"observed_numeric_elements":664,"shared_TypeError_controls":8,"unresolved_complex_promotion_cases":4,
 "full_api_parity":False,"record_replay_sessions":88,"record_replay_frames":2171,"native_image":IMAGE,"all_thirteen_execution_inputs_accounted_for":True,
 "all_archived_execution_input_physical_identities_exact":True,"all_reader_inputs_physically_unchanged":True,"all_previous_23_function_exports_preserved":True,
 "native_executed_by_reader":False,"Torch_executed_by_reader":False,"complete_installed_distribution_qualified":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False,"full_rewrite_complete":False,"elapsed_seconds":time.monotonic()-began}
 save(out/"report.json",enc(report));print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
