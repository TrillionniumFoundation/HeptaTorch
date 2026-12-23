import hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");out=R/"build/shared-mul-graph20-v27-v3-raw-evidence"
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
for name in ("shared-mul-graph20-torch-v1","shared-mul-graph20-torch-supervision-v1","shared-mul-graph20-v27-v3-baseline","shared-mul-graph20-v27-v3-baseline-supervision"):
 root=R/"build"/name;assert root.is_dir();take(root,"outputs/"+name)
 for p in sorted(root.rglob("*")):take(p,"outputs/"+name+"/"+p.relative_to(root).as_posix())
package=R/"tools/current_runtime/rankn_mul_graph_r41_v1"
index=json.loads((package/"GRAPH20_NATIVE_INPUTS.json").read_bytes())
for name,expected in sorted(index["files"].items()):
 assert pin((package/name).read_bytes())==expected
 take(package/name,"formal/"+name)
take(package/"GRAPH20_NATIVE_INPUTS.json","formal/GRAPH20_NATIVE_INPUTS.json")
take(R/"build/shared-mul-graph20-actual-reference-summary.json","diagnostics/shared-mul-graph20-actual-reference-summary.json")
take(R/"build/shared-mul-graph20-v27-v3-summary.json","diagnostics/shared-mul-graph20-v27-v3-summary.json")
for p in sorted((out/"provenance").rglob("*")):take(p,"provenance/"+p.relative_to(out/"provenance").as_posix())
manifest={"schema":"heptatorch.shared-mul-graph20-v27-v3.raw-outputs-and-formal-resources.v1","entries":entries,
 "scope":"Complete independent actual Torch shared graph20 (20/20 observations) and unchanged shared observer native V27v3 baseline (16/20,life20,wire20). Four preserved failures are leaf+own-view and live-sibling leaf self multiply admission status7, ranks5/64. Full common retained node/depth2-8/left-right SavedVersion cold-warm/repeated freed-reset semantics are compared without formulas. Every file of all four selected output trees, exact frozen resource closure, all raw process/wire/native progress, original Torch reference and execution provenance included.",
 "exclusions":[],"reference_or_driver_rewritten":False,"reconstructed_cold_products_are_external_to_selected_output_trees":True}
mraw=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode();(out/"ARCHIVE-MANIFEST.json").write_bytes(mraw)
archive=out/"shared-mul-graph20-v27-v3-raw.tar.xz"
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
report={"schema":"heptatorch.shared-mul-graph20-v27-v3.raw-evidence-qualification.v1","status":"PASS_COMPLETE_BYTE_AND_MODE_READBACK","builder":pin(Path(__file__).read_bytes()),"files":files,"directories":dirs,"source_file_bytes":sum(r.get("bytes",0) for r in entries.values()),"archive":{**pin(araw),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(araw)).encode()+b"\0"+araw).hexdigest()},"manifest":pin(mraw),"all_source_bytes_and_nine_fields_unchanged":True,"all_original_members_included":True,"no_original_outputs_deleted":True}
data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(out/"REPORT.json").write_bytes(data)
print(json.dumps(report|{"report":pin(data)},sort_keys=True),flush=True)
