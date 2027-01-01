"""Inventory complete immutable source/native evidence; no model or tool execution."""
import hashlib,json,os,stat
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source")
ROOT=BASE/"total-scalar-identities-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 out=ROOT/"delivery-v1";out.mkdir(parents=True,exist_ok=False);sources={}
 def add(name,p):
  assert name not in sources and not name.startswith("/")and ".."not in Path(name).parts and "\\"not in name
  assert p.is_file()and not p.is_symlink();sources[name]=p
 def tree(prefix,path):
  for p in sorted(path.rglob("*")):
   if not p.is_file()or "__pycache__"in p.parts:continue
   if p.suffix in(".zip",".zlib",".gz",".pyc"):continue
   add(prefix+"/"+p.relative_to(path).as_posix(),p)
 for n in("controls","census-process-v1","fixture-process-v1","fixture-process-v2","actual-process-v1","restore-process-v1",
          "native-capture-process-v1","layout-process-v1","proof-capture-process-v1","proof-reader-process-v1",
          "source-proof-transport-v1","native-capsule-v1"):
  tree(n,ROOT/n)
 for n in("README.md","ACTUAL_NATIVE_COMMAND_TERMINAL.json","PARENT_49CA_COMPLETE_DELIVERY.json",
          "census-v1/REPORT.json","fixtures-v1/REPORT.json","fixtures-v2/REPORT.json","actual-v1/REPORT.json",
          "actual-v1/COMPLETE_PROFILE_INVERSE.json","actual-v1/package/PROFILE.json","restore-v1/REPORT.json",
          "layout-v1/REPORT.json","proof-readback-v1/REPORT.json"):
  add(n,ROOT/n)
 for exploration in("interblock-constants-v1","dead-forward-parameters-v1","exact-block-coalescing-v1"):
  tree("explorations/"+exploration,BASE/exploration)
 for n in("RUN_75F042C4_LOCAL65_DIAGNOSTIC.py","75F042C4_NATIVE_CONTROL_INVERSE.json"):
  add("native-controls/"+n,BASE/n)
 for n in("REPORT.json","cold/build.json","builder.stdout","builder.stderr"):
  add("native-originals/"+n,BASE/"native75f042c4-total-identities-local-v1"/n)
 dependencies={
  "ORIGINAL_SOURCE_VM.py":BASE.parent/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",
  "FORWARD_TOTAL_SCALAR_CHECK.py":BASE/"c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py",
  "COMMON_TOTAL_VALUES.py":BASE/"block-total-values-v1/controls/COMMON_TOTAL_VALUES.py",
  "TOTAL_CONSTANTS_OPTIMIZER.py":BASE/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",
  "CHECK_TOTAL_CONSTANTS_RELATION.py":BASE/"af72-total-constants-v1/controls/CHECK_TOTAL_CONSTANTS_RELATION.py",
  "CHECK_COMMON_TOTAL_VALUES.py":BASE/"block-total-values-v1/controls/CHECK_COMMON_TOTAL_VALUES.py",
  "RUN_BOUNDED_SOURCE_PROCESS.py":BASE/"af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py"}
 for n,p in dependencies.items():add("fixed-dependencies/"+n,p)
 rows=[]
 for n,p in sorted(sources.items()):
  with p.open("rb")as f:
   before=fields(os.fstat(f.fileno()));assert stat.S_ISREG(before["st_mode"]);b=f.read();after=fields(os.fstat(f.fileno()))
  assert before==after==fields(p.stat());b.decode("utf-8")
  rows.append({"name":n,"original_path":str(p),"original_nine_fields":before,**pin(b)})
 manifest={"schema":"heptatorch.total-identities.complete-delivery-inventory.v1","files":rows,"files_count":len(rows),
  "complete_UTF8_bytes":sum(x["bytes"]for x in rows),"native_reexecuted":False,"all_raw_binary_bodies_carried_by_complete_transport":True}
 raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();(out/"INVENTORY.json").write_bytes(raw)
 print(json.dumps({"files":len(rows),"bytes":manifest["complete_UTF8_bytes"],"inventory":pin(raw)}))
if __name__=="__main__":main()
