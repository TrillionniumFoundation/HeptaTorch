#!/usr/bin/env python3
"""All original59 controls plus43 explicit continuation/status/inverse refusals."""
import copy,json
def check(h,s,c,previous,gate):
 original=s.load(h.OLDQ/"source_controls.py","clone143_original_controls",previous["local_inputs"]["source_controls.py"])
 inherited=original.check(s,previous,gate);s.need(inherited["refusals"]==59,"all original59 controls")
 h.check_contract(c);h.inverse(s,c,s.read)
 a=json.loads(s.read(h.OLD_AUTHORITY,h.OLD_AUTHORITY_SHA))
 h.authority(s,a,h.OLD_JOB,"failed",1,h.OLD_NATIVE_BUDGET,h.OLDQ/"qualify.py")
 labels=[]
 def refuse(label,fn):
  try:fn()
  except (AssertionError,KeyError,ValueError,TypeError,IndexError):labels.append(label)
  else:raise AssertionError("corrupt continuation accepted: "+label)
 mutations={"original_contract_sha256":"0"*64,"original_job_id":"unknown","original_job_state":"succeeded","original_job_exit_code":0,
  "source_sha256":"0"*64,"functions":1305,"native_sha256":"0"*64,"build_sha256":"0"*64,"original_cases_reexecuted":True,
  "new_native_protocol_controls":9,"old_partial_protocol_frames":3,"historical_failure_must_remain_failed":False,
  "pure_replays_all_original_cases":False,"no_new_build":False,"qualification_transferred":True}
 for k,v in mutations.items():
  bad=copy.deepcopy(c);bad[k]=v;refuse("contract-"+k,lambda bad=bad:h.check_contract(bad))
 for k in c["original_counts"]:
  bad=copy.deepcopy(c);bad["original_counts"][k]+=1;refuse("original-count-"+k,lambda bad=bad:h.check_contract(bad))
 for k in c["budgets"]:
  bad=copy.deepcopy(c);bad["budgets"][k]+=1;refuse("unchanged-budget-"+k,lambda bad=bad:h.check_contract(bad))
 bad=copy.deepcopy(c);bad["public_error_convention"]["invalid_argument_status"]=1
 refuse("documented-invalid-format-status",lambda:h.check_contract(bad))
 for path,value in[(("state",),"succeeded"),(("exit_code",),0),(("job_id",),"other"),(("output_complete",),False),(("output_durable",),False),(("terminal_publication_confirmed",),False),(("timed_out",),True),(("cancelled",),True),(("log_bytes","stdout","stored"),5705),(("log_synced","stderr"),False)]:
  bad=copy.deepcopy(a);t=json.loads(bad["terminal"]["content"][0]["text"]);obj=t
  for k in path[:-1]:obj=obj[k]
  obj[path[-1]]=value;bad["terminal"]["content"][0]["text"]=json.dumps(t)
  refuse("old-actual-authority-"+"-".join(path),lambda bad=bad:h.authority(s,bad,h.OLD_JOB,"failed",1,h.OLD_NATIVE_BUDGET,h.OLDQ/"qualify.py"))
 for field,value in[("offset",1),("eof",False),("size",5705),("bytes_hex","00"),("text","fabricated")]:
  bad=copy.deepcopy(a);o=json.loads(bad["output"]["content"][0]["text"]);o["stdout"][field]=value;bad["output"]["content"][0]["text"]=json.dumps(o)
  refuse("old-actual-output-"+field,lambda bad=bad:h.authority(s,bad,h.OLD_JOB,"failed",1,h.OLD_NATIVE_BUDGET,h.OLDQ/"qualify.py"))
 bad=copy.deepcopy(a);bad["launch_arguments"]["timeout_seconds"]=10801
 refuse("expanded-original-native-budget",lambda:h.authority(s,bad,h.OLD_JOB,"failed",1,h.OLD_NATIVE_BUDGET,h.OLDQ/"qualify.py"))
 d=json.loads(s.read(h.HERE/"derivation.json",c["local_inputs"]["derivation.json"]))
 for i in range(2):
  new=s.read(h.HERE/"gate.py");e=d["edits"][i];wrong=new.replace(e["after"].encode(),e["before"].encode(),1)
  def bind(path,pin=None,wrong=wrong):
   if path==h.HERE/"gate.py":
    s.need(pin is None or s.sha(wrong)==pin,"whole corrected gate pinned");return wrong
   return s.read(path,pin)
  refuse("reintroduce-wrong-expectation-"+str(i),lambda bind=bind:h.inverse(s,c,bind))
 s.need(len(labels)==43 and len(set(labels))==43,"43 distinct continuation controls")
 return dict(status="PASS_ORIGINAL59_PLUS43_EXPLICIT_CONTINUATION_REFUSALS",inherited=inherited,continuation_refusals=43,labels=labels,
  original_gate_full_byte_inverse=True,old_failed_job_not_reclassified=True,old1190_cases_not_reexecuted=True,native_executed=False)
