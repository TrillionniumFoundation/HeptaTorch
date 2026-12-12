"""Full identity refusals, inherited39 complete-HIA corruptions, and all17 legal packet families."""
from pathlib import Path
import copy,json
def check(s,c,gate):
 path=Path(s.__file__).with_name("source-contract.json");s.need(s.contract(s.sha(s.read(path)))==c,"whole actual legacy contract")
 s.verify_framework(c);bad=[]
 for key,value in(("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),
  ("reference_sha256","0"*64),("negative_plan_sha256","0"*64),("original_core_contract_sha256","0"*64),
  ("original_core_support_sha256","0"*64),("legacy_abi_source_manifest_sha256","0"*64),("functions",1346),("cases",16),
  ("native_launch_enabled",False),("qualification_transferred",True),("schema","unbound"),
  ("observer_record_shape","per-record-status"),("preserved_failed_job","missing"),
  ("rankn_legacy_refusal_status",1),("private_geometry_public_refusal_status",7),("preserved_status_failure_job","missing"),
  ("reference_index_path",["index"]),("preserved_report_failure_job","missing"),
  ("positive_geometry_wire","offset-before-shape"),("preserved_packet_failure_job","missing"),("preserved_source_model_failure_job","missing")):
  x=copy.deepcopy(c);x[key]=value;b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
  def bind(p,pin=None):
   if Path(p)==path:s.need(pin is None or pin==s.sha(b),"whole corrupted contract");return b
   return s.read(p,pin)
  try:s.contract(s.sha(b),bind)
  except(AssertionError,KeyError,ValueError):bad.append(key)
  else:raise AssertionError("accepted legacy contract corruption "+key)
 old=s.CORE.contract(s.CORE_CONTRACT_SHA)
 oldgate=s.load(s.CORE_DIR/"gate.py","rankn_legacy_original_core_gate",old["local_inputs"]["gate.py"])
 oldcontrols=s.load(s.CORE_DIR/"source_controls.py","rankn_legacy_original_core_controls",old["local_inputs"]["source_controls.py"])
 inherited=oldcontrols.check(s.CORE,old,oldgate)
 _,rows,_=s.admit(s.sha(s.read(path)));state=s.helpers();w=state["ctx"]["wire"]
 handles=dict(x=4311744513,a=4311744514,b=4311744515,y=4311744516,seed=4311744517,geometry=4395630593,other=4311744518)
 constructed=[]
 for row in rows:
  packets=gate.commands(w,row["index"],handles,row["inline"]["before"]["numel"])
  s.need(len({label for label,_ in packets})==len(packets)>0,"every independent operation label")
  for label,record in packets:
   body=w.packet([record]);s.need(len(body)>=96 and len(body)<=w.MIB,"bounded complete legacy wire packet")
   constructed.append(dict(family=row["index"],label=label,request_sha256=s.sha(body),bytes=len(body),expected_status=gate.expected_legacy_status(row["index"],label)))
 s.need(len(bad)==23 and len(rows)==17 and sum(len(r["baselines"])for r in rows)==40,"entire local source control and typed fixture census")
 schema=s.load(Path(s.__file__).with_name("report_schema.py"),"rankn_legacy_complete_report_schema",c["local_inputs"]["report_schema.py"])
 reporting=schema.check(s,c,gate,rows,w)
 packet=s.load(Path(s.__file__).with_name("packet_schema.py"),"rankn_legacy_complete_wire_schema",c["local_inputs"]["packet_schema.py"])
 packet_result=packet.check(s,c,gate,rows,w)
 return dict(status="PASS_LEGACY17_SOURCE_IDENTITIES_AND_COMPLETE_PACKET_CONSTRUCTIONS_ONLY",contract_refusals=bad,
  inherited_original_core_controls=inherited,constructed_packets=constructed,extended_fixtures=40,
  expected_legacy_refusals=gate.expected_refusals(rows,w),observer_response_controls=gate.observer_controls(w),legacy_status_controls=gate.legacy_status_controls(w),complete_reporting_schema=reporting,complete_packet_schema=packet_result,native_executed=False,semantic_rejection_executed=False)
