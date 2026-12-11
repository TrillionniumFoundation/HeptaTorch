#!/usr/bin/env python3
"""Independent full recorded-file/hash readback of four completed HIA model runs."""
import hashlib,json,pathlib,stat,struct,time
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"negative-softmax1251-four-models-readback-v1"
SOURCE="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
FILES={};INPUTS={};COUNTS={"recorded_frames":0,"recorded_refusals":0,"direct_HIA_calls_without_stored_raw_pair":0}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None,size=None):
 path=pathlib.Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode)and not path.is_symlink(),"regular recorded file")
 raw=path.read_bytes();z=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(z),"stable read "+str(path))
 need(pin is None or sha(raw)==pin,"recorded complete SHA "+str(path))
 need(size is None or len(raw)==size,"recorded byte count")
 FILES[str(path)]={"bytes":len(raw),"mode":stat.S_IMODE(a.st_mode),"sha256":sha(raw)}
 return raw
def load(path,pin=None):return json.loads(read(path,pin))
def save(name,obj):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x")as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
def source_report(root,status,pin=None):
 p=load(root/"report.json",pin)
 need(p["status"]==status and p["source_sha256"]==SOURCE and p["functions"]==1251,"actual same source and status")
 need(p["native_executed"]is False and p["Torch_executed"]is False,"model-only boundary")
 mapping=p.get("complete_inputs",p.get("all_complete_inputs"))
 need(isinstance(mapping,dict)and mapping,"complete fixed inputs")
 for path,meta in mapping.items():
  if path in INPUTS:need(INPUTS[path]==meta,"shared input identity")
  INPUTS[path]=meta
  read(path,meta["sha256"],meta["bytes"])
 return p
def frames(root,case,expected_sha=None):
 p=load(case/"report.json",expected_sha)
 need(p.get("native_executed")is False,"native claim")
 COUNTS["direct_HIA_calls_without_stored_raw_pair"]+=len(p.get("direct_actual_HIA_calls",[]))
 for i,r in enumerate(p["frames"]):
  label=r["label"];need("/"not in label and "\0"not in label,"safe recorded label")
  values={}
  for suffix,key in (("request.bin","request_sha256"),("response.bin","response_sha256"),("before-owner.bin","before_owner_sha256"),("trial-owner.bin","trial_owner_sha256")):
   path=case/("%04d-%s.%s"%(i,label,suffix))
   values[suffix]=read(path,r[key])
  need(len(values["response.bin"])>=32 and struct.unpack_from("<Q",values["response.bin"],24)[0]==r["status"],"response status")
  need(r["host_commit_boundary_modeled_not_executed"]is True,"host transaction boundary")
  expected=r["before_owner_sha256"]if r["status"]else r["trial_owner_sha256"]
  need(r["committed_model_owner_sha256"]==expected,"explicit modeled commit digest")
  COUNTS["recorded_frames"]+=1;COUNTS["recorded_refusals"]+=bool(r["status"])
 return p
def one_case(root,pattern):
 matches=list(root.glob(pattern))
 need(len(matches)==1 and matches[0].is_dir(),"exact case directory "+pattern)
 return matches[0]
