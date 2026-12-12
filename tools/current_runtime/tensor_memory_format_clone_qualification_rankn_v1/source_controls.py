#!/usr/bin/env python3
"""Concrete corrupt completion and complete-observation controls."""
import copy,json
def original_check(s,contract,gate):
 rows=[]
 def refused(label,fn):
  try:fn()
  except (AssertionError,KeyError,TypeError,ValueError,IndexError):rows.append(label)
  else:raise AssertionError("real corrupt input accepted: "+label)
 authority=json.loads(s.read(s.BUILD/"actual-authority-raw-v1.json",s.AUTHORITY_SHA));s.validate_build_authority(authority)
 def altered(path,value,base=authority,terminal_key="status"):
  e=copy.deepcopy(base);t=json.loads(e[terminal_key]["content"][0]["text"]);p=t
  for key in path[:-1]:p=p[key]
  p[path[-1]]=value;e[terminal_key]["content"][0]["text"]=json.dumps(t);return e
 changes=[(("job_id",),"unknown"),(("state",),"running"),(("exit_code",),1),(("output_complete",),False),(("output_durable",),False),(("terminal_publication_confirmed",),False),(("cancelled",),True),(("timed_out",),True),(("log_bytes","stdout","stored"),475),(("log_synced","stdout"),False),(("log_truncated","stdout"),True),(("log_errors","stderr"),"lost")]
 for path,value in changes:
  e=altered(path,value);refused("authority-"+"-".join(path),lambda e=e:s.validate_build_authority(e))
 for field,value in [("eof",False),("offset",1),("size",475),("bytes_hex","00"),("text","invented")]:
  e=copy.deepcopy(authority);o=json.loads(e["output"]["content"][0]["text"]);o["stdout"][field]=value;e["output"]["content"][0]["text"]=json.dumps(o)
  refused("output-"+field,lambda e=e:s.validate_build_authority(e))
 view_report=json.loads(s.read(s.VIEW_REFERENCE/"report.json",s.VIEW_REFERENCE_REPORT_SHA))
 view_authority=json.loads(s.read(s.VIEW_REFERENCE/"actual-terminal-and-output.json",s.VIEW_REFERENCE_AUTHORITY_SHA))
 s.validate_view_authority(view_authority,view_report)
 for path,value in changes:
  e=altered(path,value,view_authority,"terminal");refused("view-authority-"+"-".join(path),lambda e=e:s.validate_view_authority(e,view_report))
 for field,value in [("eof",False),("offset",1),("size",2449),("bytes_hex","00"),("text","invented")]:
  e=copy.deepcopy(view_authority);o=json.loads(e["output"]["content"][0]["text"]);o["stdout"][field]=value;e["output"]["content"][0]["text"]=json.dumps(o)
  refused("view-output-"+field,lambda e=e:s.validate_view_authority(e,view_report))
 refused("known-typed-detach-native-hold",lambda:s.require_native_launch(dict(contract,native_launch_enabled=False)))
 refs=[json.loads(x)for x in s.read(s.VIEW_REFERENCE/"observations.jsonl",s.VIEW_REFERENCE_SHA).splitlines()]
 expected=next(r["output"]for r in refs if r["status"]=="SUCCESS"and len(r["output"]["shape"])==4 and r["output"]["numel"]>0)
 gate.exact(copy.deepcopy(expected),expected,"positive")
 for key in expected:
  changed=copy.deepcopy(expected);v=changed[key]
  if type(v)is bool:changed[key]=not v
  elif type(v)is int:changed[key]=v+1
  elif isinstance(v,list):changed[key]=v+[1]
  elif isinstance(v,str):changed[key]="changed:"+v
  elif v is None:changed[key]="invented"
  else:raise AssertionError("unknown field")
  refused("snapshot-"+key,lambda changed=changed:gate.exact(changed,expected,"corrupted observation"))
 for key in ("physical_hex","logical_hex","strides","version"):
  changed=copy.deepcopy(expected);del changed[key];refused("missing-"+key,lambda changed=changed:gate.exact(changed,expected,"missing"))
 changed=copy.deepcopy(expected);changed["invented"]=0;refused("unknown-field",lambda:gate.exact(changed,expected,"unknown"))
 for word in ("2301c07f","5604c0ff","0100807f","00000080"):
  left=dict(expected,logical_hex=word);right=dict(left,logical_hex=(int(word,16)^1).to_bytes(4,"big").hex())
  refused("raw-bit-"+word,lambda left=left,right=right:gate.exact(left,right,"one-bit mismatch"))
 s.need(len(rows)==34+len(expected)+5+4+1 and len(set(rows))==len(rows),"all distinct concrete controls")
 return dict(status="PASS_COMPLETION_AND_EXACT_COMPARISON_REFUSALS",refusals=len(rows),labels=rows,original_reference_sha256=s.REFERENCE_SHA,view_reference_sha256=s.VIEW_REFERENCE_SHA,whole_original_physical_reader_inverse=True,numerical_predicate_weakening=False,native_executed=False)

