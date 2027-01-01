from pathlib import Path
import json,hashlib,os
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/block-coalescing-on3d4d-v1")
sources={}
def add(name,path):
 assert name not in sources and path.is_file();sources[name]=path
for n in ("README.md","RAW_ORIGINAL_PROCESS_TOOL_RECORDS.json","RAW_CAPTURE_AND_LAYOUT_TOOL_RECORDS.json"):add(n,ROOT/n)
for q in sorted((ROOT/"controls").iterdir()):
 if q.is_file():add("controls/"+q.name,q)
for folder in ("census-process-v1","fixture-process-v1","actual-process-v1","restore-process-v1",
 "source-capture-process-v1","transport-reader-process-v1","native-capture-process-v1","layout-process-v1"):
 for q in sorted((ROOT/folder).rglob("*")):
  if q.is_file():add(folder+"/"+str(q.relative_to(ROOT/folder)),q)
for n in ("census-v1/REPORT.json","fixtures-v1/REPORT.json","fixtures-v1/COMPLETE_CONTROLS_PROOF.json",
 "actual-v1/REPORT.json","actual-v1/COMPLETE_PROFILE_INVERSE.json","actual-v1/package/PROFILE.json",
 "restore-v1/REPORT.json","transport-inverse-v1/REPORT.json","layout-v1/REPORT.json"):
 add(n,ROOT/n)
for folder in ("fixed-source-transport-v1","native-capsule-v1"):
 for q in sorted((ROOT/folder).rglob("*.json")):add(folder+"/"+str(q.relative_to(ROOT/folder)),q)
native=ROOT.parent/"nativefdee6a3e-exact-blocks-local-v1"
for n in ("REPORT.json","cold/build.json","PRE_BUILD_INPUT_BINDING.json","builder.stdout","builder.stderr"):add("native-original/"+n,native/n)
add("controls/RUN_FDEE6A3E_LOCAL65_DIAGNOSTIC.py",ROOT.parent/"RUN_FDEE6A3E_LOCAL65_DIAGNOSTIC.py")
for n,path in {
 "EXACT_BLOCK_COALESCING.py":ROOT.parent/"exact-block-coalescing-v1/controls/EXACT_BLOCK_COALESCING.py",
 "CHECK_BLOCK_BISIMULATION.py":ROOT.parent/"exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py",
 "ORIGINAL_SOURCE_VM.py":ROOT.parent.parent/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",
 "TOTAL_CONSTANTS_OPTIMIZER.py":ROOT.parent/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",
 "RUN_BOUNDED_SOURCE_PROCESS.py":ROOT.parent/"af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py"
}.items():add("basis/"+n,path)
rows=[]
for name,p in sorted(sources.items()):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
 assert fields(a)==fields(z)==fields(p.stat());b.decode()
 rows.append({"name":name,"original_path":str(p),"original_nine_fields":fields(a),"bytes":len(b),
  "sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()})
report={"schema":"heptatorch.complete-fdee-source-native-delivery-inventory.v1","files":rows,"files_count":len(rows),"total_bytes":sum(r["bytes"]for r in rows)}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with(ROOT/"DELIVERY_INVENTORY.json").open("xb")as f:f.write(raw)
print(json.dumps({"body":raw.decode()}))
