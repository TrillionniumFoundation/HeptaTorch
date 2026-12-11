#!/usr/bin/env python3
"""Derive all original35/76/F64/resource and mode sources for actual SOURCE9794.

This producer only writes new source directories. It requires the completed fixed
math SOURCE and its explicit proof bridge. Cold/image identities remain unbound;
the execution controller refuses missing identities before creating an output.
"""
import argparse,ast,copy,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
BASIS="c686ab056d0df99d3c6711bf73f58a4ae978ef5f3bd401ffe74ddf34ee4abcd3"
OLD_SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
OLD_PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
OLD_CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
PREPARED_SOURCE_OUTPUT=B/"exact1247-original76-preparation-source-controls-v2"
def need(ok,message):
 if not ok:raise AssertionError("original35 exact1247 source derivation: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical regular single-link input")
 raw=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(a,k)for k in keys)==tuple(getattr(z,k)for k in keys) and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable source "+str(path));return raw
def load(path,pin,role):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(role,path);m=importlib.util.module_from_spec(sp);sys.modules[role]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(0o600)
def framework_inputs():
 checker=load(HERE/"rebinding.py","10132230437b95d3d4c7069c5771989797ff8f9dbf6d755f47a941cf4109c317","original35_exact1247_prepared_recovery_inverse")
 result,values=checker.check(sys.modules[__name__])
 need(result["files"]==5 and result["original_production_files"]==56 and result["actual_math_completion_admitted"]is False,"complete prior preparation inverse without completion")
 values[HERE/"rebinding.py"]=read(HERE/"rebinding.py","10132230437b95d3d4c7069c5771989797ff8f9dbf6d755f47a941cf4109c317")
 return values
class Edit:
 def __init__(self,raw):self.original=raw;self.text=raw.decode();self.edits=[];self.slices=[]
 def replace(self,before,after,label,count=None):
  need(type(before)is type(after)is str and before and before!=after,"explicit nonidentity whole-string change "+label)
  found=self.text.count(before);count=found if count is None else count
  need(type(count)is int and count>0 and found==count,"exact count "+label)
  initial=self.text;positions=[];start=0
  for _ in range(count):
   at=initial.find(before,start);need(at>=0,"complete replacement position")
   positions.append(at);start=at+len(before)
  for index,at in reversed(list(enumerate(positions))):
   need(self.text[at:at+len(before)]==before,"unchanged exact replacement position")
   lo=self.text.rfind("\n",0,at)+1;hi=self.text.find("\n",at+len(before))
   hi=len(self.text)if hi<0 else hi
   while True:
    anchor=self.text[lo:hi];relative=at-lo
    changed=anchor[:relative]+after+anchor[relative+len(before):]
    proposed=self.text[:lo]+changed+self.text[hi:]
    if self.text.count(anchor)==1 and self.text.find(anchor)==lo and proposed.count(changed)==1 and proposed.find(changed)==lo:break
    left=self.text.rfind("\n",0,max(0,lo-1))+1 if lo else 0
    right=self.text.find("\n",min(len(self.text),hi+1));right=len(self.text)if right<0 else right
    need(left<lo or right>hi,"finite exact forward and inverse replacement context")
    lo,hi=left,right
   self.slices.append(dict(label=label,offset=lo,before=anchor,after=changed,count=1))
   self.text=proposed
   self.edits.append(dict(before=anchor,after=changed,count=1,reason=label+" occurrence "+str(index)))
  need(self.text==initial.replace(before,after,count),"identical original replacement bytes")
  return self
 def optional(self,before,after,label):
  if before in self.text:self.replace(before,after,label)
  return self
 def numeric(self,before,after,label):
  pattern=re.compile(r"(?<![A-Za-z0-9_])"+re.escape(str(before))+r"(?![A-Za-z0-9_])")
  positions=list(pattern.finditer(self.text))
  for index,match in reversed(list(enumerate(positions))):
   need(self.text[match.start():match.end()]==str(before),"same exact numeric role position")
   lo=self.text.rfind("\n",0,match.start())+1;hi=self.text.find("\n",match.end())
   hi=len(self.text)if hi<0 else hi
   while True:
    anchor=self.text[lo:hi];relative=match.start()-lo
    changed=anchor[:relative]+str(after)+anchor[relative+len(str(before)):]
    proposed=self.text[:lo]+changed+self.text[hi:]
    if self.text.count(anchor)==1 and self.text.find(anchor)==lo and proposed.count(changed)==1 and proposed.find(changed)==lo:break
    left=self.text.rfind("\n",0,max(0,lo-1))+1 if lo else 0
    right=self.text.find("\n",min(len(self.text),hi+1));right=len(self.text)if right<0 else right
    need(left<lo or right>hi,"finite unique complete numeric context")
    lo,hi=left,right
   self.replace(anchor,changed,label+" at "+str(index),1)
  return self
 def finish(self):
  raw=self.text.encode();back=self.text
  for edit in reversed(self.slices):
   at=edit["offset"];need(back[at:at+len(edit["after"])]==edit["after"],"whole inverse slice")
   back=back[:at]+edit["before"]+back[at+len(edit["after"]):]
  need(back.encode()==self.original,"all original bytes restored")
  back=self.text
  for edit in reversed(self.edits):
   need(back.count(edit["after"])==edit["count"],"whole inverse anchor population")
   back=back.replace(edit["after"],edit["before"],edit["count"])
  need(back.encode()==self.original,"both original complete inverse formats")
  return raw
