import hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");out=R/"build/mul-layout16-v26-r4-raw-evidence"
assert out.is_dir() and (out/"provenance").is_dir()
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def physical(p):return {k:str(getattr(p.lstat(),k)) for k in FIELDS}
entries={}
def take(p,name):
 s=p.lstat();assert not p.is_symlink()
 assert stat.S_ISDIR(s.st_mode) or (stat.S_ISREG(s.st_mode) and s.st_nlink==1)
 assert name not in entries and not name.startswith("/") and ".." not in Path(name).parts
 row={"path":str(p),"type":"directory" if p.is_dir() else "file","mode":stat.S_IMODE(s.st_mode),"physical":physical(p)}
 if p.is_file():row.update(pin(p.read_bytes()))
 entries[name]=row
for name in ("mul-layout16-v26-r4-candidate","mul-layout16-v26-r4-candidate-supervision","error-grad16-v26-r4-regression","selfmul-strided-seed-transition2-v26-r4","selfmul-strided-seed-transition2-v26-r4-supervision","leaf-selfmul-strided-seed-transition2-torch-v1","leaf-selfmul-strided-seed-transition2-torch-supervision-v1","leaf-selfmul-strided-seed-transition2-v26-r4","leaf-selfmul-strided-seed-transition2-v26-r4-supervision","half-bf16-packet2-torch-v1","half-bf16-packet2-torch-supervision-v1"):
 root=R/"build"/name;assert root.is_dir();take(root,"outputs/"+name)
 for p in sorted(root.rglob("*")):take(p,"outputs/"+name+"/"+p.relative_to(root).as_posix())
package=R/"tools/current_runtime/rankn_mul_layout_r41_v1"
index=json.loads((package/"NATIVE_INPUTS.json").read_bytes())
for name,expected in sorted(index["files"].items()):
 assert pin((package/name).read_bytes())==expected
 take(package/name,"formal/"+name)
take(package/"NATIVE_INPUTS.json","formal/NATIVE_INPUTS.json")
error_package=R/"tools/current_runtime/rankn_error_grad_r41_v2"
for name in("qualify_error.py","ERROR16_SOURCE_INPUTS.json","ERROR16_QUALIFIER_BINDING.json"):take(error_package/name,"error-formal/"+name)
for subdir,prefix in(("strided-seed-transition2","transition-formal"),("leaf-strided-seed-transition2","leaf-transition-formal")):
 transition=package/subdir;tindex=json.loads((transition/"TRANSITION2_NATIVE_INPUTS.json").read_bytes())
 for name,expected in sorted(tindex["files"].items()):
  assert pin((transition/name).read_bytes())==expected
  take(transition/name,prefix+"/"+name)
 take(transition/"TRANSITION2_NATIVE_INPUTS.json",prefix+"/TRANSITION2_NATIVE_INPUTS.json")
half=R/"tools/current_runtime/rankn_view_root_r41_v1/protocol_reference"
hindex=json.loads((half/"HALF_BF16_PACKET2_SOURCE_INPUTS.json").read_bytes())
for name,expected in sorted(hindex["files"].items()):
 assert pin((half/name).read_bytes())==expected
 take(half/name,"half-reference-formal/"+name)
take(half/"HALF_BF16_PACKET2_SOURCE_INPUTS.json","half-reference-formal/HALF_BF16_PACKET2_SOURCE_INPUTS.json")
take(R/"build/leaf-selfmul-strided-seed-transition2-reference-summary.json","diagnostics/leaf-selfmul-strided-seed-transition2-reference-summary.json")
take(R/"build/selfmul-strided-seed-transition2-reference-summary.json","diagnostics/selfmul-strided-seed-transition2-reference-summary.json")
for p in sorted((out/"provenance").rglob("*")):take(p,"provenance/"+p.relative_to(out/"provenance").as_posix())
manifest={"schema":"heptatorch.mul-layout16-v26-r4.raw-outputs-and-formal-resources.v1","entries":entries,
 "scope":"Complete unchanged-observer V26r4 layout16 candidate (6/16, sixteen lifetime and wire replay) and original error16 regression (16/16,32 error effects,lifetime16,wire16); separately frozen original view and leaf strided-seed transition2 each 2/2 numerical/lifetime/wire; actual Torch leaf2 and Half/BF16 packet2. Includes every file of all eleven selected complete output trees plus each frozen controller/reference closure. Half/BF16 native packet migration belongs to a separate qualification. Original negative selfmul16 and leaf16 remain unchanged and are separately preserved.",
 "exclusions":[],"reference_or_driver_rewritten":False,"reconstructed_cold_products_are_external_to_selected_output_trees":True}
mraw=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode();(out/"ARCHIVE-MANIFEST.json").write_bytes(mraw)
archive=out/"mul-layout16-v26-r4-raw.tar.xz"
with archive.open("xb") as f,lzma.LZMAFile(f,"w",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":1<<26}]) as compressed,tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
 for name,row in sorted(entries.items()):
  info=tarfile.TarInfo(name);info.mode=row["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
  if row["type"]=="directory":info.type=tarfile.DIRTYPE;tar.addfile(info)
  else:
   p=Path(row["path"]);raw=p.read_bytes();assert pin(raw)=={k:row[k] for k in ("bytes","sha256")};info.size=len(raw);tar.addfile(info,io.BytesIO(raw))
 info=tarfile.TarInfo("ARCHIVE-MANIFEST.json");info.mode=0o600;info.size=len(mraw);info.mtime=0;info.uid=info.gid=0;info.uname=info.gname="";tar.addfile(info,io.BytesIO(mraw))
archive.chmod(0o600);seen=set();files=dirs=0
with tarfile.open(archive,"r:xz") as tar:
 for member in tar:
  assert member.name not in seen;seen.add(member.name)
  if member.name=="ARCHIVE-MANIFEST.json":assert tar.extractfile(member).read()==mraw;continue
  row=entries[member.name];assert member.mode==row["mode"]
  if row["type"]=="directory":assert member.isdir();dirs+=1
  else:
   raw=tar.extractfile(member).read();assert member.isfile() and raw==Path(row["path"]).read_bytes() and pin(raw)=={k:row[k] for k in ("bytes","sha256")};files+=1
assert seen==set(entries)|{"ARCHIVE-MANIFEST.json"}
for row in entries.values():assert physical(Path(row["path"]))==row["physical"]
araw=archive.read_bytes()
report={"schema":"heptatorch.mul-layout16-v26-r4.raw-evidence-qualification.v1","status":"PASS_COMPLETE_BYTE_AND_MODE_READBACK","builder":pin(Path(__file__).read_bytes()),"files":files,"directories":dirs,"source_file_bytes":sum(r.get("bytes",0) for r in entries.values()),"archive":{**pin(araw),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(araw)).encode()+b"\0"+araw).hexdigest()},"manifest":pin(mraw),"all_source_bytes_and_nine_fields_unchanged":True,"all_original_members_included":True,"no_original_outputs_deleted":True}
data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(out/"REPORT.json").write_bytes(data)
print(json.dumps(report|{"report":pin(data)},sort_keys=True),flush=True)
