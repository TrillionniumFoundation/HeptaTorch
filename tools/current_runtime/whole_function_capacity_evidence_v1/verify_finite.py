#!/usr/bin/env python3
"""Check the saved finite population and recorded clean terminals; do not rerun it."""
import argparse,hashlib,json,stat
from pathlib import Path
R="/var/tmp/HeptaTorch-scan480-partition-capacity-v1"
P="/var/tmp/HeptaTorch-capacity-public-regressions-root-v1"
IMAGE="65e2169ef1b3e5136483e584ff5aeda7cfc906a1e8f83cc7bc51e4a644bfb144"
SOURCE="35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88"
def req(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--recovery",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
 mp=json.loads((a.recovery/"restored-input-map.json").read_bytes());rows={r["original"]:r for r in mp["files"]};reads=[]
 def read(path,pin=None):
  req(path in rows,"complete archived input "+path);r=rows[path];p=Path(r["restored"]);b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
  req(len(b)==r["bytes"]and h==r["sha256"]and stat.S_IMODE(p.stat().st_mode)==r["mode"],"record bytes/mode")
  if pin:req(h==pin,"fixed record pin")
  reads.append({"original":path,"bytes":len(b),"sha256":h});return json.loads(b)
 reg=read(R+"/regressions-v1/report.json","fc399a94fb898e960d84a4b184f50d3583439057bb7f51dd7b6f8feba96002d5")
 req(reg["status"]=="PASS"and reg["total"]==reg["passed"]==322 and reg["source_sha256"]==SOURCE and reg["image"]["sha256"]==IMAGE,"original322 population")
 stages=[("unary7",7),("layout4",4),("mean41",41),("extra6",6),("regressions168",168),("owner36",36),("targeted142",60)]
 req([(s["name"],s["result"]["total"])for s in reg["stages"]]==stages,"exact seven stage population")
 for s,expected in zip(reg["stages"],stages):
  req(s["controller_exit"]==0 and s["result"]==dict(status="PASS",passed=expected[1],total=expected[1]),"original stage PASS")
  t=s["terminal"];req(t["exit_code"]==0 and t["process_stopped"]and not t["timed_out"]and t["all_inputs_unchanged"]and t["stderr"]["bytes"]==0,"original clean terminal")
  read(s["report_path"])
  for path,pin in t["inputs_after"].items():
   req(path in rows,"complete recorded process input "+path);r=rows[path];req(r["sha256"]==pin["sha256"]and r["bytes"]==pin["bytes"],"whole recorded process input")
 nested=read(R+"/nested24-v1/actual/report.json","adb6ad3f8c3796843239e58fa803e08e9fcb4c2cefb6cbceb3e56b0eaa035e9a")
 req(nested["status"]=="PASS"and nested["cases"]==nested["passed"]==nested["sessions"]==24 and nested["failures"]==[]and nested["frames"]==1626,"original nested24 population")
 req(len(nested["terminals"])==24 and all(t["clean_eof"]and t["exit_code"]==0 for t in nested["terminals"]),"nested original clean terminals")
 root=read(P+"/report.json","ea62a4e875a48d1636afc2a0bd6d31d242a9d47c93545f13b2930a62c779bcf7")
 req(root["status"]=="PASS_CAPACITY_IMAGE_FROZEN64_AND_SELECTION143"and root["cases"]==root["sessions"]==207 and root["raw_frames"]==6995 and root["image"]["sha256"]==IMAGE and root["source_sha256"]==SOURCE,"root207 population")
 req(root["comparison_counts"]=={"complex64":2304,"selection143":3460},"original root comparison counts")
 c=root["public_reports"]["complex64"];s=root["public_reports"]["selection143"]
 req(c["cases"]==c["sessions"]==64 and c["frames"]==3120 and c["status"]=="PASS_PUBLIC_COMPLEX_SCALAR_ENTRY","frozen64")
 req(s["cases"]==114 and s["controls"]==29 and s["native_sessions"]==143 and s["raw_frames"]==3875 and s["status"]=="PASS_PUBLIC_LIVE_SELECTION_ENTRY","frozen143")
 for j in(reg,nested,root):
  for k in("source33_qualified","original35_qualified","default_promoted"):req(j[k]is False,"qualification boundary")
 out={"schema":"heptatorch.capacity.saved-finite-population.v1","status":"PASS_SAVED_553_CASE_POPULATION","cases":553,"original322":322,"nested24":24,"root_complex64":64,"root_selection143":143,"root_comparison_checks":5764,"explicit_nested_and_root_frames":8621,"source_sha256":SOURCE,"image_sha256":IMAGE,"whole_archived_reports_and_recorded_inputs_checked":True,"original_numerical_assertions_executed_in_saved_runs":True,"new_numerical_assertions_or_runners_executed":False,"saved_report_readback_is_not_new_finite_qualification":True,"native_executed":False,"torch_executed":False,"source33_qualified":False,"original35_qualified":False,"strict_pair_qualified":False,"default_promoted":False,"records":reads}
 (O/"report.json").write_bytes(enc(out));print(json.dumps({k:v for k,v in out.items()if k!="records"},sort_keys=True))
if __name__=="__main__":main()