def main(a):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"fixed isolated unoptimized source producer")
 own=read(Path(__file__).resolve(),a.expected_self_sha256)
 framework_inputs()
 basis_raw=read(HERE/"basis.json",BASIS);basis=json.loads(basis_raw)
 need(basis["schema"]=="heptatorch.exact1247.original35-whole-source-derivation-basis.v2" and len(basis["original_files"])==56,"all frozen original production files")
 bridge_path=T/basis["bridge_directory"]
 bridge=load(bridge_path/"project.py",basis["bridge_project_sha256"],"original35_actual9794_proof_bridge")
 bridge_raw=read(bridge_path/"source-contract.json",a.expected_bridge_contract_sha256)
 bridge_contract=bridge.contract();need(json.loads(bridge_raw)==bridge_contract,"whole actual sealed proof bridge")
 watched=bridge.local_inputs();observed=bridge.completion(watched);completion=observed["report"]
 units=completion["compiler_units"];need(type(units)is int and units>0,"actual completed compiler census, never a fixed old24 assumption")
 need(completion["source_sha256"]==basis["source_sha256"] and completion["project_sha256"]==basis["math_project_sha256"]
  and completion["source_contract_sha256"]==basis["math_contract_sha256"] and completion["functions"]==1247
  and basis["source_job_id"]==bridge.SOURCE_JOB,"one complete actually successful mathematical source")
 need(read(bridge.SOURCE_OUT/"report.json",a.expected_math_report_sha256)==bridge.encoded(completion),"externally pinned entire actual SOURCE9794 report")
 dirs=basis["directories"];original={};modes={}
 for relative,pin in basis["original_files"].items():
  path=T/relative;original[relative]=read(path,pin);modes[relative]=stat.S_IMODE(path.stat().st_mode)
 need({p.parent.name for p in map(Path,original)}==set(dirs),"the seven exact old source directories")
 census=load(HERE/"rebinding.py","10132230437b95d3d4c7069c5771989797ff8f9dbf6d755f47a941cf4109c317","original35_exact1247_explicit_runtime_census")
 for directory in dirs:
  declared={Path(k).name for k in original if Path(k).parent.name==directory}
  census.validate_directory(sys.modules[__name__],T/directory,declared)
 for new in dirs.values():need(not(T/new).exists(),"fresh independent target "+new)
 need(not a.output.exists(),"fresh source preparation evidence")
 a.output.mkdir(parents=True)
 generated={};records={};editors={}
 def path(old,name):return old+"/"+name
 def destination(relative):
  old,name=relative.split("/",1);return dirs[old]+"/"+name
 def plain(relative):
  x=Edit(original[relative])
  for old,new in dirs.items():x.optional(old,new,"exact owned directory identity")
  x.optional("original35_activation1217_common_","original35_activation1247_exact_","fresh bound-helper namespace prefix")
  x.optional(OLD_SOURCE,basis["source_sha256"],"complete candidate HIA identity")
  x.optional(OLD_PROJECT,basis["math_project_sha256"],"complete mathematical cold producer identity")
  x.optional(OLD_CONTRACT,basis["math_contract_sha256"],"complete mathematical cold contract identity")
  x.optional("common1217","exact1247","declared candidate schema and namespace")
  x.optional("COMMON1217","EXACT1247","declared candidate status and unbound sentinel")
  x.numeric(1217,1247,"complete actual function population")
  return x
 def unit_roles(x):
  # Only explicit population expressions: never replace arbitrary 24, offsets,
  # historical source object roles, allocation sizes, loops or comparisons.
  for before,after in (
   ('["units"]==24','["units"]=='+str(units)),('["units"] == 24','["units"] == '+str(units)),
   ('["native_units"]==24','["native_units"]=='+str(units)),('["native_units"] == 24','["native_units"] == '+str(units)),
   ('["candidate_units"]==24','["candidate_units"]=='+str(units)),('["candidate_units"] == 24','["candidate_units"] == '+str(units)),
   ("units=24","units="+str(units)),("n == 1247 and u == 24","n == 1247 and u == "+str(units)),
   ('"--expected-native-units","24"','"--expected-native-units",'+repr(str(units))),
   ("parsed.expected_native_units==24","parsed.expected_native_units=="+str(units))):
   if before!=after:x.optional(before,after,"actual SOURCE compiler-unit role")
  return x
 def put(relative,x):
  raw=x.finish();new=destination(relative);need(new not in generated,"one derived production path")
  if new.endswith(".py"):compile(raw,str(T/new),"exec",dont_inherit=True,optimize=0)
  generated[new]=raw;editors[new]=x
  records[new]=dict(original_path=str(T/relative),original_sha256=sha(original[relative]),original_bytes=len(original[relative]),
   derived_sha256=sha(raw),derived_bytes=len(raw),edits=x.edits,whole_file_byte_inverse=True,original_mode=modes[relative],derived_mode=0o600)
  return new
 def unchanged(relative):return put(relative,Edit(original[relative]))
 def digest(old,name):return sha(generated[dirs[old]+"/"+name])
 def json_put(relative,value,label):
  x=Edit(original[relative]);new=enc(value).decode()
  if x.text!=new:x.replace(x.text,new,label,1)
  return put(relative,x)
 def contract(old,name,verifier=False,extra=None):
  relative=path(old,name);value=json.loads(original[relative])
  def rewrite(v):
   if type(v)is str:
    for x,y in dirs.items():v=v.replace(x,y)
    return v.replace("common1217","exact1247").replace(OLD_SOURCE,basis["source_sha256"]).replace(OLD_PROJECT,basis["bridge_project_sha256"]if verifier else basis["math_project_sha256"]).replace(OLD_CONTRACT,a.expected_bridge_contract_sha256 if verifier else basis["math_contract_sha256"]).replace("integrated_activation1217_common_inputs_v2",basis["bridge_directory"]if verifier else"softmax_exact_f32_v2")
   if type(v)is list:return[rewrite(x)for x in v]
   if type(v)is dict:return{k:rewrite(x)for k,x in v.items()}
   return v
  value=rewrite(value)
  for key in("functions","candidate_functions"):
   if key in value:need(value[key]==1217,"original function count");value[key]=1247
  for key in("units","candidate_units"):
   if key in value:need(value[key]==24,"original unit count");value[key]=units
  value["inputs"]={n:digest(old,n)for n in value["inputs"]}
  if extra:value.update(extra)
  json_put(relative,value,"complete whole source declaration from actual9794")
  return value
 core="original35_activation1217_common_v1"
 mode="integrated_activation1217_common_gradfn_native_v1"
 dtype="original35_activation1217_common_dtype_templates_v1"
 resources="original35_activation1217_common_resources_templates_v1"
 pure="original35_activation1217_common_resource_readback_v1"
 prep76="original76_activation1217_common_v1"
 execution="original35_activation1217_common_execution_v1"
 def readme(old):
  identity=("# Exact1247 source binding\n\n"
   "Source: "+basis["source_sha256"]+"\n\n"
   "Mathematical cold producer: "+basis["math_project_sha256"]+"\n"
   "Mathematical cold contract: "+basis["math_contract_sha256"]+"\n\n"
   "Canonical800 source verifier: "+basis["bridge_project_sha256"]+"\n"
   "Verifier contract: "+a.expected_bridge_contract_sha256+"\n\n"
   "The two producer roles are distinct. Generation requires the actual complete "
   "SOURCE9794 report; its observed compiler-unit count is "+str(units)+". Both future "
   "physical cold builds must match that count. No actual cold job or ELF is supplied "
   "by this source binding, and missing identities are refused before execution.\n\n")
  descriptions={
   core:("The original206 preparation, 35 groups /16365 cases, F64 1124 cases /1175 sessions, "
    "and12570 unique reference inputs retain their original full predicates. The "
    "source callback executes the fixed math proof bridge, then the original439b "
    "tuple validator. The unused old common_protocol.py is retained as a complete "
    "historical source input; no second proof-alias wrapper executes.\n"),
   prep76:("All26+32+14+4 original cases, fixed reference/probe bytes, comparisons and "
    "event order remain unchanged. The five-reader grad_fn observation mapping "
    "keeps its complete frozen identity. The preparer first verifies the real "
    "mathematical cold chain, then separately loads the canonical800 verifier. "
    "It requires two actual physical build receipts and the exact ELF, and "
    "performs no native or reference execution itself. The original nine source "
    "refusals must execute again for these new source bytes.\n"),
   dtype:("All ten original dtype sources retain complete inverses. The entire "
    "run_original35.py, F64 overlay and F64 sqrt observer stay byte-identical. "
    "Original87 F64 source cases, 35/16365 and1124/1175 actual denominators, "
    "12570 physical references and9000/45000 execution budgets are unchanged. "
    "Only a physically admitted actual206 baseline can produce the new bound "
    "helper namespace; published unbound templates cannot grant qualification.\n"),
   resources:("All27 fixed complete marker/root/source bodies and five canonical800 "
    "setup bodies retain their original bytes on the actual math candidate. "
    "The original10 source,52 marker-domain and32 complete-Owner source refusals "
    "remain unchanged. The original seven resource cases, three real allocation "
    "refusals/recoveries, budgets, loop bounds and Owner predicates are unchanged. "
    "Legacy1173 filenames preserve the complete original inverse chain. Actual "
    "cold controls and independent physical pair/206 admission are mandatory.\n"),
   pure:("The full original resource7 reader retains every request/response, XZ, "
    "complete marker-domain Owner and actual request-root predicate. All32 inherited "
    "and64 local refusals remain. Its complete reader inverse recovers the same "
    "original source. It requires the actual seven-case result from this exact "
    "image; no runtime/OOM qualification is supplied by the source binding.\n"),
   execution:("Order: all four original76 source admissions; additional full input4 "
    "case3; all76; explicit mode native and complete pure replay; actual206/12570 "
    "preparation; all35 plus mandatory F64; complete original resource7 replay. "
    "The additional case3 never reduces the four/76/35 matrices. Full35 is blocked "
    "until all prefix gates pass. The externally pinned execution binding requires "
    "the new preparation-source report and original authoritative terminal/log, "
    "as well as the unique mathematical cold, pair, two distinct build receipts, "
    "complete cold source-control population and ELF. Unknown fields or missing "
    "roles refuse before output. All original88 source refusals remain, with "
    "eight explicit mathematical/verifier/completion identity mutations added.\n\n"
    "Each original76 child7200/outer30600 and mode/pure7200 remain unchanged. "
    "The original35 runner retains1800/3600/9000/45000 child budgets inside the "
    "unchanged64800 outer bound. Seven preparation children retain7200 each "
    "inside50400. Original804 remains a separate required mixed gate.\n")
  }
  if old==mode:
   text=original[path(old,"README.md")].decode()
   before=("This separate qualification package targets the final four-body view/Saved\n"
    "candidate in integrated_activation1177_view_saved. Its fixed HIA identity is\n"
    "9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36.\n"
    "It does not change that candidate or start a cold build.\n")
   need(text.count(before)==1,"whole original mode documentation identity paragraph")
   text=text.replace(before,identity,1)
  else:
   text=identity+descriptions[old]+"\nSOURCE preparation is separate from native qualification. Every original failure and source input remains immutable; no old PASS transfers.\n"
  x=Edit(original[path(old,"README.md")]);x.replace(x.text,text,"accurate new source/cold boundary documentation",1);put(path(old,"README.md"),x)
 # Canonical800 callback: consume the explicit bridge tuple through the original
 # unchanged439b protocol. The old single-alias common adapter stays as an
 # immutable recorded origin, and is not executed a second time.
 x=plain(path(core,"source_callback.py"))
 x.replace("PROJECT='"+basis["math_project_sha256"]+"'","PROJECT='"+basis["bridge_project_sha256"]+"'","source verifier differs from cold producer",1)
 x.replace("CONTRACT='"+basis["math_contract_sha256"]+"'","CONTRACT='"+a.expected_bridge_contract_sha256+"'","whole actual verifier contract",1)
 x.replace("integrated_activation1217_common_inputs_v2",basis["bridge_directory"],"actual proof bridge directory",1)
 old_adapter="    adapter=load(Path(__file__).resolve().parent/'common_protocol.py',\n        'bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0','original35_common_actual_proof_alias')\n"
 x.replace(old_adapter,"    # Both explicit aliases already come from the fixed SOURCE9794 bridge.\n","no second legacy single-alias adapter",1)
 x.replace("return adapter.validate(result,SOURCE,1247)","return protocol.validate(result,SOURCE,1247)","original exact tuple validation",1)
 put(path(core,"source_callback.py"),x)
 put(path(core,"prepare_execution.py"),unit_roles(plain(path(core,"prepare_execution.py"))))
 for name in("source_protocol.py","common_protocol.py"):unchanged(path(core,name))
 readme(core)
 contract(core,"source-contract.json",True,dict(cold_project_sha256=basis["math_project_sha256"],cold_source_contract_sha256=basis["math_contract_sha256"]))
 # Metadata mode producer/gate/pure and all33 source controls remain unchanged.
 x=plain(path(mode,"project.py"))
 x.replace('CANDIDATE_DIRECTORY="integrated_activation1217_common_inputs_v2"','CANDIDATE_DIRECTORY="'+basis["bridge_directory"]+'"',"actual proof bridge candidate",1)
 x.replace('CANDIDATE_PROJECT="'+basis["math_project_sha256"]+'"','CANDIDATE_PROJECT="'+basis["bridge_project_sha256"]+'"',"verifier project identity",1)
 x.replace('CANDIDATE_CONTRACT="'+basis["math_contract_sha256"]+'"','CANDIDATE_CONTRACT="'+a.expected_bridge_contract_sha256+'"',"verifier contract identity",1)
 before=' proof_adapter=load(HERE/"common_protocol.py","gradfn_common_proof_alias","bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0",watched.bind)\n'
 after=' proof_adapter=load(HERE/"source_protocol.py","gradfn_original_tuple_protocol","439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c",watched.bind)\n'
 x.replace(before,after,"original tuple reader accepts the already explicit bridge proof",1);put(path(mode,"project.py"),x)
 for name in("gate.py","qualify.py","read_record.py","source_controls.py","source_protocol.py","common_protocol.py"):unchanged(path(mode,name))
 readme(mode)
 contract(mode,"source-contract.json",True)
 # Dtype templates keep every original F64/physical input and numerical helper.
 for name in("templates.py","bind.py","source_controls.py"):put(path(dtype,name),unit_roles(plain(path(dtype,name))))
 readme(dtype)
 contract(dtype,"template-contract.json")
 # Resource source relation is unchanged; all27 fixed bodies and five complete
 # canonical setup bodies were physically compared in the separate95e0 report.
 for name in("marker_proof1173.template.py","prepare_resources1173.template.py","bind.py"):
  put(path(resources,name),unit_roles(plain(path(resources,name))))
 for name in("patch_adapter1173.template.py","source_controls.py","marker_controls.py","physical_controls.py",
  "derive_resource_templates.py","original-marker_proof.py","original-owner-state.py","original-patch_adapter.py","original-prepare.py","binder-parent.py"):
  unchanged(path(resources,name))
 readme(resources)
 rp=json.loads(original[path(resources,"resource-template-derivations.json")])
 for name,row in rp.items():
  tracked=editors[dirs[resources]+"/"+name];row["edits"].extend(tracked.edits);row["after_sha256"]=digest(resources,name)
  back=generated[dirs[resources]+"/"+name].decode()
  for e in reversed(row["edits"]):
   need(back.count(e["after"])==e["count"],"all original resource template inverse anchors")
   back=back.replace(e["after"],e["before"],e["count"])
  need(back.encode()==original[path(resources,row["original"])],"whole original resource template recovered")
 json_put(path(resources,"resource-template-derivations.json"),rp,"extend existing whole original resource-template inverses")
 rp=json.loads(original[path(resources,"bind.derivation.json")]);rp["edits"].extend(editors[dirs[resources]+"/bind.py"].edits);rp["derived_sha256"]=digest(resources,"bind.py")
 back=generated[dirs[resources]+"/bind.py"].decode()
 for e in reversed(rp["edits"]):
  need(back.count(e["after"])==e["count"],"all original resource binder inverse anchors");back=back.replace(e["after"],e["before"],e["count"])
 need(back.encode()==original[path(resources,"binder-parent.py")],"whole original binder recovered")
 json_put(path(resources,"bind.derivation.json"),rp,"extend entire original resource binder inverse")
 contract(resources,"template-contract.json")
 # Pure reader: all original stream, Owner, Saved and physical predicates stay.
 x=unit_roles(plain(path(pure,"read_record.py")));put(path(pure,"read_record.py"),x)
 rp=json.loads(original[path(pure,"read_record.derivation.json")]);rp["changes"].extend(x.slices);rp["derived_sha256"]=digest(pure,"read_record.py")
 back=x.text
 for e in reversed(rp["changes"]):
  at=e["offset"];need(back[at:at+len(e["after"])]==e["after"],"whole original pure-reader inverse slice")
  back=back[:at]+e["before"]+back[at+len(e["after"]):]
 need(back==rp["original_utf8"]and sha(back.encode())==rp["original_sha256"],"entire original resource7 pure reader")
 json_put(path(pure,"read_record.derivation.json"),rp,"extend original complete pure-reader inverse")
 x=plain(path(pure,"source_controls.py"))
 x.replace("f462580925a5eed17e0e4396af445acc9b4382219d9d3feab23cb1204cdc6bc4",digest(resources,"marker_proof1173.template.py"),"same complete marker with declared source identity",1)
 put(path(pure,"source_controls.py"),x);readme(pure)
 contract(pure,"source-contract.json")
 # Original76 preparer has separate fixed cold and source-verifier identities.
 x=plain(path(prep76,"prepare.py"))
 x.replace('ACTUAL=T/"integrated_activation1217_common_inputs_v2"','ACTUAL=T/"'+basis["bridge_directory"]+'"',"explicit proof verifier directory",1)
 anchor='CONTRACT="'+basis["math_contract_sha256"]+'"\n'
 x.replace(anchor,anchor+'VERIFIER_PROJECT="'+basis["bridge_project_sha256"]+'"\nVERIFIER_CONTRACT="'+a.expected_bridge_contract_sha256+'"\n',"separate source bridge from actual cold identities",1)
 x.replace('bind(ACTUAL/"source-contract.json",CONTRACT)','bind(ACTUAL/"source-contract.json",VERIFIER_CONTRACT)',"verify bridge contract, not cold contract",1)
 x.replace('load(ACTUAL/"project.py","original76_actual_four_body_source",PROJECT,bind)','load(ACTUAL/"project.py","original76_actual_four_body_source",VERIFIER_PROJECT,bind)',"execute exact source verifier",1)
 before='  proof_adapter=load(Path(__file__).resolve().parent/"common_protocol.py","original76_explicit_common_proof_alias","bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0",bind)\n'
 after='  proof_adapter=load(Path(__file__).resolve().parent/"source_protocol.py","original76_original_tuple_protocol_bridge","439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c",bind)\n'
 x.replace(before,after,"original tuple validator, no repeated alias layer",1);put(path(prep76,"prepare.py"),x)
 for name in("source_protocol.py","common_protocol.py"):unchanged(path(prep76,name))
 readme(prep76)
 contract(prep76,"source-contract.json",True,dict(cold_project_sha256=basis["math_project_sha256"],cold_source_contract_sha256=basis["math_contract_sha256"],units=units))
 # Single-image orchestration keeps the old independent cold predicates, all
 # original stage budgets and the same strict oracle pool. Its future actual
 # cold plus new preparation-control receipts are mandatory external identities.
 x=unit_roles(plain(path(execution,"prepare35.py")))
 x.replace("f15ffef243d9ee0d9b35d5d4b5e130bc5308709fbff11bf53f60fd8b1df24abe",digest(core,"source-contract.json"),"complete new canonical800 callback contract",1)
 x.replace("8fa2b8ddf732c281844884d223b6caf328eaec7ae5456504306eee7890b184d8",digest(dtype,"template-contract.json"),"complete new dtype source template contract",1)
 x.replace("5378d84417c138e1ce77767cdd74d0cade1d7a90672f9e078b51940bca4f669f",digest(resources,"template-contract.json"),"complete new resource source template contract",1)
 anchor='CONTRACT="'+basis["math_contract_sha256"]+'"\n'
 x.replace(anchor,anchor+'VERIFIER_PROJECT="'+basis["bridge_project_sha256"]+'"\nVERIFIER_CONTRACT="'+a.expected_bridge_contract_sha256+'"\n',"source and cold producer roles are separate",1)
 anchor=' need(v["source_sha256"]==SOURCE and v["project_sha256"]==PROJECT and v["source_contract_sha256"]==CONTRACT,"exact source identity")\n'
 x.replace(anchor,anchor+' need(v["source_verifier_project_sha256"]==VERIFIER_PROJECT and v["source_verifier_contract_sha256"]==VERIFIER_CONTRACT,"exact separate source verifier identity")\n',"do not confuse source verifier and mathematical cold producer",1)
 put(path(execution,"prepare35.py"),x)
 # The case3 selector and its complete original Case class are unchanged bytes.
 unchanged(path(execution,"replay_input4_case3.py"));unchanged(path(execution,"case3-reader-derivation.json"))
 x=unit_roles(plain(path(execution,"run.py")))
 anchor='CONTRACT="'+basis["math_contract_sha256"]+'"\n'
 x.replace(anchor,anchor+'VERIFIER_PROJECT="'+basis["bridge_project_sha256"]+'"\nVERIFIER_CONTRACT="'+a.expected_bridge_contract_sha256+'"\nSOURCE_REPORT_SHA="'+a.expected_math_report_sha256+'"\nSOURCE_UNITS='+str(units)+'\n',"separate actual source verifier, mathematical producer and completed unit census",1)
 for old,new in (
  ("ee4fec350c30327586bef6f7a060f007d4ce692defb15f93fd36eda20baca2b3",digest(prep76,"prepare.py")),
  ("e7eb3e5c18f68ef0d1410280eb5bc672b9db4af8a07c5ea70cbd3b582391ec4d",digest(mode,"source-contract.json")),
  ("b21d04e8e9e0aeeee145142c4e6d1239280d7745266ed95c15cb0415aad99cdd",digest(execution,"prepare35.py")),
  ("b264204b07ab1502f85fef6682cd9785374e0e45125439dd12bc2bc68caba5c9",digest(pure,"read_record.py")),
  ("fb69a621b9a9217e9c60989af9b6bdb8d0e1c6d418e67215006b6654962208f1",digest(pure,"read_record.derivation.json")),
  ("4f61d35efe6a3c26036d7efb0f272dee1e5156024eaca795b05d36eea724943a",digest(core,"source_callback.py"))):
  x.replace(old,new,"entire derived dependency pin",1)
 # The old prep receipt is kept in origin records only. No old SOURCE PASS is
 # assigned to these new sources: the controller requires new actual receipts.
 x.replace('PREP_CONTROLS_SHA="2c38179bae64d740ac4e9471761ae03758587d2afe0aacc4b491389f278c1bc1"\nPREP_TERMINAL_SHA="a635937dc5e3b5abc1500ffe5ae1a09e0b341cf4b653aa90a47068a3337890a2"\n',
  '# New preparation SOURCE receipts are mandatory in the externally pinned binding.\n',"no old source-control terminal transfer",1)
 x.replace('"stack_build","oracle_python","oracle_lock"))','"stack_build","oracle_python","oracle_lock","source_verifier_project_sha256","source_verifier_contract_sha256",\n "math_source_report_sha256","preparation_source_report_sha256","preparation_source_terminal_sha256","preparation_source_job_id"))',"six explicit source verifier and actual completion roles",1)
 anchor='  and type(value["functions"])is int and value["functions"]==1247 and type(value["units"])is int and value["units"]=='+str(units)+',"the exact independently admitted source population")\n'
 after=anchor+' need(value["source_verifier_project_sha256"]==VERIFIER_PROJECT and value["source_verifier_contract_sha256"]==VERIFIER_CONTRACT and value["math_source_report_sha256"]==SOURCE_REPORT_SHA,"fixed complete mathematical SOURCE and separate verifier")\n'
 x.replace(anchor,after,"fixed complete mathematical SOURCE is not the verifier project",1)
 anchor=' need(type(value["cold_job_id"])is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",value["cold_job_id"])is not None,"known exact unique cold job")\n'
 x.replace(anchor,anchor+' need(type(value["preparation_source_job_id"])is str and re.fullmatch(r"[0-9a-f]+-[0-9a-f]+-[0-9a-f]+",value["preparation_source_job_id"])is not None,"known actual new preparation-source job")\n',"unknown preparation SOURCE cannot release execution",1)
 x.replace('for key in("cold_terminal_sha256","chain_sha256","pair_report_sha256","native_sha256","source_controls_sha256","tool_build_sha256"):',
  'for key in("cold_terminal_sha256","chain_sha256","pair_report_sha256","native_sha256","source_controls_sha256","tool_build_sha256","preparation_source_report_sha256","preparation_source_terminal_sha256"):',
  "complete new SOURCE receipts externally pinned",1)
 x.replace(' context=dict(source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,\n',
  ' context=dict(source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,\n  source_verifier_project_sha256=VERIFIER_PROJECT,source_verifier_contract_sha256=VERIFIER_CONTRACT,\n',
  "explicit source callback identity carried into all206 preparation",1)
 anchor='  need(own["source_sha256"]==SOURCE and own["project_sha256"]==PROJECT and own["candidate_contract_sha256"]==CONTRACT,"frozen controller source identity")\n'
 x.replace(anchor,anchor+'  need(own["source_verifier_project_sha256"]==VERIFIER_PROJECT and own["source_verifier_contract_sha256"]==VERIFIER_CONTRACT and own["math_source_report_sha256"]==SOURCE_REPORT_SHA,"complete separate verifier and actual SOURCE identity")\n',"new controller declaration explicitly binds both roles",1)
 x.replace('PREP_CONTROLS/"report.json",PREP_CONTROLS_SHA','PREP_CONTROLS/"report.json",EXECUTION_BINDING["preparation_source_report_sha256"]',"new actual preparation report",1)
 old='  prior_envelope=json.loads(capture(PREP_CONTROLS/"authoritative-terminal-and-output.json",PREP_TERMINAL_SHA))\n  prior_terminal=prior_envelope["status"]\n  need(prior_terminal["job_id"]=="1a264bdd74d-10ced-88e1" and prior_terminal["state"]=="succeeded"\n   and prior_terminal["exit_code"]==0 and prior_terminal["output_complete"] is prior_terminal["output_durable"] is True\n   and prior_envelope["complete_output"]["stdout"]["eof"] is prior_envelope["complete_output"]["stderr"]["eof"] is True\n   and prior_envelope["complete_output"]["stderr"]["size"]==0,"exact actual original76 source terminal and complete output")\n'
 new='  prior_envelope=json.loads(capture(PREP_CONTROLS/"authoritative-terminal-and-output.json",EXECUTION_BINDING["preparation_source_terminal_sha256"]))\n  preparation_source_admission(preparation_source,prior_envelope)\n'
 x.replace(old,new,"only the new actual complete preparation SOURCE releases execution",1)
 x.replace('contract["candidate_project_sha256"]==PROJECT\n   and contract["candidate_contract_sha256"]==CONTRACT',
  'contract["candidate_project_sha256"]==VERIFIER_PROJECT\n   and contract["candidate_contract_sha256"]==VERIFIER_CONTRACT',
  "mode source verifier distinct from physical cold producer",1)
 helper='''def original_tool_object(value):
 if type(value)is dict and "content"in value:
  need(value["isError"]is False and type(value["content"])is list and len(value["content"])==1,"complete original H result envelope")
  item=value["content"][0];need(item["type"]=="text"and type(item["text"])is str,"original JSON text, never rewritten uint64")
  value=json.loads(item["text"])
 need(type(value)is dict,"entire actual H object");return value
def preparation_source_admission(report,envelope):
 need(report["status"]=="PASS_SOURCE_DERIVATIONS_AND_COMPLETE_ORIGINAL76_INPUT_MAPPING_ONLY"
  and report["preparer_sha256"]==PREP_SHA and report["production_source_refusals"]==9
  and report["all_original_case_denominators"]==[26,32,14,4]
  and report["complete_original_driver_and_facade_byte_inverse"]is True
  and report["all_reference_and_probe_files_read"]is True
  and report["all_original_physical_build_predicates_preserved"]is True
  and report["original_source_admission_and_five_reader_mapping_executed"]is True
  and report["minimal_required_source_files"]==11
  and report["native_executed"]is report["Torch_executed"]is report["actual_cold_admission_executed"]is False,
  "entire new source-only preparation report and unchanged original gates")
 terminal=original_tool_object(envelope["status"]);output=original_tool_object(envelope["complete_output"])
 need(terminal["job_id"]==output["job_id"]==EXECUTION_BINDING["preparation_source_job_id"]
  and terminal["state"]=="succeeded"and type(terminal["exit_code"])is int and terminal["exit_code"]==0
  and terminal["output_complete"]is terminal["output_durable"]is terminal["terminal_publication_confirmed"]is True
  and terminal["timed_out"]is terminal["cancelled"]is terminal["automatic_retry"]is False,
  "one exact actual preparation job with durable completed output")
 for channel in("stdout","stderr"):
  row=output[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)
   and row["text"].encode()==raw and row["eof"]is True
   and terminal["log_synced"][channel]is True and terminal["log_truncated"][channel]is False
   and terminal["log_errors"][channel]is None
   and terminal["log_bytes"][channel]["seen"]==terminal["log_bytes"][channel]["stored"]==len(raw),
   "all original preparation terminal and log bytes")
 need(output["stderr"]["size"]==0,"successful preparation has no stderr")
 need(json.loads(output["stdout"]["text"])==report,"the actual H process emitted the entire exact preparation report")
 return True

'''
 x.replace('def replace_option(argv,option,value):\n',helper+'def replace_option(argv,option,value):\n',"explicit actual new SOURCE terminal admission",1)
 x.replace(" need(type(value[\"source_variants\"])is int and value[\"source_variants\"]>0 and type(value[\"source_refusals\"])is int and value[\"source_refusals\"]==2*value[\"source_variants\"],\"known complete original cold control population\")\n"," need(type(value[\"source_variants\"])is int and value[\"source_variants\"]>0 and type(value[\"source_refusals\"])is int and value[\"source_refusals\"]==2*value[\"source_variants\"],\"known complete original cold control population\")\n need(value[\"source_variants\"]==1030 and value[\"source_refusals\"]==2060,\"complete fixed exact1247 mathematical cold source population\")\n","fixed full mathematical cold population; original type/ratio predicates retained",1)
 put(path(execution,"run.py"),x)
 rp=json.loads(original[path(execution,"controller-derivation.json")]);rp["edits"].extend(x.edits);rp["derived_sha256"]=digest(execution,"run.py")
 json_put(path(execution,"controller-derivation.json"),rp,"extend all original single-image controller inverses")
 # Unknown image/job/source reports remain null in the published template and
 # are rejected before controller output. No placeholder is ever admitted.
 unbound=json.loads(original[path(execution,"execution-binding.unbound.json")])
 unbound.update(schema="heptatorch.exact1247.unique-actual-cold-execution-binding.v1",
  source_sha256=basis["source_sha256"],project_sha256=basis["math_project_sha256"],source_contract_sha256=basis["math_contract_sha256"],
  functions=1247,units=units,source_verifier_project_sha256=basis["bridge_project_sha256"],
  source_verifier_contract_sha256=a.expected_bridge_contract_sha256,math_source_report_sha256=a.expected_math_report_sha256,
  preparation_source_report_sha256=None,preparation_source_terminal_sha256=None,preparation_source_job_id=None)
 json_put(path(execution,"execution-binding.unbound.json"),unbound,"complete unbound execution declaration with separate verifier roles")
 x=unit_roles(plain(path(execution,"source_controls.py")))
 for name in("run.py","prepare35.py","controller-derivation.json","execution-binding.unbound.json"):
  x.replace(sha(original[path(execution,name)]),digest(execution,name),"complete newly derived controller input",1)
 # The symbolic source-only witness is never written or used as an actual job.
 x.optional("source_variants=926,source_refusals=1852","source_variants=1030,source_refusals=2060","new mathematical cold population in source-only witness")
 x.optional("source_refusals=1852","source_refusals=2060","new mathematical cold population in source-only witness")
 x.numeric(926,1030,"declared complete mathematical cold control population")
 x.numeric(1852,2060,"declared complete mathematical cold refusal population")
 x.numeric(1851,2059,"one-less refusal mutation for new population")
 anchor='   tool_build=str(B/"source-control-only-tool-build"),tool_build_sha256="8"*64,stack_build=str(B/"source-control-only-stack-build"))\n'
 x.replace(anchor,'   tool_build=str(B/"source-control-only-tool-build"),tool_build_sha256="8"*64,stack_build=str(B/"source-control-only-stack-build"),\n   preparation_source_job_id="a-b-d",preparation_source_report_sha256="a"*64,preparation_source_terminal_sha256="b"*64)\n',"explicit source-only new completion witness roles",1)
 old='  context={k:witness[k]for k in("source_sha256","project_sha256","source_contract_sha256","cold_job_id","cold_terminal_sha256","chain_sha256","native_sha256","build_sha256","source_variants","source_refusals")}\n'
 new='  context={k:witness[k]for k in("source_sha256","project_sha256","source_contract_sha256","source_verifier_project_sha256","source_verifier_contract_sha256","cold_job_id","cold_terminal_sha256","chain_sha256","native_sha256","build_sha256","source_variants","source_refusals")}\n'
 x.replace(old,new,"same exact source verifier roles passed into full206 binder",1)
 old='  need(current_functions["original76_admission"]==original_functions["original76_admission"].replace(\'report["functions"]==1177\',\'report["functions"]==1247\'),"entire original76 denominator/source/EOF predicates apart from actual count role")\n'
 new='  need(current_functions["original76_admission"]==original_functions["original76_admission"].replace(\'report["functions"]==1177\',\'report["functions"]==1247\').replace(\'report["native_units"]==24\',\'report["native_units"]=='+str(units)+'\'),"entire original76 denominator/source/EOF predicates apart from actual count roles")\n'
 x.replace(old,new,"preserve full original admission with explicitly observed compiler census",1)
 extra='''  # Additional source identities must not be confused with the cold identities.
  for label,key,value in(
   ("verifier-as-cold-project","project_sha256",run.VERIFIER_PROJECT),
   ("verifier-as-cold-contract","source_contract_sha256",run.VERIFIER_CONTRACT),
   ("cold-as-verifier-project","source_verifier_project_sha256",run.PROJECT),
   ("cold-as-verifier-contract","source_verifier_contract_sha256",run.CONTRACT),
   ("wrong-source-report","math_source_report_sha256","0"*64),
   ("unknown-preparation-job","preparation_source_job_id",None),
   ("unknown-preparation-report","preparation_source_report_sha256",None),
   ("unknown-preparation-terminal","preparation_source_terminal_sha256",None)):
   bad=copy.deepcopy(witness);bad[key]=value;refused("separate-actual-source-"+label,lambda b=bad:run.admit_execution_binding(b),rows)
  bad=copy.deepcopy(witness);bad["source_variants"]-=1;bad["source_refusals"]-=2
  refused("different-full-source-population-with-same-twofold-ratio",lambda b=bad:run.admit_execution_binding(b),rows)
'''
 x.replace('  need("torch"not in sys.modules,"no Torch in source controls")\n',extra+'  need("torch"not in sys.modules,"no Torch in source controls")\n',"new actual role-separation refusal controls, all old88 retained",1)
 put(path(execution,"source_controls.py"),x)
 readme(execution)
 # All local and cross-directory input hashes are regenerated from whole bytes.
 value=json.loads(original[path(execution,"source-contract.json")])
 value.update(schema="heptatorch.exact1247-original35-single-image-execution-source.v1",
  source_sha256=basis["source_sha256"],project_sha256=basis["math_project_sha256"],candidate_contract_sha256=basis["math_contract_sha256"],
  source_verifier_project_sha256=basis["bridge_project_sha256"],source_verifier_contract_sha256=a.expected_bridge_contract_sha256,
  math_source_report_sha256=a.expected_math_report_sha256,functions=1247,units=units,
  actual_source_refusals=None,source_controls_execution_required=True,old88_controls_retained=True,added_identity_refusals=8,added_exact_source_population_refusals=1)
 value["inputs"]={name:digest(execution,name)for name in value["inputs"]}
 dependencies={}
 for spelling,pin in value["dependencies"].items():
  rel=Path(spelling).relative_to(T).as_posix()if Path(spelling).is_relative_to(T)else None
  if rel in original:dependencies[str(T/destination(rel))]=sha(generated[destination(rel)])
  elif spelling==str(T/"integrated_activation1217_common_inputs_v2/project.py"):
   dependencies[str(T/"softmax_exact_f32_v2/project.py")]=basis["math_project_sha256"]
  elif spelling==str(T/"integrated_activation1217_common_inputs_v2/source-contract.json"):
   dependencies[str(T/"softmax_exact_f32_v2/source-contract.json")]=basis["math_contract_sha256"]
  else:
   # Preserve old SOURCE evidence as historical input provenance, but none of
   # these files is consulted as the new preparation's execution permission.
   dependencies[spelling]=pin
 dependencies[str(bridge_path/"project.py")]=basis["bridge_project_sha256"]
 dependencies[str(bridge_path/"source-contract.json")]=a.expected_bridge_contract_sha256
 dependencies[str(bridge.SOURCE_OUT/"report.json")]=a.expected_math_report_sha256
 value["dependencies"]=dependencies
 json_put(path(execution,"source-contract.json"),value,"whole exact1247 controller declaration without any native identity")
 # Derive the original nine-control preparation checker whole-file, retaining
 # its original24-role facade-source fixture (not the new native unit count).
 checker_basis=basis["original76_checker"];checker_raw=read(Path(checker_basis["path"]),checker_basis["sha256"])
 checker=Edit(checker_raw)
 checker.replace('original76_activation1217_common_v1/prepare.py',dirs[prep76]+"/prepare.py","actual new original76 preparer",1)
 checker.replace("ee4fec350c30327586bef6f7a060f007d4ce692defb15f93fd36eda20baca2b3",digest(prep76,"prepare.py"),"whole new preparation producer",1)
 checker.replace('common1217-original76-preparation-source-controls-v1','exact1247-original76-preparation-source-controls-v2',"fresh actual source-only evidence directory",1)
 checker_source=checker.finish();compile(checker_source,"check-original76.py","exec",dont_inherit=True,optimize=0)
 need(set(generated)=={destination(x)for x in original},"all and only the56 original production roles derived")
 for relative,raw in generated.items():
  if relative.endswith(".py"):compile(raw,str(T/relative),"exec",dont_inherit=True,optimize=0)
 # Entire unchanged gate/reader/comparator files, not selected assertions.
 preserved=[path(mode,n)for n in("gate.py","qualify.py","read_record.py","source_controls.py","source_protocol.py")]
 preserved += [path(execution,"replay_input4_case3.py"),path(execution,"case3-reader-derivation.json")]
 preserved += [path(resources,n)for n in("patch_adapter1173.template.py","source_controls.py","marker_controls.py","physical_controls.py",
  "original-marker_proof.py","original-owner-state.py","original-patch_adapter.py","original-prepare.py","binder-parent.py")]
 for relative in preserved:need(generated[destination(relative)]==original[relative],"entire original gate or source model unchanged: "+relative)
 def functions(raw):
  text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 for name in("derive_driver","derive_facade","stable","load","inverse"):
  need(functions(generated[dirs[prep76]+"/prepare.py"])[name]==functions(original[path(prep76,"prepare.py")])[name],"whole original76 derivation/physical predicate "+name)
 old_run_functions=functions(original[path(execution,"run.py")]);new_run_functions=functions(generated[dirs[execution]+"/run.py"])
 for name in("terminal_admission","targeted_argv","replace_option"):
  need(new_run_functions[name]==old_run_functions[name],"entire unchanged control predicate "+name)
 # Re-execute the fixed complete relation on actual sealed HIA and canonical800.
 marker_namespace=dict(__name__="exact1247_original_marker_source_preflight",__file__=str(T/dirs[resources]/"marker_proof1173.template.py"))
 exec(compile(generated[dirs[resources]+"/marker_proof1173.template.py"],marker_namespace["__file__"],"exec",dont_inherit=True,optimize=0),marker_namespace)
 actual=read(bridge.SOURCE_OUT/"sealed/aggregate.hepta",basis["source_sha256"])
 canonical=read(bridge.SOURCE_OUT/"sealed/canonical800.hepta",bridge.CANONICAL)
 marker_relation=marker_namespace["verify_source"](marker_namespace["functions"](actual),marker_namespace["functions"](canonical))
 need(marker_relation["functions"]==1247 and marker_relation["source_sha256"]==basis["source_sha256"],"same actual complete marker source relation")
 metadata=dict(schema="heptatorch.exact1247.original35-all-source-byte-inverse.v1",basis_sha256=BASIS,
  actual_source_report_sha256=a.expected_math_report_sha256,actual_source_job_id=basis["source_job_id"],
  source_sha256=basis["source_sha256"],functions=1247,compiler_units=units,
  mathematical_project_sha256=basis["math_project_sha256"],mathematical_contract_sha256=basis["math_contract_sha256"],
  verifier_project_sha256=basis["bridge_project_sha256"],verifier_contract_sha256=a.expected_bridge_contract_sha256,
  files=records,checker=dict(original_path=checker_basis["path"],original_sha256=sha(checker_raw),derived_sha256=sha(checker_source),edits=checker.edits,whole_file_byte_inverse=True),
  all_original_denominators=basis["unchanged_denominators"],all_original_source_checks_pending_actual_execution=True,
  original_reference_gate_files_unchanged=preserved,native_executed=False,Torch_executed=False,cold_started=False)
 for relative,raw in original.items():
  target=a.output/"original-production"/relative;write(target,raw);target.chmod(modes[relative])
 for relative,raw in generated.items():write(T/relative,raw)
 checker_path=HERE/"check_original76.py";write(checker_path,checker_source)
 write(a.output/"whole-identity-derivation.json",enc(metadata))
 write(a.output/"marker-source-relation.json",enc(marker_relation))
 # The actual derived mode producer must reproduce the whole new declaration.
 mode_project=load(T/dirs[mode]/"project.py",digest(mode,"project.py"),"exact1247_actual_mode_declaration")
 need(mode_project.expected_contract()==json.loads(generated[dirs[mode]+"/source-contract.json"]),"actual mode producer recomputes the whole same contract")
 for relative,pin in basis["original_files"].items():need(read(T/relative,pin)==original[relative] and stat.S_IMODE((T/relative).stat().st_mode)==modes[relative],"all frozen originals unchanged")
 for relative,raw in generated.items():need(read(T/relative,sha(raw))==raw,"all complete derived physical source bytes")
 need("torch"not in sys.modules,"no Torch import or native execution")
 report=dict(status="PREPARED_EXACT1247_ALL56_ORIGINAL35_MODE_SOURCES_AND_COMPLETE_INVERSES_ONLY",
  source_sha256=basis["source_sha256"],functions=1247,compiler_units=units,
  math_project_sha256=basis["math_project_sha256"],math_contract_sha256=basis["math_contract_sha256"],
  verifier_project_sha256=basis["bridge_project_sha256"],verifier_contract_sha256=a.expected_bridge_contract_sha256,
  actual_math_source_report_sha256=a.expected_math_report_sha256,production_files=len(generated),
  whole_original_files_recovered=len(records),directories=dirs,
  complete_identity_derivation_sha256=sha(enc(metadata)),preparation_checker=str(checker_path),preparation_checker_sha256=sha(checker_source),
  source_contracts={new+"/"+("template-contract.json"if old in(dtype,resources)else"source-contract.json"):digest(old,"template-contract.json"if old in(dtype,resources)else"source-contract.json")for old,new in dirs.items()},
  unchanged_original_denominators=basis["unchanged_denominators"],original_gate_or_comparator_files_kept_whole=len(preserved),
  fixed_marker_complete_source_relation_passed=True,source_controls_executed=False,
  actual_cold_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 write(a.output/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 for name in("expected-self-sha256","expected-bridge-contract-sha256","expected-math-report-sha256"):parser.add_argument("--"+name,required=True)
 parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 try:main(args)
 except BaseException:
  if args.output.exists():write(args.output/"failure.json",enc(dict(status="FAIL_SOURCE_DERIVATION",traceback=traceback.format_exc(),native_executed=False,cold_started=False)))
  raise
