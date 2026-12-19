"""Check complete numerical raw/archive dependency coverage without replaying a workload."""
import hashlib,json,stat
from pathlib import Path
R=Path("/run/heptatorch-optimizer-joint3836-workbench-v1/f64step-joint")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 rr=R/"raw-git-complete-v1/restoration";files=rr/"restored";ib=(rr/"archive-index.json").read_bytes();need(pin(ib)=={"bytes":133036,"sha256":"f536ad56baa13bf50ebde7dab3da51933ecb17f1152c39ac18c1d5e915418453"},"whole current raw index");idx=json.loads(ib)
 by_alias={r["path"]:r for r in idx["files"]};by_original={r["original_path"]:r for r in idx["files"]};need(len(by_alias)==len(by_original)==208,"complete unique original population")
 for row in idx["files"]:
  p=files/row["path"];need(pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==row["mode"],"entire raw original bytes/mode")
 math_index=json.loads((R/"math-restored-v1/archive-index.json").read_bytes())
 for row in math_index["files"]:
  need(by_alias[row["path"]]==row and (files/row["path"]).read_bytes()==(R/"math-restored-v1/restored"/row["path"]).read_bytes(),"all12 independently recovered mathematical originals exactly equal")
 N=json.loads((files/"original/native-observed-v1/native/report.json").read_bytes());P=json.loads((files/"original/strict-v1/pure/report.json").read_bytes());C=json.loads((files/"original/strict-v1/pure/comparison/report.json").read_bytes());before=(files/"original/strict-v1/pure/admission-before.json").read_bytes();after=(files/"original/strict-v1/pure/admission-after.json").read_bytes();J=json.loads(before)
 need(before==after and J==N["complete_image_admission"]and len(J["inputs"])==654,"both entire actual admissions and native binding")
 inv=json.loads((files/"custody/current-cold-physical-inputs.json").read_bytes());need(inv["original_admission_inputs"]==J["inputs"]and inv["complete_current_inputs_rechecked"]and inv["physical_identities_not_inherited"],"whole original collector inventory")
 bound={}
 for obj in(N,P,C):
  for name,want in obj["inputs"].items():
   p={k:want[k]for k in("bytes","sha256")};need(name not in bound or bound[name]==p,"same complete bound input");bound[name]=p
 for name,want in J["inputs"].items():
  p={k:want[k]for k in("bytes","sha256")};need(name not in bound or bound[name]==p,"current cold join");bound[name]=p
 need(bound==inv["all_bound_inputs"]and len(bound)==839,"all839 frozen inputs")
 mapping=json.loads((R/"cold-join-actual/complete-explicit-map.json").read_bytes());M={r["current_path"]:r for r in mapping["rows"]};need(set(M)==set(J["inputs"]),"all654 explicit joins")
 shared=json.loads((R/"shared-cold/complete-index.json").read_bytes());S={r["path"]:r for r in shared["files"]};exceptions=R/"cold-join-actual/originals-restored-v1/restored";counts={"whole_local_byte_inputs":0,"whole_shared_archive_bound_inputs":0}
 for name,want in bound.items():
  if name in by_original:
   row=by_original[name];need({k:row[k]for k in("bytes","sha256")}==want,"exact original raw input");b=(files/row["path"]).read_bytes();need(pin(b)==want,"actual raw bytes");counts["whole_local_byte_inputs"]+=1
   if name in M:need(row["physical"]==M[name]["current"]["physical"]and row["mode"]==M[name]["current"]["mode"],"same original raw/cold physical record")
  else:
   need(name in M,"all nonlocal original references explicitly covered");m=M[name];need({k:m["current"][k]for k in("bytes","sha256")}==want,"entire current bound input")
   if m["whole_bytes_and_mode_equal"]:
    s=S[m["shared_member"]];need(s==m["shared_original"]and all(s[k]==m["current"][k]for k in("bytes","sha256","mode")),"specified frozen shared member");counts["whole_shared_archive_bound_inputs"]+=1
   else:
    p=exceptions/m["preserved_member"];need(pin(p.read_bytes())==want and stat.S_IMODE(p.stat().st_mode)==m["current"]["mode"],"whole current difference preserved");counts["whole_local_byte_inputs"]+=1
 need(counts=={"whole_local_byte_inputs":213,"whole_shared_archive_bound_inputs":626},"exact coverage counts")
 for obj in(N,P,C):need(obj["cases"]==16 and obj["cycles"]==128 and obj["snapshots"]==3168 and obj["frames"]==12744,"same entire scope")
 need(P["fields"]==C["fields"]==38016 and P["difference_count"]==C["difference_count"]==0 and C["differences"]==[]and C["words"]=={"4":6928}and len(C["negative_controls"])==5,"original exact comparison report unchanged")
 report={"schema":"heptatorch.final3836.raw-and-cold-complete-closure.v1","status":"PASS_ALL208_RAW_ORIGINALS_ALL12_MATH_REPORTS_AND_ALL839_BOUND_INPUTS","raw_index":pin(ib),"raw_files":208,"raw_blobs":150,"mathematical_reports_whole_equal":12,"actual_cold_inputs":654,"all_bound_inputs":839,"coverage":counts,"canonical_bound_inputs":pin(enc(bound)),"original_current_physical_identity_records_whole_equal":True,"all_raw_original_bytes_modes_verified":True,"shared_archive_whole_bytes_checked_by_original_H_join":True,"new_local_shared_archive_execution_claimed":False,"native_executed":False,"Torch_executed":False,"physical_identities_inherited":False,"cases":16,"cycles":128,"snapshots":3168,"fields":38016,"frames":12744,"F64_words":6928,"difference_count":0,"negative_controls":C["negative_controls"],"original35_qualified":False,"full_PyTorch_rewrite_complete":False}
 (R/"raw-git-complete-v1/closure-report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
