#!/usr/bin/env python3
"""Frozen references and observer/source refusal controls only; never Torch or native."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ORIGINS={
 "framework-original/common.py":("tools/current_runtime/softmin_f32/common.py","555cd3bfce60f885b751c67f6e47582743e1b4f2f462b3de0f5edf1923c20bb0"),
 "framework-original/qualify.py":("tools/current_runtime/gelu_f32_qualification_v1/qualify.py",None),
 "framework-original/read_record.py":("tools/current_runtime/gelu_f32_qualification_v1/read_record.py",None)}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(name):
 p=HERE/(name+".py");s=importlib.util.spec_from_file_location("softmin_control_"+name,p);m=importlib.util.module_from_spec(s)
 sys.modules[s.name]=m;exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def func(source,name):
 t=ast.parse(source);rows=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(rows)==1,"one original function "+name);return ast.get_source_segment(source,rows[0])
def verify_derivation():
 proof=json.loads((HERE/"derivation.json").read_bytes());need(proof["schema"]=="heptatorch.softmin1247.complete-observer-derivation.v1","one exact derivation")
 for name,row in proof["origin_files"].items():
  raw=(HERE/name).read_bytes()
  need(sha(raw)==row["sha256"]and len(raw)==row["bytes"]and Path(row["original_path"]).read_bytes()==raw,
   "whole actual frozen original "+name)
 for name,row in proof["complete_new_files"].items():
  raw=(HERE/name).read_bytes();need(sha(raw)==row["sha256"]and len(raw)==row["bytes"],"complete derived file "+name)
 for name,row in proof["whole_file_inverses"].items():
  original=(HERE/row["origin"]).read_text();derived=(HERE/name).read_text()
  need(row["before"]==original and row["after"]==derived and
   derived.replace(row["after"],row["before"])==original,"full declared original file inverse "+name)
 need((HERE/"common.py").read_bytes()==(HERE/"framework-original/common.py").read_bytes(),"entire common utility unchanged")
 old=(HERE/"framework-original/lifecycle-model.py").read_text();body=(HERE/"native_lifecycle.py").read_text()
 d=proof["lifecycle_loops"];a=d["original_alias"];b=d["original_lifecycle"]
 need(old.count(a)==old.count(b)==1,"both entire original actual model loops")
 oa,ob=a,b
 for e in d["edits"]:
  need(a.count(e["before"])+b.count(e["before"])==e["count"],"exact declared loop edit")
  a=a.replace(e["before"],e["after"]);b=b.replace(e["before"],e["after"])
 def unindent(s):return "".join(line[1:]if line.startswith(" ")else line for line in s.splitlines(keepends=True))
 for marker,expected in((" for index,row in enumerate(reference):",a),(" for index,row in enumerate(lifecycle):",b)):
  start=body.index(marker);end=body.index(" return results",start)
  need(body[start:end]==unindent(expected),"all original case-loop predicates retained exactly")
 for e in reversed(d["edits"]):
  a=a.replace(e["after"],e["before"]);b=b.replace(e["after"],e["before"])
 need((a,b)==(oa,ob),"whole original loop reverse")
 old=(HERE/"framework-original/alias-reference.py").read_text();new=(HERE/"reference_alias.py").read_text()
 a=proof["reference_alias"]["entire_original_case_body"]
 need(old.count(a)==1,"complete original forty reference case body")
 derived="\n".join(line[3:]if line.startswith("   ")else line for line in a.split("\n")).rstrip("\n")+"\n"
 need(new[new.index(" x=helper.make"):new.index(" return row")]==derived,"indent-only complete reference observer extraction")
 old=(HERE/"framework-original/read_record.py").read_text();new=(HERE/"read_record.py").read_text()
 for name in("need","sha","load","dump","census"):need(func(old,name)==func(new,name),"entire unchanged replay helper "+name)
 start=old.index("        custody = load(");end=old.index("        result = dict(",start)
 need(new.count(old[start:end])==1,"complete original eleven/12567 physical custody closure unchanged")
 need("s.e["not in body and "ENGINE"not in body,"actual transport replaces HIA model, not its numerical predicates")
 return proof
def run(args):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and"torch"not in sys.modules,"pure source-only interpreter")
 need(sha(Path(__file__).read_bytes())==args.expected_checker_sha256,"entire external source-control identity")
 args.output.mkdir(parents=True,exist_ok=False);proof=verify_derivation()
 for p in HERE.rglob("*.py"):compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
 common=load("common");protocol=load("source_protocol");session=load("native_session");gate=load("gate");reader=load("read_record");frozen=load("frozen_reference")
 original=ROOT/"tools/current_runtime/softmin_f32"
 spec=importlib.util.spec_from_file_location("softmin_original_fixed_cases",original/"reference_cases.py");cases=importlib.util.module_from_spec(spec)
 exec(compile((original/"reference_cases.py").read_bytes(),str(original/"reference_cases.py"),"exec",dont_inherit=True,optimize=0),cases.__dict__)
 need(sha((original/"reference_cases.py").read_bytes())=="fe1e3b775d601b120db84c7c12c58f9fe68760d70415364a1664d24cb02f05cb","fixed complete case generator")
 inputs={}
 def bind(path,pin=None):
  path=Path(path).resolve(strict=True);raw=path.read_bytes();digest=sha(raw)
  need(pin is None or digest==pin,"complete original bytes")
  row=dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(path.stat().st_mode))
  need(str(path)not in inputs or inputs[str(path)]==row,"stable complete source/read input")
  inputs[str(path)]=row;return raw
 fixed=frozen.read(bind,cases);refused=[];positive=[]
 def reject(label,fn):
  try:fn()
  except (AssertionError,RuntimeError,ValueError,KeyError):refused.append(label);return
  raise AssertionError("corruption accepted: "+label)
 # Pure observer controls exercise actual frozen predicate functions with explicit synthetic inputs.
 # They never claim an actual Tensor/runtime execution or numerical qualification.
 import types,struct
 whole=dict(pointer=4096,length=8,live=1,bytes=b"abcdefgh")
 def frame_trial(status=3,records=None,before=None,after=None,expected="refusal",exact=3):
  before=copy.deepcopy(whole if before is None else before);after=copy.deepcopy(before if after is None else after)
  class Transport:
   phase="unexecuted-source-control"
   def __init__(self):self.owner_calls=0
   def owner(self):
    self.owner_calls+=1;return before if self.owner_calls==1 else after
   def exchange(self,request):return b"source-observer-control"
  selected=[]if records is None else records
  s=object.__new__(session.Session);s.native=Transport();s.ctx={"wire":types.SimpleNamespace(parse=lambda response:(status,selected))}
  s.label="source-only";s.counters=session.counter();s.frames=[];s.refusals=0;s.last_records=[]
  s.frame("fixed-refusal",(3,65563,123,0),expected,expected_status=exact)
  return s
 good=frame_trial();need(good.refusals==1 and good.counters["refusals"]==1 and good.frames[0]["whole_owner_rollback"]is True,
  "positive entire-owner rollback predicate");positive.append("exact complete refusal rollback")
 for key,value in(("pointer",8192),("length",9),("live",0),("bytes",b"abcDefgh")):
  changed=copy.deepcopy(whole);changed[key]=value
  reject("refusal-"+key+"-changed",lambda changed=changed:frame_trial(after=changed))
 reject("refusal-has-record",lambda:frame_trial(records=[{"opcode":3,"value":1}]))
 reject("different-refusal-status",lambda:frame_trial(status=6))
 reject("false-refusal-as-success",lambda:frame_trial(status=0))
 reject("success-wrong-opcode",lambda:frame_trial(status=0,records=[{"opcode":41}],expected="success",exact=0))
 reject("success-empty-records",lambda:frame_trial(status=0,records=[],expected="success",exact=0))
 reject("success-extra-record",lambda:frame_trial(status=0,records=[{"opcode":3},{"opcode":3}],expected="success",exact=0))
 good=frame_trial(status=0,records=[{"opcode":3,"value":1}],expected="success",exact=0)
 need(good.counters["frames"]==1 and good.refusals==0,"positive one exact successful record");positive.append("exact successful record")
 base=dict(metadata=dict(shape=[2,3],strides=[1,2],offset=2,version=4,dtype="torch.float32",requires_grad=True),
  words=[0,0x80000000,0x3f800000,0xbf800000,0x7fc12345,0xffc54321])
 def equality_trial(expected):
  s=object.__new__(session.Session);s.cap=lambda handle:copy.deepcopy(base);s.label="source-only"
  s.numeric=0;s.counters=session.counter();s.equal(123,expected,"full-object");return s
 need(equality_trial(copy.deepcopy(base)).numeric==1,"positive complete exact capture");positive.append("whole capture equality")
 for key,value in(("shape",[3,2]),("strides",[3,1]),("offset",0),("version",5),("dtype","torch.float64"),("requires_grad",False)):
  changed=copy.deepcopy(base);changed["metadata"][key]=value
  reject("metadata-"+key,lambda changed=changed:equality_trial(changed))
 for index,word in((0,0x80000000),(2,0x3f800001),(4,0x7fc12344),(5,0x7fc54321)):
  changed=copy.deepcopy(base);changed["words"][index]=word
  reject("raw-word-%d"%index,lambda changed=changed:equality_trial(changed))
 changed=copy.deepcopy(base);changed["words"].pop();reject("missing-final-word",lambda:equality_trial(changed))
 changed=copy.deepcopy(base);changed["metadata"]["unknown"]=1;reject("unknown-metadata-field",lambda:equality_trial(changed))
 changed=copy.deepcopy(base);del changed["metadata"]["version"];reject("missing-version",lambda:equality_trial(changed))
 for raw,count in((0,0),(1,1),(2,0),((1<<32)|2,2),((1<<32)|0xffffffff,0xffffffff)):
  need(session.public_count(raw)==count,"legacy temporary and exact encoded-reference domain")
 for raw in(3,1<<32,(1<<32)|1,2<<32,(2<<32)|2,(1<<63)|2,(1<<64)-1):
  need(session.public_count(raw)==0,"invalid public-reference encoding refused")
 positive.append("all exact reference encodings and temporary raw2")
 class Memory:
  def __init__(self,raw):self.raw=raw
 need(session.Physical(whole,Memory).raw==whole["bytes"],"complete physical Owner accepted");positive.append("complete Owner header")
 for key,value in(("pointer",0),("pointer",-1),("length",7),("live",0),("bytes","abcdefgh")):
  changed=copy.deepcopy(whole);changed[key]=value
  reject("physical-owner-"+key+"-"+str(value),lambda changed=changed:session.Physical(changed,Memory))
 changed=copy.deepcopy(whole);changed["unlisted"]=1
 reject("physical-owner-extra-field",lambda:session.Physical(changed,Memory))
 changed=copy.deepcopy(whole);del changed["pointer"]
 reject("physical-owner-missing-field",lambda:session.Physical(changed,Memory))
 class ReturnSession:
  def cap(self,handle):return copy.deepcopy(base)
  def physical(self):return self
  def capture(self,handle):return copy.deepcopy(base),{"storage_id":500}
 expectation=dict(count=2,same_tensor_object_as_seed=[True,True],same_storage_as_seed=[True,True],
  same_version_as_seed=[True,True],pairwise_same_tensor_object=[[True,True],[True,True]],
  seed=copy.deepcopy(base),requires_grad=[True,True])
 gate.same_edge_return_observation(ReturnSession(),expectation,[123,123],123);positive.append("all returned-object fields")
 for key,value in(("count",1),("same_tensor_object_as_seed",[False,True]),("same_storage_as_seed",[True,False]),
  ("same_version_as_seed",[False,True]),("pairwise_same_tensor_object",[[True,False],[False,True]]),("requires_grad",[True,False])):
  changed=copy.deepcopy(expectation);changed[key]=value
  reject("returned-"+key,lambda changed=changed:gate.same_edge_return_observation(ReturnSession(),changed,[123,123],123))
 changed=copy.deepcopy(expectation);changed["seed"]["words"][0]=1
 reject("returned-seed-word",lambda:gate.same_edge_return_observation(ReturnSession(),changed,[123,123],123))
 for event,args_ in(("subprocess.Popen",()),("os.system",()),("os.posix_spawn",()),("os.posix_spawnp",()),
  ("os.fork",()),("os.forkpty",()),("resource.prlimit",()),("resource.setrlimit",()),
  ("import",("torch",)),("import",("torch.nn",)),("open",("/proc",)),("open",("/proc/self/status",))):
  reject("pure-audit-"+event+repr(args_),lambda event=event,args_=args_:reader.pure_audit(event,args_))
 reader.pure_audit("open",("/frozen/evidence/owner.raw",));positive.append("pure immutable read allowed")
 for bad in((),(1,)*9,(True,),(1<<64,),(-1,)):
  reject("wire-word-domain-"+repr(bad),lambda bad=bad:session.packet(bad))
 need(session.packet((140,1,(1<<64)-1,0))[:8]==b"HTORCH03","explicit no-grad record preserves raw signed dim")
 positive.append("actual complete u64 command encoder")
 files={name:(HERE/name).read_bytes()for name in protocol.REQUIRED}
 local={name:sha(raw)for name,raw in files.items()}
 baseline=dict(schema="heptatorch.softmin1247.native-and-pure-inputs.v1",
  candidate_source_sha256=protocol.SOURCE,candidate_project_sha256=protocol.PROJECT,
  candidate_source_contract_sha256=protocol.CONTRACT,candidate_functions=1247,
  native_sha256=None,external_native_sha256_required=True,bridge_directory="softmax_exact1247_source_protocol_bridge_v1",
  bridge_project_sha256="0"*64,bridge_contract_sha256="1"*64,local_inputs=local,shared_sources=common.FIXED,
  reference_contract_sha256=protocol.REFERENCE,cases_sha256=cases.digest(cases.specifications()),
  lifecycle_sha256=cases.digest(cases.lifecycle_specifications()),
  alias_specifications_sha256=cases.digest([r["specification"]for r in fixed["aliases"]]),
  scope=copy.deepcopy(protocol.SCOPE),native_executed=False,qualification_of_other_candidates_transferred=False)
 protocol.verify(baseline,lambda name:files[name],common.FIXED)
 protocol.verify_cases(baseline,cases,fixed["aliases"]);positive.append("closed source contract and all original ordered cases")
 # The synthetic bridge digests above test only the closed-object schema.
 # Actual bridge receipts and full800 are mandatory in the separate sealer and producer.
 for key,value in(("schema","other"),("candidate_source_sha256","0"*64),("candidate_project_sha256","0"*64),
  ("candidate_source_contract_sha256","0"*64),("candidate_functions",1233),("native_sha256","2"*64),
  ("external_native_sha256_required",False),("native_executed",True),
  ("qualification_of_other_candidates_transferred",True),("bridge_directory","../other"),
  ("bridge_directory","softmax_exact1247_source_protocol_bridge_v0"),("bridge_project_sha256","g"*64),
  ("bridge_contract_sha256","F"*64),("reference_contract_sha256","0"*64)):
  changed=copy.deepcopy(baseline);changed[key]=value
  reject("contract-"+key+"-"+repr(value),lambda changed=changed:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);changed["scope"]["main_cases"]=1575
 reject("contract-shrink-main-denominator",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);changed["scope"]["direct_gradient_return_metadata_independently_observed"]=True
 reject("contract-false-independent-grad-metadata",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);changed["scope"]["allocation_resource_qualification"]=1
 reject("contract-false-resources-and-bool-type",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);changed["unknown"]=0
 reject("contract-unknown-field",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);del changed["native_executed"]
 reject("contract-missing-field",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);changed["local_inputs"]["unlisted.py"]="0"*64
 reject("contract-extra-local-file",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 changed=copy.deepcopy(baseline);del changed["local_inputs"]["native_lifecycle.py"]
 reject("contract-missing-whole-lifecycle-file",lambda:protocol.verify(changed,lambda name:files[name],common.FIXED))
 for name in("gate.py","native_session.py","native_lifecycle.py","read_record.py","source_protocol.py"):
  reject("whole-source-byte-"+name,lambda name=name:protocol.verify(baseline,
   lambda key:files[key]+(b"#changed\n"if key==name else b""),common.FIXED))
 for key in("cases_sha256","lifecycle_sha256","alias_specifications_sha256"):
  changed=copy.deepcopy(baseline);changed[key]="0"*64
  reject("ordered-fixtures-"+key,lambda changed=changed:protocol.verify_cases(changed,cases,fixed["aliases"]))
 changed=copy.deepcopy(baseline);changed["alias_specifications_sha256"]=cases.digest(
  [r["specification"]for r in reversed(fixed["aliases"])])
 reject("ordered-fixtures-reversed-alias-cases",lambda:protocol.verify_cases(changed,cases,fixed["aliases"]))
 virtual={str(HERE/name):(HERE/name).read_bytes()for name in protocol.REQUIRED}
 for row in proof["origin_files"].values():virtual[row["original_path"]]=Path(row["original_path"]).read_bytes()
 class VirtualPath:
  def __init__(self,path):self.path=str(path)
  def __truediv__(self,suffix):return VirtualPath(self.path+"/"+str(suffix))
  def read_bytes(self):return virtual[self.path]
  def read_text(self):return self.read_bytes().decode()
 verifier=func(Path(__file__).read_text(),"verify_derivation")
 namespace=dict(Path=VirtualPath,HERE=VirtualPath(str(HERE)),json=json,sha=sha,need=need,func=func)
 exec(compile(verifier,str(Path(__file__))+"#actual-full-derivation-function","exec",dont_inherit=True,optimize=0),namespace)
 namespace["verify_derivation"]();positive.append("actual complete inverse function replay")
 def corrupt_virtual(relative,new):
  before=virtual[str(HERE/relative)];virtual[str(HERE/relative)]=new
  try:namespace["verify_derivation"]()
  finally:virtual[str(HERE/relative)]=before
 for name in("native_lifecycle.py","reference_alias.py","framework-original/lifecycle-model.py",
  "framework-original/alias-reference.py","framework-original/read_record.py","common.py","read_record.py"):
  reject("whole-inverse-"+name,lambda name=name:corrupt_virtual(name,virtual[str(HERE/name)]+b"\n"))
 changed=copy.deepcopy(proof);changed["lifecycle_loops"]["edits"][0]["before"]+="changed"
 reject("inverse-edit-before",lambda:corrupt_virtual("derivation.json",json.dumps(changed).encode()))
 changed=copy.deepcopy(proof);changed["lifecycle_loops"]["edits"][0]["count"]+=1
 reject("inverse-edit-count",lambda:corrupt_virtual("derivation.json",json.dumps(changed).encode()))
 changed=copy.deepcopy(proof);changed["reference_alias"]["entire_original_case_body"]+="changed"
 reject("inverse-original-reference-loop",lambda:corrupt_virtual("derivation.json",json.dumps(changed).encode()))
 # Freshly bind every production source and every complete original used above.
 for name in sorted(protocol.REQUIRED):bind(HERE/name)
 for row in proof["origin_files"].values():bind(Path(row["original_path"]),row["sha256"])
 for spelling,row in inputs.items():
  raw=Path(spelling).read_bytes()
  need(sha(raw)==row["sha256"]and len(raw)==row["bytes"]and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],
   "all full source and fixed reference inputs unchanged")
 need(len(refused)==len(set(refused))and len(positive)==len(set(positive)),"every real source-control label unique")
 need("torch"not in sys.modules,"no Torch imported by source controls")
 def dump(name,value):
  path=args.output/name;path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n");return sha(path.read_bytes())
 manifest_sha=dump("source-input-manifest.json",inputs)
 result=dict(schema="heptatorch.softmin1247.native-observer-source-controls.v1",
  status="PASS_COMPLETE_ORIGINAL_REFERENCES_WHOLE_SOURCE_INVERSES_AND_OBSERVER_REFUSALS_ONLY",
  main_cases=len(fixed["main"]),saved_cases=len(fixed["aliases"]),lifecycle_cases=len(fixed["lifecycle"]),
  complete_original_references_re_read=True,whole_case_loops_retained=True,
  complete_reference_custody_and_authorities_verified=True,
  positive_controls=len(positive),actual_refusals=len(refused),positive=positive,refused=refused,
  source_inputs=len(inputs),source_input_manifest_sha256=manifest_sha,
  checker_sha256=args.expected_checker_sha256,all_inputs_unchanged=True,
  actual_candidate_bridge_admission_performed=False,full800_source_admission_performed=False,
  observer_control_inputs_explicitly_synthetic=True,Torch_executed=False,native_executed=False,
  numerical_qualification=False)
 dump("report.json",result);print(json.dumps({k:result[k]for k in
  ("status","main_cases","saved_cases","lifecycle_cases","positive_controls","actual_refusals","source_inputs")},sort_keys=True),flush=True)
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True)
 p.add_argument("--expected-checker-sha256",required=True)
 run(p.parse_args())
