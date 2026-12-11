#!/usr/bin/env python3
"""Compose exact Expm/preserve82 kernels over final1177 and invert every source byte."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_view_saved"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT_PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
PARENT_CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
SOURCE="7ecf8c4408813f9c2e06aa2282ba2b394656a5b5b6c7d447680c548e39c82bfe"
PARENT_FUNCTIONS,FUNCTIONS=1177,1186
WIRE,GRAPH=65561,82
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
COMMON="c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214"
COMPONENTS={
 "expm1":dict(directory="expm1_f32",source_sha256="c3885f106d3e7e422d48cd87587b8cc3ce7a32bbeede629135727d06ec78a3bf",
  project_sha256="a1053cb82672cc09ca66400d7f703757bb3a58222a914d36733bdd7c79ef4a14",
  contract_sha256="42ca3e7adbaa5119cd96f9f2a6a1293a5cf36d8e50f28cadfa6128ae71163fbe"),
 "preserve":dict(directory="expm1_f32_preserve",source_sha256="649ecc98f4077218d774096e7860e5e7669db6ade4c4a55d2478d9b01177ffdb",
  project_sha256="2c4994f783be7e3fce251e26814806b73e670e893b81f5b21cce56fdfe507214",
  contract_sha256="e63dcefb89d558aac18adbea29ee58d117e1a4590cb42d26b0a88aa9b4f2c43e")
}
RENAMED={"unary":"expm1_previous_unary","partial_apply_node":"expm1_previous_apply_node",
 "to_original_incoming_describe":"expm1_previous_incoming_describe"}
TARGET="scalar_previous_incoming_mark_preserve_targets"
CHANGED=set(RENAMED)|{"record_body","gradient_direct",TARGET}
ADDED=set(RENAMED.values())|{"native_expm1_word","native_expm1_gradient_word","native_f32_expm1",
 "native_f32_expm1_backward","native_expm1_incoming_layout","native_expm1_gradient_priority"}
KERNELS=("unary.hepta","words.hepta","forward.hepta","backward.hepta","layout.hepta","priority.hepta")
MATH_ROOTS=("native_expm1_word","native_expm1_gradient_word","native_expm1_incoming_layout","native_expm1_gradient_priority")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LOCAL=("project.py","source_controls.py","source-controls-derivation.json","marker_model.py","model-derivation.json","generic_preflight.py","preflight.py","seal.py",
 "framework-derivation.json","changes.json","ancestor-inputs.json","dependency-bodies.json","README.md",
 *KERNELS,*("before/"+n+".hepta" for n in sorted(CHANGED)),
 *("after/"+RENAMED.get(n,n)+".hepta" for n in sorted(CHANGED)))
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise ValueError("Integrated Expm1186 source: "+m)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,
  "canonical complete single-link input: "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and len(raw)==a.st_size and (expected is None or sha(raw)==expected),"stable complete source identity: "+str(path))
 return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT)
 return module(path/"project.py",PARENT_PROJECT,"expm1186_complete_final1177_parent")
def parent_module():return base()
def extension(kind):
 need(kind in COMPONENTS,"one complete Expm component")
 row=COMPONENTS[kind];path=RUNTIME/row["directory"];read(path/"source-contract.json",row["contract_sha256"])
 p=module(path/"project.py",row["project_sha256"],"expm1186_original_"+kind)
 need(p.source_sha256()==row["source_sha256"] and p.FUNCTIONS==1104,"complete independent1104 component")
 return p
def component(kind):return extension(kind) if kind in COMPONENTS else base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def calls(raw):return set(n.decode() for n in re.findall(rb'"function":"([^"]+)"',raw))
def function_count():return FUNCTIONS
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete source splice")
 return raw.replace(before,after,1)
replace=once
def kernel_bytes():
 original=extension("expm1");locked=original.contract();parts=[]
 need(original.KERNELS==KERNELS and original.ADDED==ADDED and original.RENAMED==RENAMED,"entire component kernel domain")
 for name in KERNELS:
  raw=read(HERE/name);need(raw==original.read(original.HERE/name,locked["kernel_files"][name]),"whole frozen kernel file: "+name)
  parts.append(raw)
 raw=b"".join(parts)
 need(raw==original.kernel_bytes(),"complete original ordered native suffix")
 return raw
def changes():
 value=json.loads(read(HERE/"changes.json"));expected=set(CHANGED)
 need(isinstance(value,list) and len(value)==6 and {r["function"] for r in value}==expected,"all six complete integration bodies")
 expm=extension("expm1");preserve=extension("preserve");seen=set()
 for row in value:
  need(set(row)=={"function","candidate_name","before_sha256","after_sha256","before_bytes","after_bytes"},"complete change record")
  name=row["function"];target=RENAMED.get(name,name);need(name not in seen and row["candidate_name"]==target,"unique exact alias target")
  seen.add(name);before=read(HERE/"before"/(name+".hepta"),row["before_sha256"]);after=read(HERE/"after"/(target+".hepta"),row["after_sha256"])
  need(len(before)==row["before_bytes"] and len(after)==row["after_bytes"],"full body extent")
  actual_name,expected_body=(name,preserve.patch_body(before,flexible=True)) if name==TARGET else expm.integrate_body(name,before,flexible=True)
  need(actual_name==target and after==expected_body,"only complete original component transformation")
  need(list(bodies(ENVELOPE+before))==[name] and list(bodies(ENVELOPE+after))==[target],"whole function boundaries")
 return value
def construct(parent):
 need(sha(parent)==PARENT,"complete frozen final1177 parent")
 old=bodies(parent);need(len(old)==PARENT_FUNCTIONS and ENVELOPE+b"".join(old.values())==parent,"complete ordered parent functions")
 need(not(set(old)&ADDED) and b'{"value":65561}' not in parent,"unused Expm symbols and public selector")
 kernels=kernel_bytes();new=bodies(kernels,False)
 need(len(new)==9 and set(new)==set(RENAMED)|(ADDED-set(RENAMED.values())),"exact nine native suffix bodies")
 candidate=parent
 for row in changes():
  n=row["function"];before=read(HERE/"before"/(n+".hepta"));after=read(HERE/"after"/(row["candidate_name"]+".hepta"))
  need(old[n]==before,"the actual executing complete predecessor function")
  candidate=once(candidate,before,after)
 candidate+=kernels;actual=bodies(candidate)
 need(len(actual)==FUNCTIONS and set(actual)==set(old)|ADDED,"exact1186 complete native domain")
 need(list(actual)==[RENAMED.get(n,n) for n in old]+list(new),"all original and suffix function order")
 need({n for n in old if actual[n]!=old[n]}==CHANGED,"only six current public integration functions differ")
 for n,alias in RENAMED.items():
  need(actual[alias]==once(old[n],("fn "+n+"(").encode(),("fn "+alias+"(").encode()),"entire current dispatcher and ownership semantics preserved")
 for n in base().CHANGED:need(actual[n]==old[n],"all four final Saved and explicit grad_fn bodies unchanged")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"unchanged support ABI domain")
 need(sha(candidate)==SOURCE,"entire integrated candidate source")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire candidate identity before inverse")
 kernels=kernel_bytes();need(candidate.endswith(kernels),"complete ordered component suffix")
 parent=candidate[:-len(kernels)]
 for row in reversed(changes()):
  parent=once(parent,read(HERE/"after"/(row["candidate_name"]+".hepta")),read(HERE/"before"/(row["function"]+".hepta")))
 need(sha(parent)==PARENT and construct(parent)==candidate,"whole final1177 inverse and independent reconstruction")
 return parent
def common_parent(parent):
 records=json.loads(read(HERE/"ancestor-inputs.json"))
 need(isinstance(records,list) and len(records)==10,"all ten complete parent inverses")
 current=parent;p=base();proof=[]
 for index,row in enumerate(records):
  need(set(row)=={"directory","source_sha256","project_sha256","contract_sha256"},"complete ancestor identity")
  previous=p.recover_parent(current);prior=p.base()
  need(prior.HERE==RUNTIME/row["directory"],"exact next ancestor directory")
  read(prior.HERE/"project.py",row["project_sha256"]);read(prior.HERE/"source-contract.json",row["contract_sha256"])
  need(sha(previous)==prior.source_sha256()==row["source_sha256"],"complete actual source inverse at ancestor"+str(index))
  proof.append(dict(row));current=previous;p=prior
 need(sha(current)==COMMON and p.HERE.name=="integrated_activation1083","complete common1083 restored")
 return current,proof
def standalone_source(parent):
 common,ancestry=common_parent(parent);expm=extension("expm1");preserve=extension("preserve");celu=expm.base()
 need(celu.PARENT==COMMON,"one exact common component ancestry")
 celu_source=celu.apply_extension(common)
 need(sha(celu_source)==expm.PARENT and celu.recover_parent(celu_source)==common,"entire independent CELU1095 bytes")
 old=expm.apply_extension(celu_source)
 need(sha(old)==preserve.PARENT and expm.recover_parent(old)==celu_source,"entire original Expm1104 byte inverse")
 actual=preserve.apply_extension(old)
 need(sha(actual)==COMPONENTS["preserve"]["source_sha256"] and preserve.recover_parent(actual)==old,"entire repaired1104 byte inverse")
 return actual,dict(common_parent_sha256=COMMON,parent_inverse_chain=ancestry,
  independent_celu_source_sha256=sha(celu_source),independent_expm_source_sha256=sha(old),independent_preserve_source_sha256=sha(actual))
def dependency_closure(candidate,standalone):
 actual,old=bodies(candidate),bodies(standalone);pending=list(MATH_ROOTS);seen=set()
 while pending:
  name=pending.pop()
  if name in seen:continue
  need(name in actual and name in old,"all numerical/layout dependency targets present")
  need(actual[name]==old[name],"complete original numerical/layout dependency body: "+name)
  seen.add(name);pending.extend(calls(actual[name])-seen)
 result={n:sha(actual[n]) for n in sorted(seen)}
 need(result==json.loads(read(HERE/"dependency-bodies.json")),"complete declared dependency closure")
 return result
def generic_parse(candidate):
 read(RUNTIME/"build.py",BUILDER);read(RUNTIME/"partition.py",PARTITION)
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1186 obey the unchanged original parser limits")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def expected_contract():
 return dict(schema="heptatorch.integrated1186-expm1.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,
  parent_contract_sha256=PARENT_CONTRACT,parent_functions=PARENT_FUNCTIONS,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  operation=dict(command=3,wire=WIRE,graph=GRAPH),components=COMPONENTS,
  changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),previous_dispatch_aliases=RENAMED,
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},
  original_builder_sha256=BUILDER,original_partition_sha256=PARTITION,original_compiler_sha256=COMPILER,
  original_parameter_limit=16,shared_preserve_graph82_added=True,original_full_predicate_retained=True,
  control_framework_revision=2,complete_original_control_framework_inverse_required=True,
  complete_current_dispatchers_preserved=True,all_final_saved_and_explicit_gradfn_bodies_unchanged=True,
  all_independent_expm_kernels_exact=True,complete_final1177_and_independent1104_inverses_required=True,
  standalone_native_qualification_transferred=False,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed unoptimized CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(value==expected_contract(),"exact complete source contract, no missing or unknown fields")
 return value
def source_sha256():return contract()["source_sha256"]
def verify_framework(watched):
 value=json.loads(read(HERE/"framework-derivation.json"))
 need(set(value)=={"schema","files"} and value["schema"]=="heptatorch.expm1186.complete-framework-inverse.v1","complete framework derivation")
 need(set(value["files"])=={"generic_preflight.py","preflight.py","seal.py"},"all three frozen framework programs")
 for name,row in value["files"].items():
  need(set(row)=={"origin","original_sha256","derived_sha256","edits"},"all framework provenance fields")
  before=read(RUNTIME/row["origin"],row["original_sha256"]);after=read(HERE/name,row["derived_sha256"]);forward=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"single explicit framework change")
   forward=once(forward,edit["before"].encode(),edit["after"].encode())
  need(forward==after,"whole original framework plus exact source metadata edits")
  inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"complete original framework byte inverse")
  watched[RUNTIME/row["origin"]]=before;watched[HERE/name]=after
 return value
def verify_model(watched):
 row=json.loads(read(HERE/"model-derivation.json"))
 need(set(row)=={"schema","origin","original_sha256","derived_sha256","edits"} and row["schema"]=="heptatorch.expm1186.complete-marker-model-inverse.v1","complete original marker-model derivation")
 need(row["origin"]=="expm1_f32_preserve/semantic_model.py" and row["original_sha256"]=="56d9bbea10ea532d25c1caf5d8bf57659b8776503d781f834cf98dd99bbb5b77","fixed full original executed marker model")
 before=read(RUNTIME/row["origin"],row["original_sha256"]);after=read(HERE/"marker_model.py",row["derived_sha256"]);forward=before
 for edit in row["edits"]:
  need(set(edit)=={"before","after","count"} and edit["count"]==1,"one explicit marker observer identity edit")
  forward=once(forward,edit["before"].encode(),edit["after"].encode())
 need(forward==after,"full marker observer plus declared identity edits")
 inverse=after
 for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
 need(inverse==before,"entire original marker model byte inverse")
 watched[RUNTIME/row["origin"]]=before;watched[HERE/"marker_model.py"]=after
 return row
def verify_control_derivation(watched):
 value=json.loads(read(HERE/"source-controls-derivation.json"))
 need(set(value)=={"schema","origin_directory","original_contract_sha256","candidate_source_sha256","files"} and
  value["schema"]=="heptatorch.expm1186.complete-control-framework-inverse.v2","complete control-framework provenance")
 need(value["origin_directory"]=="integrated_activation1186_expm1" and
  value["original_contract_sha256"]=="9b453cbcb8745e6a5c654eb5aa3254597c2078f1641f1e8cd4e75328b89c88b9" and
  value["candidate_source_sha256"]==SOURCE,"fixed original source/control identities")
 origin=RUNTIME/value["origin_directory"];contract_raw=read(origin/"source-contract.json",value["original_contract_sha256"])
 locked=json.loads(contract_raw);watched[origin/"source-contract.json"]=contract_raw
 need(locked["source_sha256"]==SOURCE and locked["functions"]==FUNCTIONS,"unchanged complete HIA source")
 need(set(value["files"])=={"project.py","source_controls.py","README.md"},"only declared verification and documentation changes")
 need(set(LOCAL)==set(locked["local_inputs"])|{"source-controls-derivation.json"},"all original local input roles retained")
 for name,row in value["files"].items():
  need(set(row)=={"original_sha256","derived_sha256","edits"} and row["original_sha256"]==locked["local_inputs"][name],
   "complete original verification program identity")
  before=read(origin/name,row["original_sha256"]);after=read(HERE/name,row["derived_sha256"]);forward=before
  need(isinstance(row["edits"],list) and row["edits"],"explicit nonempty verification-only changes")
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"one complete declared verification edit")
   forward=once(forward,edit["before"].encode(),edit["after"].encode())
  need(forward==after,"whole original verification program plus declared changes")
  inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"complete original verification byte inverse")
  watched[origin/name]=before;watched[HERE/name]=after
 for name,pin in locked["local_inputs"].items():
  if name not in value["files"]:
   before=read(origin/name,pin);after=read(HERE/name,pin)
   need(after==before,"all original kernels, provenance and executable frameworks unchanged")
   watched[origin/name]=before;watched[HERE/name]=after
 return value
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one complete actual source repository");value=contract();watched={}
 def add(path,raw):
  need(path not in watched or watched[path]==raw,"one complete physical source identity")
  watched[path]=raw
 for p in (base(),extension("preserve")):
  for path,raw in p.verify_inputs().items():add(path,raw)
 for name,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):add(RUNTIME/PARENT_DIRECTORY/name,read(RUNTIME/PARENT_DIRECTORY/name,pin))
 for row in COMPONENTS.values():
  for name,pin in (("project.py",row["project_sha256"]),("source-contract.json",row["contract_sha256"])):
   path=RUNTIME/row["directory"]/name;add(path,read(path,pin))
 for n,pin in value["local_inputs"].items():
  rel=PurePosixPath(n)
  need(str(rel)==n and not rel.is_absolute() and not {"",".",".."}&set(rel.parts) and "\\" not in n,"canonical local source role")
  add(HERE/n,read(HERE/n,pin))
 add(HERE/"source-contract.json",read(HERE/"source-contract.json"))
 signatures({},watched);verify_framework(watched);verify_model(watched);verify_control_derivation(watched)
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"whole declared integrated1186 source");return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete final1177 source directions")
 need(sha(candidate)==source_sha256(),"whole bound candidate")
 parsed=generic_parse(candidate);standalone,proof=standalone_source(parent)
 raw=bodies(candidate);original=bodies(standalone)
 for n,body in bodies(kernel_bytes(),False).items():need(raw[n]==body==original[n],"all nine independently sealed kernel functions")
 dependencies=dependency_closure(candidate,standalone)
 return dict(schema="heptatorch.integrated1186-expm1.complete-source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=SOURCE,functions=FUNCTIONS,blocks=parsed["blocks"],parent_source_sha256=PARENT,
  parent_functions=PARENT_FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
  unchanged_parent_functions=1171,complete_parent_byte_inverse=True,standalone_component_proof=proof,
  complete_independent_component_inverse=True,complete_numerical_and_layout_dependency_sha256=dependencies,
  all_current_dispatchers_preserved_under_exact_alias=True,all_final_saved_and_explicit_gradfn_bodies_unchanged=True,
  original_support_ABI_and_global_SSA_verified=True,all_original_parameters_limits_unchanged=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"whole fixed858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"whole final1177 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"whole physical source bound")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"complete final1177 to original800 inverse")
 proof=verify_parent(parent,candidate)
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete source bytes unchanged")
 proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();watched=verify_inputs();parent=read(a.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_parent(parent,candidate);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(candidate)
 (a.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 need(all(read(p)==raw for p,raw in watched.items()),"all projection source inputs unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=SOURCE,functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
