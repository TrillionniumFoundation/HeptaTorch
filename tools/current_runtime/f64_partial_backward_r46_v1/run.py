#!/usr/bin/env python3
"""Replay every retained request stream against the reconstructed exact native image."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row


import concurrent.futures,io,lzma,tarfile,time,traceback
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));R=json.loads(read(P/"REPLAYS.json"));E=json.loads(read(P/"EVIDENCE.json"));native=pathlib.Path(a.native).absolute();source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=x and O not in x.parents and x not in O.parents for x in(P,source,client,native.parent));O.mkdir(parents=True,mode=0o700)
for n in ast.parse(read(P/"build.py")).body:
 if isinstance(n,ast.FunctionDef)and n.name in("verify_source","verify_native"):exec(compile(ast.Module(body=[n],type_ignores=[]),str(P/"build.py"),"exec"))
verify_native(C,native,source,client)
def archive(e):
 encoded=b"".join(read(P/x["file"],x)for x in e["chunks"]);compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==e["compressed"];d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);raw=d.decompress(compressed,max_length=e["raw"]["bytes"]+1);assert len(raw)<=e["raw"]["bytes"]and d.eof and not d.unused_data and pin(raw)==e["raw"]
 tf=tarfile.open(fileobj=io.BytesIO(raw),mode="r:");members=tf.getmembers();assert all(x.isfile()and not x.linkname and not pathlib.PurePosixPath(x.name).is_absolute()and".."not in pathlib.PurePosixPath(x.name).parts for x in members);assert len({x.name for x in members})==len(members)
 mraw=tf.extractfile("ARCHIVE_MANIFEST.json").read();assert pin(mraw)==e["manifest"];idx=json.loads(mraw);assert set(x.name for x in members)==set(idx["files"])|{"ARCHIVE_MANIFEST.json"}
 blobs={}
 for x in members:
  b=tf.extractfile(x).read();assert len(b)==x.size
  if x.name!="ARCHIVE_MANIFEST.json":assert pin(b)==idx["files"][x.name];blobs[x.name]=b
 return blobs
e=E["evidence_assets"][R["asset"]];blobs=archive(e);assert set(R["families"])==set(C["frozen_gate_counts"])
tasks=[(family,i,row)for family,rows in R["families"].items()for i,row in enumerate(rows)]
def replay(t):
 family,i,row=t;request=blobs[row["request"]];response=blobs[row["response"]];assert pin(request)==row["request_pin"]and pin(response)==row["response_pin"]
 start=time.monotonic();p=subprocess.run([str(native)],input=request,capture_output=True,timeout=120,env={"PATH":""});D=O/family/str(i);out=put(D/"stdout.bin",p.stdout);err=put(D/"stderr.bin",p.stderr)
 rec=dict(family=family,stream=i,recorded_request=row["request"],exit_code=p.returncode,stdout=out,stderr=err,stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start,complete_response_equal=p.returncode==0 and not p.stderr and p.stdout==response)
 put(D/"PROCESS.json",enc(rec));return rec
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:results=list(ex.map(replay,tasks))
stable();passed=all(x["complete_response_equal"]for x in results);summary={f:dict(streams=len(rows),passed=sum(x["complete_response_equal"]for x in results if x["family"]==f))for f,rows in R["families"].items()}
report=dict(schema="heptatorch.partial4073.public-frozen-stream-replay.v1",status="PASS_ALL_FROZEN_NATIVE_STREAMS"if passed else"FAIL_PRESERVED",image=dict(path=str(native),**C["image"]),families=summary,streams=len(results),results=results,all_bound_input_bytes_and9_unchanged=True,actual_torch_rerun=False,original_nine_actual_comparison_reports_retained=True,frozen_gate_counts=C["frozen_gate_counts"],full_pytorch_rewrite_complete=False,wire3_or_union_qualification_claimed=False)
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,families=summary)),flush=True);raise SystemExit(0 if passed else 1)
