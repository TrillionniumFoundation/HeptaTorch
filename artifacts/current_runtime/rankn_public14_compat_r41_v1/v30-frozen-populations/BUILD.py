import hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");out=R/"build/mul-layout16-v30-v1-raw-evidence"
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
for name in ["mul-layout16-v30-v1-candidate","mul-layout16-v30-v1-candidate-supervision","error-grad16-v30-v1-regression","error-grad16-v30-v1-binding-r2","shared-mul-graph20-v30-v1-candidate","shared-mul-graph20-v30-v1-candidate-supervision","distinct-operands-transition4-v30-v1-candidate","distinct-operands-transition4-v30-v1-candidate-supervision","merge-adoption2-v30-v1-candidate","merge-adoption2-v30-v1-candidate-supervision","selfmul-strided-seed-transition2-v30-v1","selfmul-strided-seed-transition2-v30-v1-supervision","leaf-selfmul-strided-seed-transition2-v30-v1","leaf-selfmul-strided-seed-transition2-v30-v1-supervision","v30-public14-frozen-layout-graph","v30-main-a996-public14-frozen-layout-graph"]:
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
graph=R/"tools/current_runtime/rankn_mul_graph_r41_v1"
gindex=json.loads((graph/"GRAPH20_NATIVE_INPUTS.json").read_bytes())
for name,expected in sorted(gindex["files"].items()):
 assert pin((graph/name).read_bytes())==expected
 take(graph/name,"graph-formal/"+name)
take(graph/"GRAPH20_NATIVE_INPUTS.json","graph-formal/GRAPH20_NATIVE_INPUTS.json")
for sub,prefix in (("strided-seed-transition2","transition-formal"),("leaf-strided-seed-transition2","leaf-transition-formal")):
 package=R/"tools/current_runtime/rankn_mul_layout_r41_v1"/sub
 raw=(package/"TRANSITION2_NATIVE_INPUTS.json").read_bytes();ix=json.loads(raw)
 for name,expected in sorted(ix["files"].items()):
  assert pin((package/name).read_bytes())==expected
  take(package/name,prefix+"/"+name)
 take(package/"TRANSITION2_NATIVE_INPUTS.json",prefix+"/TRANSITION2_NATIVE_INPUTS.json")
for sub,indexname in (("distinct-operands-transition4","DISTINCT4_NATIVE_INPUTS.json"),("merge-adoption2","ADOPTION2_NATIVE_INPUTS.json")):
 package=graph/sub
 raw=(package/indexname).read_bytes();ix=json.loads(raw)
 for name,expected in sorted(ix["files"].items()):
  assert pin((package/name).read_bytes())==expected
  take(package/name,"graph-formal/"+sub+"/"+name)
 take(package/indexname,"graph-formal/"+sub+"/"+indexname)
for name in ("distinct-operands-transition4-actual-reference-summary.json","merge-adoption2-actual-reference-summary.json"):
 take(R/"build"/name,"diagnostics/"+name)


public=R/"tools/current_runtime/rankn_public14_compat_r41_v1"
take(public,"public14-formal")
for p in sorted(public.rglob("*")):take(p,"public14-formal/"+p.relative_to(public).as_posix())
for root,prefix,count in ((R/"build/rankn-f64-complex-v19-client/heptatorch","clients/paired13",13),(R/"build/r42-public-client-integration-v2/bindings/python/heptatorch","clients/public14-historical-c904",14),(R/"build/public-main-a996-v1/bindings/python/heptatorch","clients/public14-main-a996",14)):
 assert len(list(root.iterdir()))==count
 take(root,prefix)
 for p in sorted(root.iterdir()):assert p.suffix==".py";take(p,prefix+"/"+p.name)
take(R/"build/public-main-a996-v1/GIT_SOURCE_INDEX.json","clients/public14-main-a996-GIT_SOURCE_INDEX.json")

for p in sorted((out/"provenance").rglob("*")):take(p,"provenance/"+p.relative_to(out/"provenance").as_posix())
manifest={"schema":"heptatorch.mul-layout16-v30-v1.raw-outputs-and-formal-resources.v1","entries":entries,
 "scope":"Complete same-image V30 original 62 frozen paired-client cases plus separate historical public14 and current-main-a996 public14 rebindings of unchanged layout16+graph20, 36 cases each. All complete selected 16 output/binding/supervision trees, every request/response stream and wire replay, failure-preserved original 13-module count refusals, seven original formal resource closures, both public14 qualifiers and all actual 13/14-module clients are included. The public14 populations repeat the same frozen semantics with different clients and do not represent 72 additional unique cases. Cold ELF/runtime/objects remain external to the selected outputs and are fixed by complete product pins. Original expectations and observers are unchanged.",
 "exclusions":[],"reference_or_driver_rewritten":False,"reconstructed_cold_products_are_external_to_selected_output_trees":True}
mraw=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode();(out/"ARCHIVE-MANIFEST.json").write_bytes(mraw)
archive=out/"mul-layout16-v30-v1-raw.tar.xz"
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
report={"schema":"heptatorch.mul-layout16-v30-v1.raw-evidence-qualification.v1","status":"PASS_COMPLETE_BYTE_AND_MODE_READBACK","builder":pin(Path(__file__).read_bytes()),"files":files,"directories":dirs,"source_file_bytes":sum(r.get("bytes",0) for r in entries.values()),"archive":{**pin(araw),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(araw)).encode()+b"\0"+araw).hexdigest()},"manifest":pin(mraw),"all_source_bytes_and_nine_fields_unchanged":True,"all_original_members_included":True,"no_original_outputs_deleted":True}
data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(out/"REPORT.json").write_bytes(data)
print(json.dumps(report|{"report":pin(data)},sort_keys=True),flush=True)
