"""Recover the published entry components into an independent local package."""
import base64,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-entry-profile-integration-v1")
PACKET=Path("/tmp/heptatorch-root-v46-preparation-packet-v2.json")
ORIGINAL=Path("/workspace/scratch/c10d27f434b9/final3485-entry-profile-bridge-c10d-v1/repository")
PACKAGE=Path("tools/current_runtime/f64_factory3485_entry_profile_v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
sha=lambda b:hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p,expected=None):
 a=p.lstat();assert p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in FIELDS)
 if expected:assert len(b)==expected["bytes"] and sha(b)==expected["sha256"]
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(z.st_mode),physical={k:getattr(z,k) for k in FIELDS})
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode);assert read(p)[0]==b
def main():
 assert not ROOT.exists();ROOT.mkdir(mode=0o755)
 raw,packet_record=read(PACKET);packet=json.loads(raw)
 recovery_raw=packet["recovery_report_text"].encode()
 assert sha(recovery_raw)=="09b81f1835dd562e8208a25f8b773b1e474858e351131856fc89ba5f4446c348"
 recovery=json.loads(recovery_raw);records=recovery["records"]
 write(ROOT/"executed-preparation.py",Path(__file__).read_bytes())
 write(ROOT/"original-input-packet.json",raw)
 write(ROOT/"original-desktop-recovery-report.json",recovery_raw)
 originals={};outputs={}
 for relative in sorted(records):
  if not relative.startswith("repository/"+PACKAGE.as_posix()+"/"):continue
  rel=Path(relative).relative_to("repository");target=ROOT/relative
  source=ORIGINAL/rel
  cached=[x for x in packet["source"]["files"] if x["path"].endswith("/"+rel.name)]
  if source.exists():
   b,record=read(source,records[relative]);originals[str(source)]=record
  else:
   assert rel.name in ("runtime_binding.py","basis-prior-helper_controls.py") and len(cached)==1
   b=cached[0]["text"].encode();assert len(b)==records[relative]["bytes"] and sha(b)==records[relative]["sha256"]
  write(target,b,records[relative]["mode"]);outputs[relative]=read(target)[1]
 assert len(outputs)==13
 for row in packet["prior"]:
  assert row["offset"]==0 and row["eof"] and row["next_offset"]==row["size"]
  b=base64.b64decode(row["data_base64"],validate=True)
  assert len(b)==row["size"] and sha(b)==row["chunk_sha256"]
  prefix="/tmp/heptatorch-entry-profile-desktop-c10d-v1/"
  assert row["path"].startswith(prefix)
  relative=row["path"][len(prefix):];expected=records[relative]
  assert len(b)==expected["bytes"] and sha(b)==expected["sha256"]
  target=ROOT/relative;write(target,b,expected["mode"]);outputs[relative]=read(target)[1]
 old=Path("/tmp/heptatorch-final3485-entry-cold-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_entry_cold_v1/basis-ordered-cold/inputs.json")
 b,record=read(old,records["prior-helper/previous-ordered/inputs.json"]);originals[str(old)]=record
 write(ROOT/"prior-helper/previous-ordered/inputs.json",b,record["mode"])
 generator=packet["generator"].encode()
 assert len(generator)==10093 and sha(generator)=="82e2045bf08103c4a73a3a6966e6cc74952813c5c40ca67440366d9cb651e509"
 write(ROOT/"derive-entry-profile.py",generator)
 driver=Path("/tmp/heptatorch-entry-profile-driver-v1.py")
 b,record=read(driver);originals[str(driver)]=record;write(ROOT/"execute-profile-controls.py",b)
 for path,record in originals.items():assert read(Path(path))[1]==record
 assert read(PACKET)[1]==packet_record
 report=dict(status="PASS_COMPLETE_LOCAL_PROFILE_INPUT_RECOVERY_ONLY",source_commit=recovery["source_commit"],
  recovered_profile_files=13,prior_controls_inputs=4,originals=originals,outputs=outputs,
  original_input_packet=packet_record,all_originals_unchanged=True,
  generator_executed=False,helper_controls_executed=False,native_executed=False,Torch_executed=False)
 write(ROOT/"preparation-report.json",encoded(report))
 print(json.dumps(dict(status=report["status"],root=str(ROOT),profile_files=13),sort_keys=True))
if __name__=="__main__":main()
