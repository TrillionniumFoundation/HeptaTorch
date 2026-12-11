#!/usr/bin/env python3
"""Independent Saved-output Tensor aliases sharing one actual SoftmaxBackward node."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="softmin_f32"
PARENT="c311c0fba0479fcb569efd547c60dc80ebc2eff3d735173190e0e38ec8452897"
PARENT_PROJECT="d3444d6e1bbecc133462609f7f383cdfde91ff1bf2d396ef54715b102f3cf546"
PARENT_CONTRACT="0db5f458a12bf3e48cd91cc29e16fb79d0091dca0cfe6eca90cc20c1a3b19d53"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_FUNCTIONS=1179
FUNCTIONS=1186
WIRE=107
RESERVED_GRAPH=84
KERNELS=("origin.hepta","unpack.hepta","getter.hepta","saved_get.hepta","backward_root.hepta","route.hepta","retained.hepta",)
LOCAL=("project.py","seal.py","source_controls.py","source_model.py","README.md",
 "generic_preflight.py","framework-original/generic_preflight.py","native-framework-derivation.json",
 "framework-original/project.py","project-framework-derivation.json","framework-original/unpack_saved.hepta","unpack-derivation.json",
 "reference/probe.py","reference/cases.json","reference/source-contract.json","reference/observations.json",
 "framework-original/seal.py","framework-original/source_controls.py","framework-original/source_model-v1.py",
 "seal-framework-derivation.json","source-controls-framework-derivation.json","source-model-derivation.json")
RENAMED={"binary_saved_get":"softmin_output_previous_saved_get","history_route_new_edges":"softmin_output_previous_route_new_edges","history_backward_root":"softmin_output_previous_backward_root","retained_enable":"softmin_output_previous_retained_enable"}
ADDED={"softmin_output_previous_saved_get","softmin_output_previous_route_new_edges","softmin_output_previous_backward_root","softmin_output_previous_retained_enable","native_softmin_saved_alias_origin","native_softmin_saved_result_unpack","native_softmin_saved_result_get"}
CHANGED=set(RENAMED)
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,
  "canonical complete single-link source: "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z)and len(raw)==a.st_size and(expected is None or sha(raw)==expected),"stable entire source: "+str(path))
 return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 read(RUNTIME/PARENT_DIRECTORY/"source-contract.json",PARENT_CONTRACT)
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"softmin_saved_output_exact_softmin1179_parent")
def parent_module():return base()
def function_count():return FUNCTIONS
def source_sha256():return contract()["source_sha256"]
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):
 starts=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]",raw))
 need(starts and raw[:starts[0].start()]==(ENVELOPE if aggregate else b""),"entire expected HIA envelope")
 rows={}
 for i,m in enumerate(starts):
  name=m[1].decode();body=raw[m.start():starts[i+1].start()if i+1<len(starts)else len(raw)]
  need(name not in rows and body.endswith(b"end\n"),"unique complete HIA body")
  rows[name]=body
 return rows
def functions(raw):return bodies(raw)
def calls(raw):return set(n.decode()for n in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one full exact source site")
 return raw.replace(before,after,1)
def rename(body,old,new):return once(body,("fn "+old+"(").encode(),("fn "+new+"(").encode())
def kernel_bytes():
 c=contract();return b"".join(read(HERE/n,c["kernel_files"][n])for n in KERNELS)
def expected_contract(source):
 return dict(schema="heptatorch.softmax-output-saved-alias.source-contract.v1",parent_source_sha256=PARENT,parent_functions=PARENT_FUNCTIONS,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,source_sha256=source,
  candidate_source_sha256=source,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  operation=dict(command=107,saved_result_selector=2,original_command_envelope_unchanged=True),
  graph_semantics=dict(actual_math_graphs=[20,6],internal_tensor_alias_graph=84,
   tensor_alias_is_not_a_math_backward_node=True,one_shared_private_SoftmaxBackward=True,
   original_Saved_handle_transferred_not_recreated=True,Saved_output_descriptor_offset=296,
   distinct_public_tensor_per_lookup=True,shared_Storage_and_Version=True,
   original_retained_weak_target_last_registration=True,synthetic_SoftminBackward=False),
  kernel_files={n:sha(read(HERE/n))for n in KERNELS},local_inputs={n:sha(read(HERE/n))for n in LOCAL},
  changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
  all_existing_math_gradient_and_saved_audit_bodies_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False)

def contract():
 need(__debug__ and not sys.flags.optimize,"all original source assertions enabled")
 value=json.loads(read(HERE/"source-contract.json"))
 source=value["source_sha256"]
 need(type(source)is str and re.fullmatch("[0-9a-f]{64}",source)is not None and source not in(PARENT,"0"*64),
  "one exact distinct complete source digest")
 need(value==expected_contract(source),"all complete source contract fields and current full source bytes")
 return value
def verify_framework():
 rows=[]
 for derivative,origin,destination,snapshot,pin in (
  ("native-framework-derivation.json","softmin_f32/generic_preflight.py","generic_preflight.py","framework-original/generic_preflight.py",
   "25b03762936efb0fab518486d67a99285649afaf6c9bee09422d6760a87d1d7b"),
  ("project-framework-derivation.json","softmin_f32/project.py","project.py","framework-original/project.py",PARENT_PROJECT),
  ("seal-framework-derivation.json","softmin_f32/seal.py","seal.py","framework-original/seal.py",
   "6ec675dddae3f63cddd2120d969cde5088784da494da82f1af690b43a2954613"),
  ("source-controls-framework-derivation.json","softmin_f32/source_controls.py","source_controls.py","framework-original/source_controls.py",
   "83a0ab7cf3259612a04e999513cb6a31cca03a714a5107f9fba0eb08bce6b8a9")):
  row=json.loads(read(HERE/derivative))
  need(set(row)=={"schema","origin","original_sha256","derived_sha256","edits"} and
   row["schema"]=="heptatorch.softmax-output-saved-alias.whole-framework-inverse.v1" and
   row["origin"]==origin and row["original_sha256"]==pin,"complete framework origin")
  before=read(RUNTIME/origin,pin);need(read(HERE/snapshot)==before,"entire unchanged original framework")
  after=read(HERE/destination,row["derived_sha256"]);expected=before
  for e in row["edits"]:
   need(set(e)=={"before","after","count"}and e["count"]==1,"one exact whole-source edit")
   expected=once(expected,e["before"].encode(),e["after"].encode())
  need(expected==after,"entire framework reconstruction")
  inverse=after
  for e in reversed(row["edits"]):inverse=once(inverse,e["after"].encode(),e["before"].encode())
  need(inverse==before,"entire original framework inverse");rows.append(row)
 before=read(HERE/"framework-original/unpack_saved.hepta","d3bd6d925f8ac15e15137a16757173a0eafa3eb36aea7c514d7394a897e06031")
 after=read(HERE/"unpack.hepta")
 unpack=json.loads(read(HERE/"unpack-derivation.json"))
 need(set(unpack)=={"schema","original_sha256","derived_sha256","original","derived","transform"} and
  unpack["schema"]=="heptatorch.softmax-output-saved-alias.unpack-whole-byte-derivation.v1" and
  unpack["original"].encode()==before and unpack["derived"].encode()==after and
  unpack["original_sha256"]==sha(before) and unpack["derived_sha256"]==sha(after) and
  unpack["transform"]=="actual-internal-saved-row;requires-one;thread-shared-origin;record-transparent84" and
  derive_unpack(before)==after,"entire actual Saved unpack body with explicit requires and shared graph")
 model_change=json.loads(read(HERE/"source-model-derivation.json"))
 need(set(model_change)=={"schema","original_sha256","derived_sha256","original_file","derived_file","edits",
  "original_failed_job","intermediate_pass_job","HIA_source_unchanged"} and
  model_change["schema"]=="heptatorch.softmax-output-saved-alias.control-model-corrections.v1" and
  model_change["original_file"]=="framework-original/source_model-v1.py" and model_change["derived_file"]=="source_model.py" and
  model_change["original_sha256"]=="ad7758c4b76ff5bb514af04f16526c382d35d423feaeeb10cdee5ae5cd80e65d" and
  model_change["original_failed_job"]=="1a264276fb6-10ced-7f66" and model_change["intermediate_pass_job"]=="1a2642accfa-10ced-7fbb" and
  model_change["HIA_source_unchanged"]is True,"explicit preserved parser failure and source-model correction")
 model_before=read(HERE/model_change["original_file"],model_change["original_sha256"])
 model_after=read(HERE/model_change["derived_file"],model_change["derived_sha256"]);forward=model_before
 for e in model_change["edits"]:
  need(set(e)=={"before","after","count"}and e["count"]==1,"single source-model edit")
  forward=once(forward,e["before"].encode(),e["after"].encode())
 need(forward==model_after,"whole source-model forward correction")
 inverse=model_after
 for e in reversed(model_change["edits"]):inverse=once(inverse,e["after"].encode(),e["before"].encode())
 need(inverse==model_before,"entire original source-model inverse")
 return rows
def derive_unpack(before):
 text=before.decode("ascii")
 text=once(text.encode(),b"fn unpack_saved(v0:mutbuf,v1:u64)",
  b"fn native_softmin_saved_result_unpack(v0:mutbuf,v1:u64,softmin_origin_b0:u64)").decode()
 current=None;lines=text.split("\n")
 for i,line in enumerate(lines):
  m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if m:
   current=m[1];lines[i]="block "+current+"("+m[2]+(","if m[2]else"")+"softmin_origin_"+current+":u64)";continue
  if line.startswith(("  branch ","  jump ")):
   need(current is not None,"all transferred origin arguments follow a complete block")
   lines[i]=re.sub(r"\b(b[0-9]+)\(([^)]*)\)",lambda m:m[1]+"("+m[2]+(","if m[2]else"")+"softmin_origin_"+current+")",line)
 text="\n".join(lines)
 replacements=[
  ('{"function":"public_saved"}','{"function":"so_saved_live"}'),
  ('  v11:u64 = const() {"value":0}\n  ret(v11)','  v11:u64 = const() {"value":9}\n  softmin_bad_saved:u64 = call(v5,v11) {"function":"terror"}\n  ret(softmin_bad_saved)'),
  ('  v34:u64 = call(v18,v27,v29,v30,v30,v33) {"function":"typed_descriptor"}','  softmin_requires_one:u64 = const() {"value":1}\n  v34:u64 = call(v18,v27,v29,softmin_requires_one,v30,v33) {"function":"typed_descriptor"}'),
  ('  ret(v166)\nend\n','  softmin_alias_graph:u64 = const() {"value":84}\n  softmin_second_parent:u64 = const() {"value":0}\n  softmin_alias_record:u64 = call(v162,v166,softmin_alias_graph,softmin_origin_b13,softmin_second_parent) {"function":"record"}\n  ret(softmin_alias_record)\nend\n')]
 for before_site,after_site in replacements:text=once(text.encode(),before_site.encode(),after_site.encode()).decode()
 return text.encode()
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual repository")
 c=contract();verify_framework();watched=dict(base().verify_inputs())
 for name,pin in(("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/name;watched[path]=read(path,pin)
 for group in("kernel_files","local_inputs"):
  for name,pin in c[group].items():
   rel=PurePosixPath(name)
   need(str(rel)==name and not rel.is_absolute()and not{"",".",".."}&set(rel.parts)and"\\"not in name,"bounded canonical local source")
   path=HERE/name;raw=read(path,pin)
   need(path not in watched or watched[path]==raw,"one source identity per role");watched[path]=raw
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 return watched
def construct(parent,kernels):
 need(sha(parent)==PARENT,"entire actual frozen Softmin1179 source")
 old=bodies(parent);extra=bodies(kernels,False)
 need(len(old)==PARENT_FUNCTIONS and not old.keys()&ADDED,"all parent functions and unused helper names")
 need(set(extra)==CHANGED|{"native_softmin_saved_alias_origin","native_softmin_saved_result_unpack","native_softmin_saved_result_get"},
  "exact complete Saved-alias HIA definitions")
 need(old["unpack_saved"]==read(HERE/"framework-original/unpack_saved.hepta") and
  derive_unpack(old["unpack_saved"])==extra["native_softmin_saved_result_unpack"],"complete actual internal Saved unpack derivation")
 source=parent
 for old_name,new_name in RENAMED.items():source=once(source,old[old_name],rename(old[old_name],old_name,new_name))
 source+=kernels;now=bodies(source)
 need(len(now)==FUNCTIONS and now.keys()==old.keys()|ADDED,"entire actual function set")
 need({n for n in old if now[n]!=old[n]}==CHANGED,"only four explicitly shared interface bodies change")
 need(calls(source)-now.keys()==calls(parent)-old.keys(),"unchanged external ABI domain")
 need(all(calls(now[n])<=now.keys()for n in ADDED|CHANGED),"every new actual native call resolves")
 return source

def recover_parent(candidate):
 kernels=kernel_bytes();need(candidate.endswith(kernels),"complete fixed kernel suffix")
 raw=candidate[:-len(kernels)];rows=bodies(raw)
 for old_name,new_name in RENAMED.items():raw=once(raw,rows[new_name],rename(rows[new_name],new_name,old_name))
 need(sha(raw)==PARENT and construct(raw,kernels)==candidate,"complete whole-parent byte inverse and independent reconstruction")
 return raw
def apply_extension(parent):
 raw=construct(parent,kernel_bytes());need(sha(raw)==contract()["source_sha256"],"entire sealed native candidate")
 return raw
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1186 functions obey frozen parameter limit")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def verify_parent(parent,candidate):
 need(candidate==apply_extension(parent)and recover_parent(candidate)==parent,"whole forward/inverse equality")
 old,now=bodies(parent),bodies(candidate)
 return dict(schema="heptatorch.softmax-output-saved-alias.whole-source-proof.v1",status="PASS_SOURCE_ONLY",source_sha256=sha(candidate),
  parent_source_sha256=PARENT,functions=FUNCTIONS,parent_functions=PARENT_FUNCTIONS,changed_functions=sorted(CHANGED),
  added_functions=sorted(ADDED),original_functions_unchanged=sum(old[n]==now[n]for n in old),
  changed_original_function_sha256={n:sha(old[n])for n in sorted(CHANGED)},complete_parent_byte_inverse=True,
  actual_native_math_composition=["unary/neg/graph6","softmax/graph20"],internal_tensor_alias_graph84=True,
  alias84_is_not_a_math_backward_node=True,one_shared_private_SoftmaxBackward=True,
  all_original_numeric_gradient_record_and_Saved_audit_functions_unchanged=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)

def project(fixed858):
 need(sha(fixed858)==FIXED858,"complete fixed858 source")
 return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"],"complete inherited byte inverse")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete actual source capture")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"]and inherited["source_sha256"]==PARENT,
  "whole Softmin1179-to-original800 provenance")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"entire source census unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,
  whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args();watched=verify_inputs();raw=apply_extension(read(a.parent_source.resolve(strict=True),PARENT))
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(raw)
 (a.output/"source-proof.json").write_text(json.dumps(verify_parent(read(a.parent_source.resolve(strict=True),PARENT),raw),sort_keys=True,indent=2)+"\n")
 need(all(read(p)==b for p,b in watched.items()),"all source inputs unchanged")
 print(json.dumps(dict(status="PASS_SOURCE_PROJECTION_ONLY",source_sha256=sha(raw),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
