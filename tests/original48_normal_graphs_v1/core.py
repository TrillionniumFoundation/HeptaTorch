#!/usr/bin/env python3
"""Normal original48 graph/alias/gradient observations with complete unmodified physical primitives."""
import gzip,hashlib,importlib.util,itertools,json,math,os,shutil,struct,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAMES=("value","alias","leaf","subject","seed")
DTYPE={0:"torch.float32",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}
WIDTH={0:4,4:8,5:2,6:2}
RAW=dict(bytes=129336,sha256="2e627d2e54b8ce77a19ef480c0ea0fbacf7f6e30fac82c3637ffa5f79032fa12")
REF_REPORT=dict(bytes=47031,sha256="06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214")
BASIS_SHA="c6bccc2e5450d9d69d31ed258c620cc2e8b14980ad89dcb7a2f7329685dd63bd"
MODEL_SHA="7cfed00195d0a120f6276dd6bb759e6047956172c6e28738a91d96125caa85d7"
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"ordinary single-link complete input")
 with p.open("rb") as f:d=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return dict(bytes=b.st_size,sha256=d)
def dump(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def modules(project):
 need(pin(HERE/"basis-original12.py")["sha256"]==BASIS_SHA and pin(HERE/"basis-model.py")["sha256"]==MODEL_SHA,"entire original physical observer and independent model")
 basis=load(HERE/"basis-original12.py","normal48_basis")
 model=load(HERE/"basis-model.py","normal48_model")
 common=load(Path(project)/"tests/rankn_inplace_not_v1/common.py","normal48_common")
 need(pin(Path(project)/"tests/rankn_inplace_not_v1/common.py")["sha256"]==basis.PINS["tests/rankn_inplace_not_v1/common.py"],"whole original helper binding")
 deps=common.helpers();base=load(Path(project)/"tests/rankn_tensor/observer.py","normal48_original_memory")
 return dict(basis=basis,model=model,common=common,base=base,**deps)
def reference(raw,report,model):
 need(pin(raw)==RAW and pin(report)==REF_REPORT,"exact original actual48 reference files")
 declared=model.parse(Path(report).read_bytes())
 need(declared["cases"]==48 and declared["outputs"]["observations.jsonl.gz"]==RAW,"original actual report binds complete gzip")
 with gzip.open(raw,"rb") as f:
  data=f.read();need(f.read(1)==b"","whole actual48 gzip EOF")
 lines=data.splitlines();need(len(lines)==48 and data.endswith(b"\n"),"all exact original lines")
 rows=[model.parse(x) for x in lines];checks=[model.check_row(row,case) for row,case in zip(rows,model.recipes(),strict=True)]
 need(len(checks)==48,"whole original reference independently checked")
 return rows,checks
def observed(m,state,token):
 out=m["basis"].observed_tensor(m["base"],state,token)
 d=out["descriptor"];r=out["tensor_row"]
 need(len(d)==84 and len(r)==8 and d[40]>0 and r[7]<=3,"entire descriptor incarnation and retained flag range")
 out["identity"]=dict(tensor=(out["descriptor_index"],d[40]),storage=d[27],version=d[28],byte_offset=d[29])
 out["properties"]=dict(is_leaf=not out["graph_present"],requires_grad=bool(d[4]),retains_grad=bool(r[7]&1))
 out["native_graph_opcode"]=d[5]
 return out
def relation(x,y):
 return dict(same_tensor=x["tensor"]==y["tensor"],same_storage=x["storage"]==y["storage"],
             same_data=(x["storage"],x["byte_offset"])==(y["storage"],y["byte_offset"]))
def expected_relation(x,y):
 return dict(same_tensor=x["tensor_impl"]==y["tensor_impl"],same_storage=x["storage_impl"]==y["storage_impl"],same_data=x["data_pointer"]==y["data_pointer"])
class CaseBlocked(Exception):pass
class Recorder:
 def __init__(self,m,session,cas):
  self.m=m;self.session=session;self.cas=cas;self.events=[];self.frames=[];self.gaps=[];self.states=[];self.held=[]
 def owner(self,label):
  s=self.session.owner()
  self.events.append(dict(label=label,owner_sha256=self.cas.put(s["bytes"]),pointer=s["pointer"],length=s["length"],live=s["live"],frame=self.session.frames))
  return s
 def call(self,label,commands):
  before=self.owner(label+"-before");request=self.m["wire"].packet(commands);response=self.session.exchange(request)
  status,records=self.m["wire"].parse(response);after=self.owner(label+"-after")
  if status:need(not records and before==after,"every real refusal preserves the complete committed Owner")
  else:need(len(records)==len(commands) and [r["opcode"] for r in records]==[c[0] for c in commands],"all complete successful records")
  self.frames.append(dict(label=label,frame=self.session.frames,status=status,request_hex=request.hex(),response_hex=response.hex(),request_sha256=hashlib.sha256(request).hexdigest(),response_sha256=hashlib.sha256(response).hexdigest(),before_owner_sha256=hashlib.sha256(before["bytes"]).hexdigest(),after_owner_sha256=hashlib.sha256(after["bytes"]).hexdigest(),complete_refusal_rollback=before==after if status else None,response_records=[dict(r,payload=r["payload"].hex()) for r in records]))
  return status,records,before,after
 def gap(self,label,**fields):self.gaps.append(dict(stage=label,**fields))
 def add(self,token):
  need(type(token)is int and token>0 and token not in self.held,"fresh independently held public Tensor")
  self.held.append(token);return token
 def required(self,label,command):
  status,records,_,after=self.call(label,[command])
  if status:self.gap(label,actual_status=status,reference_status="success");raise CaseBlocked(label)
  return records[0],after
 def release(self,label,token):
  status,records,_,_=self.call(label,[(41,token)])
  if status:self.gap(label,actual_status=status)
  elif token in self.held:self.held.remove(token)
  return status
 def check(self,label,obs,wanted,properties=None):
  comparison=self.m["basis"].comparison(obs,wanted)
  if not comparison["all_ten_snapshot_fields_match"]:self.gap(label,comparison=comparison)
  expect_graph=wanted["grad_fn"] is not None
  if obs["graph_present"]!=expect_graph:self.gap(label+"-graph",actual=obs["graph_present"],expected=expect_graph,native_graph_opcode=obs["native_graph_opcode"])
  if properties is not None:
   want={k:properties[k] for k in ("is_leaf","requires_grad","retains_grad")}
   if obs["properties"]!=want:self.gap(label+"-properties",actual=obs["properties"],expected=want)
  return comparison
 def gradient(self,label,target,wanted):
  status,records,_,state=self.call(label+"-get",[(91,target)])
  if status:self.gap(label+"-get",actual_status=status);return None
  token=records[0]["value"]
  if bool(token)!=(wanted is not None):self.gap(label+"-presence",actual=bool(token),expected=wanted is not None)
  if not token:return None
  obs=observed(self.m,state,token)
  if wanted is not None:self.check(label,obs,wanted["snapshot"],dict(is_leaf=True,requires_grad=False,retains_grad=False))
  self.release(label+"-drop-public-getter",token)
  return obs
 def state(self,label,tokens,wanted,initial_ids):
  raw=self.owner(label+"-state")
  result={name:observed(self.m,raw,tokens[name]) for name in NAMES}
  for name in NAMES:
   self.check(label+"-"+name,result[name],wanted[name],wanted[name+"_properties"])
   ident=result[name]["identity"]
   if initial_ids is not None and ident!=initial_ids[name]:self.gap(label+"-"+name+"-identity",actual=ident,expected=initial_ids[name])
  for i,left in enumerate(NAMES):
   for right in NAMES[i+1:]:
    got=relation(result[left]["identity"],result[right]["identity"]);expected=expected_relation(wanted[left+"_identity"],wanted[right+"_identity"])
    if got!=expected:self.gap(label+"-identity-relation",left=left,right=right,actual=got,expected=expected)
    if expected["same_storage"] and result[left]["identity"]["version"]!=result[right]["identity"]["version"]:self.gap(label+"-shared-Version",left=left,right=right)
  gradients={}
  for name in ("leaf","subject"):
   if name=="subject" and tokens["subject"]==tokens["leaf"]:
    gradients[name]=gradients["leaf"]
    if wanted["subject_gradient"]!=wanted["leaf_gradient"]:self.gap(label+"-same-subject-reference-binding")
   else:gradients[name]=self.gradient(label+"-"+name+"-gradient",tokens[name],wanted[name+"_gradient"])
  for name,g in gradients.items():
   if g:
    for other in NAMES:
     rel=relation(g["identity"],result[other]["identity"])
     if rel["same_tensor"] or rel["same_storage"] or rel["same_data"]:self.gap(label+"-gradient-independent-input",gradient=name,input=other,relation=rel)
  if tokens["subject"]!=tokens["leaf"] and all(gradients.values()):
   rel=relation(gradients["leaf"]["identity"],gradients["subject"]["identity"])
   if rel["same_tensor"] or rel["same_storage"] or rel["same_data"]:self.gap(label+"-leaf-retained-independent",relation=rel)
  entry=dict(label=label,tensors=result,gradients=gradients)
  self.states.append(entry);return entry
def execute_case(m,session,cas,row):
 r=Recorder(m,session,cas);recipe=row["original_recipe"];dtype=recipe["dtype"];mode=recipe["mode"];tokens={};graphs={};graph_events=[];mutations=[];backwards=[];initial_ids=None;exception=None;blocked=None
 try:
  record,_=r.required("literal-root",m["basis"].create(m["wire"],dtype,recipe["shape"],recipe["strides"],recipe["offset"],bytes.fromhex(recipe["physical_hex"])))
  leaf=r.add(record["value"])
  r.required("enable-existing-leaf",(202,1,1,leaf,0,0,0,0))
  value=leaf
  if mode=="nonleaf-neg":
   record,_=r.required("nonleaf-neg",(3,6,leaf,0,0,0,0,0));value=r.add(record["value"])
  elif mode=="detached-leaf":
   record,_=r.required("detached-value",(19,leaf));value=r.add(record["value"])
  record,_=r.required("detached-alias",(19,value));alias=r.add(record["value"])
  subject=leaf if mode=="detached-leaf" else value
  if mode=="nonleaf-neg":
   record,_=r.required("retain-subject",(93,subject))
   if record["value"]!=1:r.gap("retain-subject-return",actual=record["value"],expected=1)
   record,_=r.required("query-retained-subject",(94,subject))
   if record["value"]!=1:r.gap("retained-subject-query",actual=record["value"],expected=1)
  seed_snap=row["initial"]["seed"]
  record,_=r.required("literal-seed",m["basis"].create(m["wire"],dtype,seed_snap["shape"],seed_snap["strides"],seed_snap["offset"],bytes.fromhex(seed_snap["physical_hex"])))
  seed=r.add(record["value"]);tokens=dict(value=value,alias=alias,leaf=leaf,subject=subject,seed=seed)
  initial=r.state("initial",tokens,row["initial"],None);initial_ids={n:initial["tensors"][n]["identity"] for n in NAMES}
  for phase,coefficient in (("before",3),("after-first",5),("after-second",7)):
   for operation in ("constant","saved"):
    label=phase+"-"+operation;wanted=next(x for x in row["graph_events"] if x["label"]==label)
    before=r.state(label+"-before",tokens,wanted["before"],initial_ids)
    if operation=="constant":
     raw=bytes.fromhex(m["model"].word(dtype,coefficient))
     record,_=r.required(label+"-typed-constant",m["basis"].create(m["wire"],dtype,[],[],0,raw))
     constant=r.add(record["value"]);command=(2,3,subject,constant,0,0,0,0)
    else:command=(3,16,subject,0,0,0,0,0)
    status,records,_,after=r.call(label+"-graph",[command]);event=dict(label=label,status=status)
    if status:r.gap(label,actual_status=status,reference_status="success")
    else:
     token=r.add(records[0]["value"]);graphs[label]=token;obs=observed(m,after,token)
     r.check(label,obs,wanted["target"],wanted["target_properties"]);event["target"]=obs
     for name,old in before["tensors"].items():
      rel=relation(obs["identity"],old["identity"])
      if rel["same_tensor"] or rel["same_storage"] or rel["same_data"]:r.gap(label+"-independent-target",other=name,relation=rel)
     for older in graph_events:
      if "target" in older:
       rel=relation(obs["identity"],older["target"]["identity"])
       if rel["same_tensor"] or rel["same_storage"] or rel["same_data"]:r.gap(label+"-independent-live-graph",other=older["label"],relation=rel)
    r.state(label+"-after",tokens,wanted["after"],initial_ids);graph_events.append(event)
   if phase!="after-second":
    wanted=row["mutations"][0 if phase=="before" else 1];label=phase+"-logical_not_"
    r.state(label+"-before",tokens,wanted["before"],initial_ids)
    status,records,before,after=r.call(label,[(60028,1,1,value,0,0,0,0)])
    item=dict(label=label,status=status,reference_grad_enabled_during_call=wanted["grad_enabled_during_call"],native_global_grad_mode_request_present=False)
    if status:r.gap(label,actual_status=status,reference_status="success")
    else:
     need(records==[dict(opcode=60028,value=value,payload=b"")],"exact same canonical public inplace result")
     memory=m["base"].Memory(before["bytes"]);node=memory.node(memory.row(1,value)[6]);storage=memory.row(2,node[27]);projected=bytearray(before["bytes"]);physical=bytes.fromhex(wanted["after"]["value"]["physical_hex"]);start=memory.start+storage[2]
     need(len(physical)==storage[3] and before["length"]==after["length"],"same whole Storage and Owner extent")
     projected[start:start+storage[3]]=physical;at=m["base"].BASE+128+((3-1)*memory.slots+(node[28]&0xffffff)-1)*64+16
     struct.pack_into("<Q",projected,at,wanted["after"]["value"]["version"])
     need(bytes(projected)==after["bytes"],"all other complete Owner bytes unchanged except exact physical Storage and one Version word")
     item["complete_exact_Owner_mutation_delta"]=True;r.check(label+"-result",observed(m,after,value),wanted["result"],wanted["after"]["value_properties"])
    r.state(label+"-after",tokens,wanted["after"],initial_ids);mutations.append(item)
  previous=None
  for wanted in row["backwards"]:
   label=wanted["label"]
   if label!="direct-subject-accumulate":
    for name,target in (("leaf",leaf),("subject",subject)):
     if name=="subject" and subject==leaf:continue
     status,records,_,_=r.call(label+"-clear-"+name,[(92,target,0)])
     if status:r.gap(label+"-clear-"+name,actual_status=status)
     elif records[0]["value"]!=1:r.gap(label+"-clear-return-"+name,actual=records[0]["value"],expected=1)
   before_state=r.state(label+"-before",tokens,wanted["before"],initial_ids)
   target=subject if label.startswith("direct-subject") else graphs.get(label)
   if target is None:
    backwards.append(dict(label=label,status="BLOCKED_BY_UNAVAILABLE_GRAPH"));r.state(label+"-after-blocked",tokens,wanted["after"],initial_ids);continue
   target_before=observed(m,r.owner(label+"-target-before"),target);r.check(label+"-target-before",target_before,wanted["target_before"])
   status,records,_,_=r.call(label+"-backward",[(57,target,seed,1)])
   event=dict(label=label,actual_status=status,reference_status=wanted["status"],native_error_classification_complete=False)
   if (status==0)!=(wanted["status"]=="success"):r.gap(label+"-backward",actual_status=status,reference_status=wanted["status"])
   if status==0 and records[0]["value"]!=1:r.gap(label+"-backward-return",actual=records[0]["value"],expected=1)
   target_after=observed(m,r.owner(label+"-target-after"),target);r.check(label+"-target-after",target_after,wanted["target_after"])
   if target_after["identity"]!=target_before["identity"]:r.gap(label+"-target-identity",actual=target_after["identity"],expected=target_before["identity"])
   after_state=r.state(label+"-after",tokens,wanted["after"],initial_ids)
   if label=="direct-subject-accumulate":
    old=before_state["gradients"];new=after_state["gradients"]
    if old["leaf"] and new["leaf"] and old["leaf"]["identity"]!=new["leaf"]["identity"]:r.gap(label+"-leaf-accumulator-identity",actual=new["leaf"]["identity"],expected=old["leaf"]["identity"])
    if subject!=leaf and old["subject"] and new["subject"]:
     rel=relation(old["subject"]["identity"],new["subject"]["identity"])
     if rel["same_tensor"] or rel["same_storage"] or rel["same_data"]:r.gap(label+"-retained-replacement",relation=rel)
   event["target_before"]=target_before;event["target_after"]=target_after;backwards.append(event);previous=after_state
  r.state("final",tokens,row["final"],initial_ids)
  alias_before=observed(m,r.owner("alias-before-parent-release"),alias);r.check("alias-before-parent-release",alias_before,row["alias_before_parent_release"])
  for token in list(reversed(r.held)):
   if token!=alias:r.release("release-parent-"+str(token),token)
  alias_after=observed(m,r.owner("alias-after-parent-release"),alias);r.check("alias-after-parent-release",alias_after,row["alias_after_parent_release"])
  if alias_before["identity"]!=alias_after["identity"]:r.gap("alias-identity-after-parent-release")
  r.release("release-final-alias",alias)
 except CaseBlocked as e:blocked=str(e)
 except BaseException:exception=traceback.format_exc()
 finally:
  for token in list(reversed(r.held)):
   try:r.release("cleanup-"+str(token),token)
   except BaseException:
    exception=(exception or "")+traceback.format_exc();break
  audit=None;final=None;finish_error=None
  try:
   status,records,_,_=r.call("whole-Owner-self-audit",[(53,)])
   audit=dict(status=status,value=records[0]["value"] if records else None)
   if status or audit["value"]!=1:r.gap("whole-Owner-self-audit",**audit)
   final=r.owner("final-complete-owner")
   if final["bytes"]:
    mem=m["base"].Memory(final["bytes"]);live=mem.live_tensor_count()
    if live:r.gap("final-live-Tensor-population",actual=live,expected=0)
  except BaseException:exception=(exception or "")+traceback.format_exc()
  try:session.finish()
  except BaseException:finish_error=traceback.format_exc()
 return dict(id=row["id"],original_recipe=recipe,observations=r.events,frames=r.frames,states=r.states,graphs=graph_events,mutations=mutations,backwards=backwards,gaps=r.gaps,blocked=blocked,error=exception,finish_error=finish_error,terminal=dict(exit_code=session.exit_code,complete_transport_finish_returned=finish_error is None,stdin_EOF=finish_error is None,stdout_EOF=finish_error is None,stderr_EOF=finish_error is None,frames=session.frames),final_Owner_sha256=None if final is None else hashlib.sha256(final["bytes"]).hexdigest(),whole_Owner_self_audit=audit,complete_AD_owner_semantic_model=False,full_runtime_qualification=False)
