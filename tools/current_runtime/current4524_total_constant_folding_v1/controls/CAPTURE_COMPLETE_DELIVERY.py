"""Capture complete source-only controls, originals and exact zlib transport."""
import base64,hashlib,json,shutil,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/af72-total-constants-v1")
PARENT=Path("/workspace/library-files/heptatorch-execution-cp175/precision/final96-on-c9a-complete113-v1/package")
OUT=ROOT/"delivery-v1"
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);assert p.read_bytes()==b
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 for p in sorted((ROOT/"controls").glob("*.py")):put("controls/"+p.name,p.read_bytes())
 for p in sorted((ROOT/"controls").glob("*.json")):put("controls/"+p.name,p.read_bytes())
 for dirname in ("fixtures-v1-process","fixtures-v2-process","actual-v1-process","restore-v1-process"):
  for p in sorted((ROOT/dirname).iterdir()):
   if p.is_file():put(dirname+"/"+p.name,p.read_bytes())
 for name in ("fixtures-v2/REPORT.json","actual-v1/REPORT.json","actual-v1/COMPLETE_PROFILE_INVERSE.json","restore-v1/REPORT.json"):
  put(name,(ROOT/name).read_bytes())
 for name,p in (
  ("basis/ORIGINAL_SOURCE_VM.py",Path("/workspace/library-files/heptatorch-execution-cp175/ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")),
  ("basis/FORWARD_TOTAL_SCALAR_CHECK.py",Path("/workspace/library-files/heptatorch-execution-cp175/source/c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py")),
  ("basis/build.py",PARENT/"tools/current_runtime/build.py"),
  ("basis/AF72_PROFILE.json",PARENT/"PROFILE.json"),
  ("candidate113/PROFILE.json",ROOT/"actual-v1/package/PROFILE.json"),
  ("candidate113/source-manifest.json",ROOT/"actual-v1/package/source82/tools/current_runtime/source/manifest.json")):put(name,p.read_bytes())
 report=json.loads((ROOT/"actual-v1/REPORT.json").read_bytes())
 for label in ("actual-v1-process","restore-v1-process"):
  t=json.loads((ROOT/label/"TERMINAL.json").read_bytes())
  assert t["status"]=="PASS" and t["exit_code"]==0 and t["wait_returned"] and t["stdout_EOF"] and t["stderr_EOF"] and t["actual_resources_pass"]
  assert t["total_child_CPU_seconds"]<=60 and t["elapsed_seconds"]<=90
 z=(ROOT/"actual-v1/COMPLETE_SOURCE_RELATION.json.zlib").read_bytes()
 assert pin(z)["bytes"]==497216 and pin(z)["sha256"]=="0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"
 d=zlib.decompressobj();raw=d.decompress(z,3770656)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)["bytes"]==3770655 and pin(raw)["sha256"]=="d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787"
 parts=[]
 for i,offset in enumerate(range(0,len(z),65536)):
  block=z[offset:offset+65536]
  part={"schema":"heptatorch.exact.binary-part.v1","offset":offset,"part_bytes":len(block),
        "part_sha256":hashlib.sha256(block).hexdigest(),"base64":base64.b64encode(block).decode()}
  name="relation-transport/part-%03d.json"%i;b=enc(part);put(name,b)
  parts.append({"name":name,"offset":offset,"raw":pin(block),"carrier":pin(b)})
 transport={"schema":"heptatorch.exact.zlib-transport.v1","compressed":pin(z),"decoded":pin(raw),
            "decoded_exact_cap":3770655,"parts":parts,"strict_EOF_required":True,"single_stream_required":True,
            "whole_zlib_and_all_parts_verified_now":True}
 put("relation-transport/TRANSPORT.json",enc(transport))
 index={"schema":"heptatorch.complete113.fixed-parent-and-candidate-body-index.v1",
        "basis_profile":pin((PARENT/"PROFILE.json").read_bytes()),"candidate_profile":report["candidate_profile"],
        "rows":report["all113_files"],"exact_body_reconstruction":"complete fixed af72 parent plus full69 body relations; RESTORE_FIXED_CANDIDATE.py",
        "source_native_or_SOURCE_qualification":False,"raw_runtime_or_changed_units_direct_Git_upload_claimed":False}
 put("COMPLETE113_SOURCE_INDEX.json",enc(index))
 inventory=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file():inventory.append({"name":str(p.relative_to(OUT)),**pin(p.read_bytes())})
 summary={"schema":"heptatorch.total-scalar.source-delivery-local-capture.v1","status":"PASS",
          "files":inventory,"file_count":len(inventory),"bytes":sum(x["bytes"] for x in inventory),
          "all_captured_files_whole_readback":True,"whole_original_zlib_and_decoded_EOF":True,
          "source_only":True,"native_qualification":None,"full_SOURCE_admission":False}
 (ROOT/"DELIVERY_LOCAL_CAPTURE.json").write_bytes(enc(summary))
 print(json.dumps({"status":"PASS","file_count":len(inventory),"bytes":summary["bytes"],"capture":pin(enc(summary))}))
if __name__=="__main__":main()
