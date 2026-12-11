#!/usr/bin/env python3
"""Recover original1173 exactly after the PReLU three-operand layout repair."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1173"
PARENT="ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
PARENT_PROJECT="b7278936f2c75c05f90c5dc088ee97d0f11ff0b0ccab39ea1334b48ac1d92a28"
PARENT_CONTRACT="ef7656f8918d81371122cd69b5679cc3067274aa0d655a9f8f02818b3abc802d"
SOURCE="52bfc273abc353858d3296c434ce4add065803f777e01c656e65b14ca654c1a5"
FUNCTIONS=1177
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
CHANGED={"native_prelu_backward_order"}
KERNEL_FILES=("weight_stride.hepta","fast_contiguous.hepta","compare_axes.hepta","axis_order.hepta")
ADDED={"native_prelu_tensor_iterator_weight_stride","native_prelu_tensor_iterator_fast_contiguous",
 "native_prelu_tensor_iterator_compare_axes","native_prelu_tensor_iterator_axis_order"}
LOCAL=("project.py","backward_order.hepta","original-backward-order.hepta",*KERNEL_FILES,
 "changes.json","helper-derivation.json","source_controls.py","generic_preflight.py","preflight.py",
 "seal.py","build_pair.py","framework-derivation.json","Activation.cpp","TensorIterator.cpp")
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
UPSTREAM={"Activation.cpp":"31420664a58682c659a4fac25a716f9a18f25b122980063c75fe6973fe0e7886",
 "TensorIterator.cpp":"a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c"}
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError("PReLU three-operand layout source: "+message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (expected is None or sha(raw)==expected),"stable entire input identity: "+str(path))
 return raw
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
  sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 path=RUNTIME/PARENT_DIRECTORY;read(path/"source-contract.json",PARENT_CONTRACT)
 return module(path/"project.py",PARENT_PROJECT,"prelu_layout1177_frozen_complete1173")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def calls(raw):return set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',raw))
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one explicit complete source splice")
 return raw.replace(before,after,1)
def patches():
 record=json.loads(read(HERE/"changes.json"))
 need(set(record)=={"schema","parent_source_sha256","candidate_source_sha256","parent_functions","candidate_functions",
  "changed_functions","added_functions","replacement","kernels"},"complete exact source change fields")
 need(record["schema"]=="heptatorch.prelu1177.complete-source-layout-changes.v1"
  and record["parent_source_sha256"]==PARENT and record["candidate_source_sha256"]==SOURCE
  and record["parent_functions"]==1173 and record["candidate_functions"]==FUNCTIONS
  and set(record["changed_functions"])==CHANGED and set(record["added_functions"])==ADDED,
  "one changed predecessor and four explicit layout helpers")
 before=read(HERE/"original-backward-order.hepta");after=read(HERE/"backward_order.hepta")
 need(record["replacement"]==dict(function="native_prelu_backward_order",before_sha256=sha(before),
  after_sha256=sha(after),before_bytes=len(before),after_bytes=len(after)),"whole changed function identities")
 need(sha(before)=="d15d5edb09aa32e8b287781b68220eadc4c9cc5a0ec2a513c844f25e30f8707b","complete original1173 backward-order function")
 need(record["kernels"]=={n:dict(sha256=sha(read(HERE/n)),bytes=len(read(HERE/n))) for n in KERNEL_FILES},
  "all four complete ordered native additions")
 return record
def kernel_bytes():
 raw=b"".join(read(HERE/n) for n in KERNEL_FILES);rows=bodies(ENVELOPE+raw)
 need(set(rows)==ADDED and b"".join(rows.values())==raw,"all new whole functions in declared order")
 return raw
def verify_helper_derivation(parent):
 old=bodies(parent);record=json.loads(read(HERE/"helper-derivation.json"))
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.prelu1177.original-sort-derivation.v1",
  "whole original sort derivation object")
 need(set(record["files"])=={"compare_axes.hepta","axis_order.hepta"},"both reused complete original helper bodies")
 result={}
 for name,row in record["files"].items():
  need(set(row)=={"original_function","original_sha256","derived_sha256","edits"},"exact complete helper inverse fields")
  before=old[row["original_function"]];after=read(HERE/name)
  need(sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"whole original and derived helper identities")
  expected=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"explicit one-site helper transformation")
   expected=once(expected,edit["before"].encode(),edit["after"].encode())
  need(expected==after,"whole original sorting helper plus declared operand and fast-setup changes")
  inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"complete original sorting helper byte inverse")
  result[name]=dict(original_sha256=sha(before),derived_sha256=sha(after),whole_original_inverse=True)
 return result
def construct(parent):
 need(sha(parent)==PARENT,"complete frozen1173 parent source")
 old=bodies(parent);need(len(old)==1173 and ENVELOPE+b"".join(old.values())==parent,"all original ordered functions")
 need(not (ADDED&old.keys()),"new helper names cannot collide")
 patches();before=read(HERE/"original-backward-order.hepta");after=read(HERE/"backward_order.hepta")
 need(old["native_prelu_backward_order"]==before,"actual original whole body")
 candidate=once(parent,before,after)+kernel_bytes();actual=bodies(candidate)
 need(len(actual)==FUNCTIONS and list(actual)[:1173]==list(old)
  and actual.keys()==old.keys()|ADDED and {n for n in old if old[n]!=actual[n]}==CHANGED,
  "1172 predecessor functions unchanged; original order and only declared additions")
 need(calls(candidate)-actual.keys()==calls(parent)-old.keys(),"unchanged external ABI domain")
 verify_helper_derivation(parent);need(sha(candidate)==SOURCE,"entire declared candidate source")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire final candidate SHA before inverse")
 tail=kernel_bytes();need(candidate.endswith(tail),"all four complete new native helpers form the exact suffix")
 raw=candidate[:-len(tail)];after=read(HERE/"backward_order.hepta");before=read(HERE/"original-backward-order.hepta")
 parent=once(raw,after,before)
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire original1173 source recovered and rebuilt")
 return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all1177 functions obey original frozen limits")
 sigs=signatures(parsed["definitions"],{})
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed

def expected_contract():
 record=patches()
 return dict(schema="heptatorch.integrated1173-prelu-layout.source-contract.v1",
  parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_functions=1173,
  parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,
  changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
  upstream_source_sha256=UPSTREAM,original_builder_sha256=BUILDER,original_compiler_sha256=COMPILER,
  original_parameter_limit=16,local_inputs={n:sha(read(HERE/n)) for n in LOCAL},
  source_changes=record,all_original_numerical_kernel_bodies_unchanged=True,
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(__debug__ and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unoptimized fixed CPython3.12")
 value=json.loads(read(HERE/"source-contract.json"))
 need(value==expected_contract(),"exact whole production source contract, including all physical inputs")
 return value
def source_sha256():return contract()["source_sha256"]
def verify_framework(watched):
 record=json.loads(read(HERE/"framework-derivation.json"))
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.prelu1177.complete-framework-inverse.v1",
  "complete framework inverse schema")
 need(set(record["files"])=={"generic_preflight.py","preflight.py","seal.py","build_pair.py"},"all four original framework programs")
 for name,row in record["files"].items():
  need(set(row)=={"origin","original_sha256","derived_sha256","edits"},"all framework provenance fields")
  path=RUNTIME/row["origin"];before=read(path,row["original_sha256"]);after=read(HERE/name,row["derived_sha256"])
  expected=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"one framework identity-only substitution")
   expected=once(expected,edit["before"].encode(),edit["after"].encode())
  need(expected==after,"whole unchanged frozen framework and exact declared metadata")
  inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"complete original framework inverse")
  watched[path]=before;watched[HERE/name]=after
 return record
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one exact source repository")
 watched=dict(base().verify_inputs())
 for n,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/n;watched[path]=read(path,pin)
 for n,pin in contract()["local_inputs"].items():
  path=HERE/n;watched[path]=read(path,pin)
 for n,pin in UPSTREAM.items():need(sha(watched[HERE/n])==pin,"entire fixed upstream TensorIterator source")
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 verify_framework(watched)
 return watched
def apply_extension(parent):
 raw=construct(parent);need(sha(raw)==source_sha256(),"sealed complete repaired source");return raw
def verify_parent(parent,candidate):
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"both complete actual source directions")
 need(sha(candidate)==source_sha256(),"entire bound candidate identity")
 parsed=generic_parse(candidate)
 return dict(schema="heptatorch.prelu1177.complete-source-proof.v1",status="PASS_SOURCE_ONLY",
  source_sha256=sha(candidate),functions=FUNCTIONS,blocks=parsed["blocks"],parent_source_sha256=PARENT,
  parent_functions=1173,original_functions_unchanged=1172,changed_functions=sorted(CHANGED),
  added_functions=sorted(ADDED),original_order_preserved=True,complete_parent_byte_inverse=True,
  helper_sort_whole_inverses=verify_helper_derivation(parent),weight_reshape_singleton_strides_preserved=True,
  operand_order=["self","reshaped_weight","gradient"],same_shape_contiguous_fast_setup_required=True,
  all_original_numeric_and_reduction_body_bytes_unchanged=True,
  original_reduction_reads_the_corrected_actual_intermediate_axis_order=True,
  all_function_SSA_and_original_ABI_verified=True,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def project(fixed858):
 need(sha(fixed858)==FIXED858,"complete fixed858 source");return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"complete fixed1173 source ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True)
 return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physical source binding")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"entire1173 to original800 inverse")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete production inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,
  whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 args=a.parse_args();watched=verify_inputs();parent=read(args.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_complete(read(args.fixed858_source.resolve(strict=True),FIXED858),candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),
  "--name","integrated-activation1173-prelu-layout","--prefix","activation1177prelulayout","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"every complete source input unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
