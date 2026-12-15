from pathlib import Path
import base64,gzip,hashlib,io,json,stat,tarfile
ROOT=Path("/tmp/heptatorch_combined_scatter2393_v1")
OUT=Path("/tmp/heptatorch_combined_scatter2393_cold_delivery_v1/archive-v1")
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
 a=path.lstat();assert path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 raw=path.read_bytes();b=path.lstat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 assert [getattr(a,k)for k in keys]==[getattr(b,k)for k in keys] and len(raw)==a.st_size
 return raw,dict(**pin(raw),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k)for k in keys})
def save(name,value):
 if isinstance(value,dict):value=(json.dumps(value,indent=2,sort_keys=True)+"\n").encode()
 with (OUT/name).open("xb") as f:f.write(value)
 assert read(OUT/name)[0]==value
 return pin(value)
assert not OUT.exists();OUT.mkdir()
report_raw=read(ROOT/"own-cold-v1/report.json")[0];report=json.loads(report_raw)
build_raw=read(ROOT/"own-cold-v1/native/build.json")[0];build=json.loads(build_raw)
controller_raw=read(ROOT/"review/cold-process-v1/runner.json")[0];controller=json.loads(controller_raw)
assert report["status"]=="PASS_OWN_COMBINED_SCATTER2393_COLD_ONLY" and not report["result_executable_executed"] and not report["torch_executed"]
assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==2393 and build["units_planned"]==43 and len(build["processes"])==44 and not build["objects_reused"]
assert controller["exit_code"]==0 and controller["stdout_EOF"] and controller["stderr_EOF"] and controller["stderr_bytes"]==0
paths=list((ROOT/"own-cold-v1").rglob("*"))+list((ROOT/"review/cold-process-v1").rglob("*"))
paths += [ROOT/"review"/n for n in ["cold-actual-SDK.json","cold-FIRST.json","run-own-cold-v1.py","export-cold-delivery.py"]]
source_container_raw=read(Path("/tmp/heptatorch_combined_scatter2393_cold_delivery_v1/source-container.json"))[0]
assert pin(source_container_raw)==dict(bytes=229013,sha256="40dc3c3c4b27adb78c92660010a654aa11891ddafdcfff30f4fa6565f08f3390",git_blob_sha1="9d4426cde255b0e81fbd7d2db8343ab5ad16f41e")
source_container=json.loads(source_container_raw)
assert len(source_container["files"])==16
for name,row in source_container["files"].items():
 raw=read(ROOT/name)[0]
 assert raw.decode()==row["text"] and pin(raw)==row["identity"]
 if ROOT/name not in paths:paths.append(ROOT/name)
members={};raws={}
for path in sorted(paths):
 if path.is_dir():continue
 name=str(path.relative_to(ROOT));assert "fault_fixture" not in name and ".." not in Path(name).parts and name not in members
 raw,info=read(path);members[name]=info;raws[name]=raw
native=members["own-cold-v1/native/heptatorch"]
assert native["bytes"]==9064448 and native["sha256"]=="ca8949051685b9291c1ce5616ceaa5f890afb7c4ebfea286721dd41eaf3a19cb"
assert {k:native[k]for k in ("bytes","sha256","git_blob_sha1")}==report["native"]
manifest={"schema":"heptatorch.combined-scatter2393.complete-own-cold-members.v1","root":str(ROOT),"members":members,"file_count":len(members),"bytes":sum(x["bytes"]for x in members.values()),"compiler_executed":True,"linker_executed":True,"product_runtime_executed":False,"Torch_executed":False}
manifest_pin=save("complete-members.json",manifest)
tar_buffer=io.BytesIO()
with tarfile.open(fileobj=tar_buffer,mode="w",format=tarfile.PAX_FORMAT) as tf:
 for name,raw in raws.items():
  ti=tarfile.TarInfo(name);ti.size=len(raw);ti.mode=members[name]["mode"];ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname=""
  tf.addfile(ti,io.BytesIO(raw))
tar_raw=tar_buffer.getvalue();gz_raw=gzip.compress(tar_raw,compresslevel=6,mtime=0)
tar_pin=save("complete-own-cold.tar",tar_raw);gz_pin=save("complete-own-cold.tar.gz",gz_raw)
assert gzip.decompress(gz_raw)==tar_raw
with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:") as tf:
 seen=set()
 for item in tf.getmembers():
  assert item.isfile() and item.name in members and item.name not in seen
  raw=tf.extractfile(item).read();expected=members[item.name]
  assert raw==raws[item.name] and pin(raw)=={k:expected[k]for k in ("bytes","sha256","git_blob_sha1")} and item.mode==expected["mode"]
  seen.add(item.name)
 assert seen==set(members)
carriers=[]
for off in range(0,len(gz_raw),900000):
 raw=gz_raw[off:off+900000];name="cold-carrier-"+str(len(carriers)).zfill(3)+".base64"
 text=base64.b64encode(raw)+b"\n";carriers.append(dict(path=name,offset=off,decoded=pin(raw),text=save(name,text)))
assert b"".join(base64.b64decode((OUT/x["path"]).read_bytes())for x in carriers)==gz_raw
for name,prior in members.items():assert read(ROOT/name)[1]==prior
reports={n:save(n,raw)for n,raw in [("original-own-cold-report.json",report_raw),("original-build-report.json",build_raw),("original-controller-receipt.json",controller_raw)]}
meta={"schema":"heptatorch.combined-scatter2393.complete-own-cold-delivery.v1","status":report["status"],"source":report["source"],"native":report["native"],"original_reports":reports,"complete_members":manifest_pin,"member_count":len(members),"member_bytes":manifest["bytes"],"tar":tar_pin,"gzip":gz_pin,"carriers":carriers,"all_files_and_archive_members_whole_reread":True,"objects":43,"tool_processes":44,"complete_build_artifacts":135,"compiler_executed":True,"linker_executed":True,"product_runtime_executed":False,"Torch_executed":False,"binary_git_pins_computed_only":True}
result=save("delivery-manifest.json",meta)
print(json.dumps(dict(delivery=result,members=len(members),member_bytes=manifest["bytes"],tar_bytes=len(tar_raw),gzip_bytes=len(gz_raw),carriers=len(carriers),native=report["native"],status=report["status"]),sort_keys=True))