def main():
 started=time.monotonic();need(not O.exists(),"fresh independent readback")
 O.mkdir()
 root=B/"negative-softmax1251-main1576-model-v1"
 main=source_report(root,"PASS_COMPLETE_FIXED1576_FORWARD_HIA_MODEL_ONLY")
 need(main["cases"]==1576 and len(main["rows"])==1576 and main["successfully_compared_forwards"]==1440 and main["exact_dimension_refusals"]==136 and not main["failures"],"original main denominator")
 for i,row in enumerate(main["rows"]):
  need(row["index"]==i and row["status"]=="PASS_FORWARD_CASE","all ordered main cases")
  frames(root,one_case(root,"main-%04d-*"%i),row["report_sha256"])
  if (i+1)%256==0:print(json.dumps({"phase":"physical-main","cases":i+1}),flush=True)
 root=B/"negative-softmax1251-lifecycle150-model-v1"
 life=source_report(root,"PASS_COMPLETE_SOFTMIN40_AND110_PURE_HIA_MODEL_ONLY","2d2244a33c0839833fbea2225d85927338bf5463b5e52a035de87ef399bcf72c")
 need(life["alias_cases"]==40 and life["lifecycle_cases"]==110 and len(life["cases"])==150,"original150 denominator")
 for row in life["cases"]:
  case=root/row["case"];need(case.resolve().is_relative_to(root.resolve()),"safe lifecycle path")
  p=frames(root,case,row["report_sha256"])
  need(len(p["frames"])==row["frames"]and p["numerical_capture_checks"]==row["captures"]and p["refusals"]==row["refusals"],"complete lifecycle counters")
 root=B/"negative-softmax1251-fixed36-axis-model-v1"
 axis=source_report(root,"PASS_COMPLETE_FIXED36_AXIS_HIA_MODEL_ONLY","84cf3fb0cbccbb8c1ed171cde2840891312f25dc40ce2a3155023f2e5afcff5e")
 need(axis["cases"]==axis["strict_successes"]==axis["graph_checks"]==36 and not axis["failures"]and len(axis["rows"])==36,"original36 denominator")
 for i,row in enumerate(axis["rows"]):
  need(row["index"]==i and row["status"]=="PASS_AXIS_CASE","ordered axis cases")
  frames(root,one_case(root,"axis-%02d-*"%i),row["report_sha256"])
 negative=frames(root,root/"negative-inner-one-is-last")
 need(negative==axis["wrong_inner_one_as_last_axis_control"]and negative["differences"]and negative["whole_source_inverse"]is True,"complete original semantic negative")
 root=B/"negative-softmax1251-geometry205-model-v1"
 geom=source_report(root,"PASS_SOFTMIN_PROTOCOL_FULL_HIA_IDENTITY_MODEL_ONLY","cc3f9c678183b1140e4e45ca7ac5d6de0d0aa57524e34d249b6f3ce6f9b3b369")
 need(geom["counts"]=={"frames":205,"legacy_frames_equal":30,"mode1_frames_equal":5,"targeted_calls":15,"audit_frames":30},"original205 all counters")
 need(geom["parent_source_sha256"]=="0afbe40580cf4340b4d1f2c0740dedbc6c0db3d9d04e9262c5302737f03b1fa4","same-mathematics Neg compatibility parent")
 rows=load(root/"frames.json");need(len(rows)==205,"205 complete frame records")
 for row in rows:
  directory=pathlib.Path(row["directory"]);need(directory.resolve().is_relative_to(root.resolve()),"geometry path")
  data={}
  for ext,pin in row["files"].items():
   need(ext in ("request.bin","response.bin","before-owner.bin","after-owner.bin"),"geometry recorded kinds")
   data[ext]=read(directory/(row["label"]+"."+ext),pin["sha256"],pin["bytes"])
  need(len(data)==4 and struct.unpack_from("<Q",data["response.bin"],24)[0]==row["status"],"geometry physical response")
  COUNTS["recorded_frames"]+=1;COUNTS["recorded_refusals"]+=bool(row["status"])
 for path,meta in INPUTS.items():read(path,meta["sha256"],meta["bytes"])
 save("complete-recorded-files.json",FILES)
 save("complete-fixed-inputs.json",INPUTS)
 report={"status":"PASS_INDEPENDENT_COMPLETE_RECORDED_FOUR_MODEL_FILES_ONLY","source_sha256":SOURCE,"functions":1251,
 "main1576":{"forwards":1440,"dimension_refusals":136,"backward_matrix_qualification":False},
 "lifecycle150":{"alias_cases":40,"lifecycle_cases":110},
 "geometry205":geom["counts"],"axis36":{"cases":36,"semantic_negative":1},
 "complete_recorded_files":len(FILES),"complete_recorded_file_bytes":sum(x["bytes"]for x in FILES.values()),
 "fixed_inputs":len(INPUTS),"counts":COUNTS,"all_recorded_files_and_inputs_bytes_verified":True,
 "native_executed":False,"Torch_executed":False,"interpreter_reexecuted":False,
 "OS_allocation_or_transaction_rollback_claimed":False,"neg290870_same_source_qualification":False,
 "seconds":time.monotonic()-started,
 "complete_files_sha256":sha((O/"complete-recorded-files.json").read_bytes()),
 "complete_inputs_sha256":sha((O/"complete-fixed-inputs.json").read_bytes())}
 save("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