def check(s,contract,gate):
 result=original_check(s,contract,gate)
 proof=json.loads(s.read(s.BUILD/"complete-source-admission.json",s.COLD_PROOF_SHA))
 prior=json.loads(s.read(s.B/"is-set-to1317-draft-v1/native-build-v1/complete-source-admission.json","3dae92c68fbcb671370325a7a2e2d240b06dc86380a4d389b7c7dc3af7ea30d2"))
 s.validate_extension_proof(proof,prior);labels=[]
 changes=[("source_sha256","0"*64),("source_contract_sha256","0"*64),("functions",1313),("previous_source_sha256","0"*64),("previous_functions",1312),("changed_previous_functions",[]),("added_previous_functions",[]),("whole_previous_parent_byte_inverse",False),("all1312_other_previous_functions_unchanged",False),("native_qualification_transferred",True),("added",[])]
 for key,value in changes:
  changed=copy.deepcopy(proof);changed[key]=value
  try:s.validate_extension_proof(changed,prior)
  except(AssertionError,KeyError,TypeError,ValueError):labels.append(key)
  else:raise AssertionError("corrupt extension proof accepted: "+key)
 changed=copy.deepcopy(proof);changed["undeclared"]=True
 try:s.validate_extension_proof(changed,prior)
 except(AssertionError,KeyError,TypeError,ValueError):labels.append("undeclared")
 else:raise AssertionError("unknown proof field accepted")
 s.need(len(labels)==12 and len(set(labels))==12,"all exact new extension proof refusals")
 old=s.previous_support()
 oldc=old.contract("5b77f7b8b973c9da140703eaa7998801f5f2631fd1ae54f5a24b58104a2ab60a")
 original=s.load(old.HERE/"source_controls.py","clone143_rankn_whole_previous_controls",oldc["local_inputs"]["source_controls.py"])
 inherited=original.check(old,oldc,gate)
 exact=[]
 for key,value in [("all1308_other_previous_functions_unchanged",False),("all_new_complete_bodies_pinned",False),("complete_source_input_count",92),("rankn_autograd_qualified",True),("full_rewrite_complete",True),("functions",1347.0),("native_executed",0),("whole_typed_parent_byte_inverse",1)]:
  changed=copy.deepcopy(proof);changed[key]=value
  try:s.validate_extension_proof(changed,prior)
  except(AssertionError,KeyError,TypeError,ValueError):exact.append(key)
  else:raise AssertionError("rankN exact identity/schema corruption accepted: "+key)
 for key in ("added_previous_functions","complete_source_input_count","native_executed"):
  changed=copy.deepcopy(proof);del changed[key]
  try:s.validate_extension_proof(changed,prior)
  except(AssertionError,KeyError,TypeError,ValueError):exact.append("missing-"+key)
  else:raise AssertionError("missing actual rankN proof field accepted: "+key)
 changed=copy.deepcopy(prior);changed["native_qualification_transferred"]=0
 try:s.validate_extension_proof(proof,changed)
 except(AssertionError,KeyError,TypeError,ValueError):exact.append("previous-bool-type")
 else:raise AssertionError("wrong previous proof scalar type accepted")
 s.need(len(exact)==12 and len(set(exact))==12,"all additional actual rankN scope/type/schema refusals")
 return dict(result,is_set_to_extension_refusals=12,is_set_to_extension_labels=labels,whole_previous1313_proof_inverse=True,
  inherited_complete1317_controls=inherited,rankn_scope_refusals=12,rankn_scope_labels=exact,whole_previous1317_proof_inverse=True)
