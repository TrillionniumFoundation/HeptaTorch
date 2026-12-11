#!/usr/bin/env python3
"""Native F32 softmin composition with exact final1177-to-original800 source inverse."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_view_saved"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT_PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
PARENT_CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_FUNCTIONS=1177
FUNCTIONS=1179
WIRE=65563
RESERVED_GRAPH=84
KERNELS=("forward.hepta","dispatch.hepta")
LOCAL=("project.py","seal.py","source_controls.py","source_model.py","README.md","ALLOCATION_LIFETIME.md",
 "generic_preflight.py","framework-original/generic_preflight.py","native-framework-derivation.json",
 "common.py","reference_cases.py","observe_reference.py","reference_protocol.py","reference_source_controls.py",
 "tensor_reference_helpers.py","framework-original/common.py","framework-derivation.json","reference-input-contract.json")
RENAMED={"native_parameterized_elu_unary":"softmin_previous_parameterized_unary"}
ADDED={"softmin_previous_parameterized_unary","native_f32_softmin"}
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
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"softmin_exact_final1177_parent")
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
 return dict(schema="heptatorch.softmin-f32.source-contract.v1",parent_source_sha256=PARENT,parent_functions=PARENT_FUNCTIONS,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,source_sha256=source,
  candidate_source_sha256=source,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  operation=dict(command=3,wire=WIRE,dimension_record_offset=24,reserved_record_offsets=[32,40,48,56]),
  graph_semantics=dict(actual_graphs=[20,6],reserved_graph=84,reserved_graph_used=False,
   public_forward_node="SoftmaxBackward0",parent_node="NegBackward0",synthetic_SoftminBackward=False,
   neg_before_dimension_validation=True,temporary_has_no_public_handle=True),
  kernel_files={n:sha(read(HERE/n))for n in KERNELS},local_inputs={n:sha(read(HERE/n))for n in LOCAL},
  changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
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
 row=json.loads(read(HERE/"native-framework-derivation.json"))
 need(set(row)=={"schema","origin","original_sha256","derived_sha256","edits"}
  and row["schema"]=="heptatorch.softmin-f32.complete-parser-framework-inverse.v1"
  and row["origin"]==PARENT_DIRECTORY+"/generic_preflight.py"
  and row["original_sha256"]=="491b572ae12ca28ad69cb139b78e820a95afbfcd941aebcd6fa0f67fe60f2c65",
  "complete frozen parser framework provenance")
 before=read(RUNTIME/row["origin"],row["original_sha256"])
 need(read(HERE/"framework-original/generic_preflight.py")==before,"entire frozen original retained")
 after=read(HERE/"generic_preflight.py",row["derived_sha256"]);expected=before
 for e in row["edits"]:
  need(set(e)=={"before","after","count"}and e["count"]==1,"one exact framework replacement")
  expected=once(expected,e["before"].encode(),e["after"].encode())
 need(expected==after,"whole parser source reconstruction")
 inverse=after
 for e in reversed(row["edits"]):inverse=once(inverse,e["after"].encode(),e["before"].encode())
 need(inverse==before,"whole original frozen parser inverse")
 return row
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
 need(sha(parent)==PARENT,"entire actual final1177 source")
 old=bodies(parent);extra=bodies(kernels,False)
 need(len(old)==PARENT_FUNCTIONS and not old.keys()&ADDED,"all parent functions and unused names")
 need(set(extra)=={"native_f32_softmin","native_parameterized_elu_unary"},"exact two complete new kernel bodies")
 need(b'{"value":65563}'not in parent and b"softmin_previous_parameterized_unary"not in parent,"unused wire and wrapper")
 source=parent
 for old_name,new_name in RENAMED.items():source=once(source,old[old_name],rename(old[old_name],old_name,new_name))
 source+=kernels;now=bodies(source)
 need(len(now)==FUNCTIONS and now.keys()==old.keys()|ADDED,"all1179 complete functions")
 need({n for n in old if now[n]!=old[n]}==CHANGED,"only the public parameterized dispatcher changes")
 need(calls(source)-now.keys()==calls(parent)-old.keys(),"unchanged external ABI domain")
 need(all(calls(now[n])<=now.keys()for n in ADDED|CHANGED),"every new call resolves in actual HIA")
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
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1179 functions obey frozen parameter limit")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def verify_parent(parent,candidate):
 need(candidate==apply_extension(parent)and recover_parent(candidate)==parent,"whole forward/inverse equality")
 old,now=bodies(parent),bodies(candidate)
 return dict(schema="heptatorch.softmin-f32.whole-source-proof.v1",status="PASS_SOURCE_ONLY",source_sha256=sha(candidate),
  parent_source_sha256=PARENT,functions=FUNCTIONS,parent_functions=PARENT_FUNCTIONS,changed_functions=sorted(CHANGED),
  added_functions=sorted(ADDED),original_functions_unchanged=sum(old[n]==now[n]for n in old),
  changed_original_function_sha256={n:sha(old[n])for n in sorted(CHANGED)},complete_parent_byte_inverse=True,
  actual_native_composition=["unary/neg/graph6","softmax/graph20"],new_graph_84_used=False,
  all_original_numeric_and_gradient_functions_unchanged=True,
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
  "whole final1177-to-original800 provenance")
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
