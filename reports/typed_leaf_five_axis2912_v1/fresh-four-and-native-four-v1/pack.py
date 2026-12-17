#!/usr/bin/env python3
import hashlib,importlib.util,json,zipfile
from pathlib import Path
SOURCE=Path("/dev/shm/heptatorch-fiveaxis2912-source-hosted-v1/readback-v1/selected/execution")
ROOT=Path("/dev/shm/heptatorch-fiveaxis2912-fourgate-preservation-v1")
ORIGINALS=Path("/dev/shm/heptatorch-fiveaxis2912-fourgate-v1")
NAME="HeptaTorch_FiveAxis2912_FreshReference4_AndNative4_CompleteOriginals_v1"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(p):
 with p.open("rb") as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def save(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+"\n")
builder=SOURCE/"candidate-producer/build.py"
need(pin(builder)["sha256"]=="7adb39a2ce997edb03b5afe3f212fbb477a5c6418e2db47ae816da17c42b4c6a","fixed original process capturer")
spec=importlib.util.spec_from_file_location("first2912_original_capture",builder);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
q=json.loads((ORIGINALS/"qualification.json").read_text())
need(q["status"]=="PASS_FIRST_ACTUAL2912_FRESH_FIVE_ACTIVE4_AND_COMPLETE_NATIVE_PREDICATES","original four completed")
package=SOURCE/"repository/tools/ci/package_evidence_v1.py"
archive=ROOT/(NAME+".tar.gz")
import sys
terminal=m.run([sys.executable,"-I","-S","-B",str(package),"--root",str(ORIGINALS),"--output",str(archive)],ROOT/"pack-process",900)
verification=archive.with_name(archive.name+".verification.json")
v=json.loads(verification.read_text())
need(v["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK" and v["exclusions"]==[],"full original root no exclusion")
files=[archive,archive.with_name(archive.name+".manifest.jsonl.gz"),verification]
zpath=ROOT/(NAME+".zip")
with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_STORED,allowZip64=True) as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(zpath) as z:
 need(z.namelist()==[p.name for p in files] and z.testzip() is None,"entire exact ZIP CRC")
 for p in files:
  with z.open(p.name) as f:h=hashlib.file_digest(f,"sha256").hexdigest()
  need(h==pin(p)["sha256"],"all ZIP member bytes")
report={"status":"PASS_COMPLETE_FRESH4_NATIVE4_ARCHIVE_READY_FOR_LIBRARY",
 "archive":str(zpath),**pin(zpath),"entries":v["entries"],"files":v["files"],"raw_file_bytes":v["original_bytes"],
 "native_cases":4,"backward_calls":12,"frames":168,"owner_observations":636,
 "cold_and_all17_inputs_separately_preserved_in_Library":"libfile_fde3_f-95a15c6dcda48191ab80d9c047ff2871_8da960a3c0b48191a74898256d846263",
 "original_packaging_producer":{**pin(package),"path":str(package)},"complete_actual_packaging_terminal":terminal,
 "library_created":False}
save(ROOT/"archive-ready.json",report);print(json.dumps(report,sort_keys=True))
