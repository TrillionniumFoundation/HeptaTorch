#!/usr/bin/env python3
"""Archive the complete observed layout12 execution without replay."""
import base64,hashlib,json,pathlib,resource,signal,struct,time,zipfile,zlib
B=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175")
D=B/"root-lowp-highrank-native-v1";C=D/"controls-e157-v3";O=D/"complete-e157-originals-v3"
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
start,cpu=time.monotonic(),time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create")
 need(p.read_bytes()==b,"whole readback")
def physical(p):
 s=p.stat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
O.mkdir(exist_ok=False)
inputs=[(p,"controls/"+str(p.relative_to(C)))for p in sorted(C.rglob("*"))if p.is_file()]
inputs.extend([(D/"PREPARE_LAYOUT12_NATIVE.v1.py","PREPARE_LAYOUT12_NATIVE.v1.py"),(pathlib.Path(__file__),"CAPTURE_LAYOUT12.v1.py"),(B/"root-lowp-highrank-reference-v1/PLAN.json","reference/PLAN.json"),(B/"root-lowp-highrank-reference-v1/actual-reference-v1/result/REPORT.json","reference/REPORT.json"),(B/"owner/adam-lowprecision-rankn-v1/native-bind-rebind-v1/NATIVE_IMAGE_BINDING.json","NATIVE_IMAGE_BINDING.json")])
files=[];data={}
for p,n in inputs:
 need(n not in data and not p.is_symlink(),"unique ordinary original");st=physical(p);raw=p.read_bytes();need(st==physical(p),"stable original")
 files.append(dict(name=n,content=pin(raw),path=str(p),physical=st));data[n]=raw
r=json.loads(data["controls/actual-native-layout12-v1/result/REPORT.json"]);t=json.loads(data["controls/actual-native-layout12-v1/process/TERMINAL.json"])
need(r["status"]=="PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES"and r["completed_cases"]==12 and r["passed_cases"]==12 and r["completed_stages"]==108,"original complete fixed-reference success retained")
need(t["exit_code"]==0 and t["cleanup_complete"]and t["stdout_EOF"]and t["stderr_EOF"],"original complete terminal")
m=dict(schema="heptatorch_layout12_complete_originals_v1",files=files,original_count=len(files),decoded_bytes=sum(x["content"]["bytes"]for x in files),session=60581,status=r["status"],source_dependency="tools/current_runtime/adam_lowprecision_rankn_v1/scoped-rebind-v1/COMPLETE_DELIVERY.json",native_executed=False)
mraw=enc(m);data["CAPTURE_MANIFEST.json"]=mraw;archive=O/"COMPLETE_ORIGINALS.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
 for n,raw in sorted(data.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100600<<16;z.writestr(i,raw,compresslevel=9)
zraw=archive.read_bytes()
with zipfile.ZipFile(archive)as z:
 need(len(z.infolist())==len(data),"all members")
 for i in z.infolist():
  need(z.read(i)==data[i.filename],"whole CRC and bytes");off=i.header_offset;fn,ex=struct.unpack_from("<HH",zraw,off+26);at=off+30+fn+ex
  dec=zlib.decompressobj(-15);decoded=dec.decompress(zraw[at:at+i.compress_size])+dec.flush()
  need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and decoded==data[i.filename],"complete DEFLATE EOF")
for x in files:
 p=pathlib.Path(x["path"]);need(physical(p)==x["physical"]and p.read_bytes()==data[x["name"]],"all originals unchanged")
parts=[]
for n,off in enumerate(range(0,len(zraw),393216)):
 name="PART_%03d.base64"%n;part=zraw[off:off+393216];raw=base64.b64encode(part)+b"\n";put(O/name,raw)
 need(base64.b64decode(raw)==part,"part inverse");parts.append(dict(name=name,content=pin(raw),decoded=pin(part),offset=off))
index=dict(schema="heptatorch_layout12_complete_archive_index_v1",archive=pin(zraw),parts=parts,manifest=pin(mraw),files=[dict(name=x["name"],content=x["content"])for x in files],originals=len(files),members=len(data),decoded_bytes=m["decoded_bytes"],original_status=r["status"],all_raw_JSON_unchanged=True,all_CRC_SHA_Git_DEFLATE_EOF=True,native_or_reference_reexecuted=False)
put(O/"INDEX.json",enc(index));put(O/"CAPTURE_MANIFEST.json",mraw)
out=dict(status="PASS_COMPLETE_ORIGINAL_ARCHIVE_READBACK",original_status=r["status"],originals=len(files),members=len(data),decoded_bytes=m["decoded_bytes"],archive=pin(zraw),parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_or_reference_reexecuted=False)
put(O/"REPORT.json",enc(out));print(json.dumps(out,sort_keys=True))
