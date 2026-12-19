import base64,hashlib,importlib.util,json,os,stat,sys,zlib
from pathlib import Path
os.umask(0o022)
root=Path("/tmp/HeptaTorch-F64-step16-joint3836-retain800-H-v1");root.mkdir(parents=True,exist_ok=False)
compressed=base64.b64decode(sys.stdin.buffer.read(),validate=True)
assert len(compressed)==250352 and hashlib.sha256(compressed).hexdigest()=="b1a2f86d85c746c8a26bac8e3d18f5ebcf7d2a935f47b261af3d68f02127769c"
d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==1199115 and hashlib.sha256(raw).hexdigest()=="7ee4e7a3075736511457bdf1c1af1500c443d7fdfeefaabb7dc7e5a25e87dca2"
bundle=json.loads(raw);assert bundle["schema"]=="heptatorch.f64-step16-joint3836.source-transfer.v1"and len(bundle["files"])==72
package=root/"source-package";package.mkdir();names=set()
for row in bundle["files"]:
 rel=Path(row["path"]);assert not rel.is_absolute()and ".."not in rel.parts and "\\"not in row["path"]and row["path"]not in names;names.add(row["path"])
 b=row["content"].encode();assert len(b)==row["bytes"]and hashlib.sha256(b).hexdigest()==row["sha256"]
 p=package/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b and p.stat().st_nlink==1 and stat.S_IMODE(p.stat().st_mode)==0o644
assert {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==names
lock=(package/"source-lock.json").read_bytes();assert len(lock)==12145 and hashlib.sha256(lock).hexdigest()=="fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2"
process=package/"basis-process.py";assert hashlib.sha256(process.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
s=importlib.util.spec_from_file_location("original_process",process);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
control=root/"source-control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"source_gate.py"),"--package",str(package),"--source-lock-sha256","fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2","--output",str(root/"source-actual-v1")]
receipt=P.execute(argv,control,1200,cwd=root,mirror_stderr=False)
data=(root/"source-actual-v1/report.json").read_bytes()if(root/"source-actual-v1/report.json").is_file()else None
report=dict(schema="heptatorch.f64-step16-joint3836.original-supervised-source.v1",status="PASS_ORIGINAL_F64_STEP16_CONSUMER_SOURCE72"if receipt["exit_code"]==0 else "FAIL_SOURCE",process=receipt,source_index=dict(bytes=len(lock),sha256=hashlib.sha256(lock).hexdigest()),source_report=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())if data is not None else None,compressed_source=dict(bytes=len(compressed),sha256=hashlib.sha256(compressed).hexdigest()),uncompressed_source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
assert receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
