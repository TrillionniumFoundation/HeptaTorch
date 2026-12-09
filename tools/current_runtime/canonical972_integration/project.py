#!/usr/bin/env python3
"""Compose the frozen repaired933 lineage with Threshold, lifetime, pooling and public F64 sqrt."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
REPOSITORY=RUNTIME.parents[1]
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
REPAIRED933="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
FIXED_STAGES={
 "repaired933":(REPAIRED933,933),
 "threshold938":("57d17f8fdd266ebb7aaf3800a04b1387a9a6433b5d73b9d21dd9f8ff33a6a409",938),
 "empty_f32_938":("e6690745f87e090e15e1049f03059a7b6bea1601af12de5d6cbf6821d3b487c4",938),
 "saved938":("3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9",938),
 "pool938":("91dce0e4a48e4a244e16d9bd249ba90439bae43f722e72bfbe2b05d1af8f7601",938),
}
PROJECTORS={
 "threshold":"parameterized_threshold_f32",
 "empty_f32":"empty_f32_view_ad_lifetime",
 "empty_saved":"empty_saved_view_lifetime",
 "pool":"pool2d_no_grad_route",
 "rne":"f64_sqrt",
 "exha":"f64_sqrt_exha_amd",
}
PROJECT_SHA={
 "threshold":"9545130ff11600b32ab0dd3a7fb12d5b559a59ca7f03dbbe38accc8283fe08e5",
 "empty_f32":"4f97986d5ad0f908158d49ff272eceb08dbdbeddb5848098b4c62e2740e8406c",
 "empty_saved":"a0fe1089e62f2a11fcfb37bddf38a9ddcdb3702f722680f63fe46f4d24d3d3d9",
 "pool":"3f220429ee83928af28dd564b93e2e86a4bacb5e41bbe3056de9b903cd0f62e3",
 "rne":"717317286d89a275818cdef80154cb4517ff0f506a360746aa5b6de90c62ec66",
 "exha":"e0fb1cba1fafd0d8e78299563ad49a27f9c9c97e50ca24ee65e6a71e767d3b56",
}
EXPECTED_CHANGED_933={
 "command","partial_apply_node","record_body","gradient_direct","to_original_incoming_describe",
 "native_f32_empty_byte_offset_live","so_saved_live","pool2d","unary",
}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise ValueError(message)
def read(path,expected=None):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"regular source input: "+str(path))
 raw=path.read_bytes();after=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(before)==key(after),"source input changed while read: "+str(path))
 need(expected is None or sha(raw)==expected,"source SHA256 differs: "+str(path))
 return raw
def bodies(raw):
 markers=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(",raw,re.M))
 need(bool(markers) and raw[:markers[0].start()]==b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n",
      "exact aggregate envelope")
 out={}
 for i,m in enumerate(markers):
  name=m[1].decode("ascii");stop=markers[i+1].start() if i+1<len(markers) else len(raw)
  body=raw[m.start():stop]
  need(name not in out and body.endswith(b"end\n"),"unique complete function: "+name)
  out[name]=body
 return out
def module(key):
 path=RUNTIME/PROJECTORS[key]/"project.py";raw=read(path,PROJECT_SHA[key])
 spec=importlib.util.spec_from_file_location("canonical972_"+key,path)
 m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def replace_once(raw,before,after,label):
 need(bool(before) and raw.count(before)==1,"one full-source replacement: "+label)
 return raw.replace(before,after,1)
def strip_suffix(raw,suffix,label):
 need(bool(suffix) and raw.endswith(suffix),"complete extension suffix: "+label)
 return raw[:-len(suffix)]

def _construct(source933):
 need(not sys.flags.optimize and sha(source933)==REPAIRED933,"exact repaired933 source")
 modules={key:module(key) for key in PROJECTORS}
 stages={"repaired933":source933}
 stages["threshold938"]=modules["threshold"].apply_extension(source933)
 stages["empty_f32_938"]=modules["empty_f32"].apply_extension(stages["threshold938"])
 stages["saved938"]=modules["empty_saved"].apply_extension(stages["empty_f32_938"])
 stages["pool938"],pool_proof=modules["pool"].project(
  stages["saved938"],expected_sha256=FIXED_STAGES["saved938"][0],expected_functions=938)
 stages["sqrt_rne941"]=modules["rne"].apply_extension(stages["pool938"])
 # EXHA.apply_extension invokes the RNE component itself. Its input is the unextended pool938.
 stages["sqrt_exha972"]=modules["exha"].apply_extension(stages["pool938"])
 for name,(digest,count) in FIXED_STAGES.items():
  need(sha(stages[name])==digest and len(bodies(stages[name]))==count,"exact intermediate source "+name)
 need(len(bodies(stages["sqrt_rne941"]))==941 and len(bodies(stages["sqrt_exha972"]))==972,
      "explicit public-sqrt function census")
 original=bodies(source933);final=bodies(stages["sqrt_exha972"])
 need(set(original)<=set(final),"all original933 functions retained")
 need({n for n in original if original[n]!=final[n]}==EXPECTED_CHANGED_933,"declared nine changed parent functions")
 need(len(set(final)-set(original))==39,"exact39 additions from933")
 reverse=[]
 def transition(name,earlier,later,restored):
  a,b=bodies(stages[earlier]),bodies(stages[later])
  need(restored==stages[earlier],"complete literal inverse: "+name)
  reverse.append(dict(name=name,from_stage=later,to_stage=earlier,
   source_sha256=sha(stages[later]),restored_sha256=sha(restored),
   from_functions=len(b),to_functions=len(a),whole_source_inverse_exact=True,
   changed_functions=sorted(n for n in a if a[n]!=b.get(n)),
   added_functions=sorted(set(b)-set(a)),removed_functions=sorted(set(a)-set(b))))
 # Recover the separately constructed, finite-RNE component before removing its wrapper.
 exha=modules["exha"];rne=modules["rne"]
 profile_suffix=b"".join(read(exha.HERE/name) for name in sorted(exha.KERNEL_FILES))
 old_tensor=bodies(stages["sqrt_rne941"])["native_f64_sqrt"]
 new_tensor=bodies(stages["sqrt_exha972"])["native_f64_sqrt"]
 need(new_tensor==replace_once(old_tensor,b'{"function":"native_f64_sqrt_word"}',
 b'{"function":"exha_amd_f64_sqrt_word"}',"public F64 sqrt call"),"one profile call site")
 restored=replace_once(strip_suffix(stages["sqrt_exha972"],profile_suffix,"EXHA31"),
                      new_tensor,old_tensor,"EXHA tensor body")
 transition("exha31-and-one-call","sqrt_rne941","sqrt_exha972",restored)
 core_suffix=b"".join(read(rne.HERE/name) for name in ("unary.hepta","sqrt_tensor.hepta","sqrt_word.hepta"))
 prior_unary=bodies(stages["pool938"])["unary"]
 wrapped=bodies(stages["sqrt_rne941"])["f64_sqrt_previous_unary"]
 need(wrapped==prior_unary.replace(b"fn unary(",b"fn f64_sqrt_previous_unary(",1),"entire wrapped unary")
 restored=replace_once(strip_suffix(restored,core_suffix,"RNE3"),wrapped,prior_unary,"original unary")
 transition("rne3-and-unary-wrapper","pool938","sqrt_rne941",restored)
 pold=bodies(stages["saved938"])["pool2d"];pnew=bodies(stages["pool938"])["pool2d"]
 need(pnew==replace_once(pold,modules["pool"].OLD_ROUTE,modules["pool"].NEW_ROUTE,"pool route"),
      "original pooling four-line-to-one-line route")
 restored=replace_once(restored,pnew,pold,"complete pooling body")
 transition("no-grad-pool2d-route","saved938","pool938",restored)
 for key,earlier,later in [
  ("empty_saved","empty_f32_938","saved938"),("empty_f32","threshold938","empty_f32_938")]:
  m=modules[key];target=m.TARGET
  old=bodies(stages[earlier])[target];new=bodies(stages[later])[target]
  inverse=new
  for before,after in reversed(m.REPLACEMENTS):
   inverse=replace_once(inverse,after,before,key+" predicate")
  need(inverse==old,"complete original lifetime body")
  restored=replace_once(restored,new,inverse,key+" whole body")
  transition(key,earlier,later,restored)
 threshold=modules["threshold"]
 suffix=b"".join(read(threshold.HERE/name) for name in threshold.KERNELS)
 restored=strip_suffix(restored,suffix,"threshold kernels")
 threshold_bodies=bodies(stages["threshold938"])
 for name in sorted(threshold.CHANGED):
  successor_name="parameterized_threshold_previous_apply_node" if name=="partial_apply_node" else name
  restored=replace_once(restored,threshold_bodies[successor_name],original[name],"threshold "+name)
 transition("threshold5-and-five-hooks","repaired933","threshold938",restored)
 need(restored==source933,"full972-to933 literal source inverse")
 proof=dict(schema="heptatorch.canonical972.complete-source-chain.v1",status="SOURCE_CHECKED_NATIVE_NOT_RUN",
  source_sha256=sha(stages["sqrt_exha972"]),functions=972,ancestor933_sha256=REPAIRED933,
  ancestor_functions=933,added_functions=sorted(set(final)-set(original)),
  changed_functions=sorted(EXPECTED_CHANGED_933),unchanged_ancestor_functions=924,
  complete_source_inverse_chain_verified=True,source_reverse_chain=reverse,
  stages={n:dict(sha256=sha(raw),bytes=len(raw),functions=len(bodies(raw))) for n,raw in stages.items()},
  function_body_changes={n:dict(before_sha256=sha(original[n]),after_sha256=sha(final[n]))
                         for n in sorted(EXPECTED_CHANGED_933)},
  added_function_body_sha256={n:sha(final[n]) for n in sorted(set(final)-set(original))},
  native_execution_performed=False,compiler_executed=False,numerical_qualification_transferred=False,
  numerical_profile_host_guard_performed=False,all35_qualified=False,full_pytorch_rewrite_complete=False,
  public_f64_sqrt_profile="frozen AMD EXHA algorithm; host-specific numerical qualification is separate",
  original_rne_helper_retained=True,pool_source_proof=pool_proof)
 return stages,proof

def _inventory_unsealed():
 modules={key:module(key) for key in PROJECTORS}
 values={Path(p):raw for p,raw in modules["empty_saved"].verify_inputs(REPOSITORY).items()}
 for key,directory in PROJECTORS.items():
  p=RUNTIME/directory/"project.py";values[p]=read(p,PROJECT_SHA[key])
  contract_path=p.parent/"source-contract.json"
  if key!="pool":values[contract_path]=read(contract_path)
 for name in ("unary.hepta","sqrt_tensor.hepta","sqrt_word.hepta"):
  p=RUNTIME/"f64_sqrt"/name;values[p]=read(p)
 for name in ("word.hepta","rare_seed.hepta","seed_table.hepta","rsqrt-seeds.bin","generate_table.py"):
  p=RUNTIME/"f64_sqrt_exha_amd"/name;values[p]=read(p)
 for p in (REPOSITORY/"tools/dtype-f64/f64.hepta",RUNTIME/"partition.py",RUNTIME/"build.py",HERE/"project.py"):
  values[p]=read(p)
 rows={}
 for p,raw in values.items():
  need(p.resolve()==p and p.is_relative_to(REPOSITORY),"canonical in-repository input")
  relative=p.relative_to(REPOSITORY).as_posix()
  need(relative not in rows,"unique input inventory")
  rows[relative]=sha(raw)
 return dict(sorted(rows.items()))

def contract():
 value=json.loads(read(HERE/"source-contract.json"))
 need(value["schema"]=="heptatorch.canonical972.source-contract.v1"
  and value["fixed858_sha256"]==FIXED858 and value["ancestor933_sha256"]==REPAIRED933
  and value["candidate_functions"]==972 and value["added_functions_from933"]==39
  and value["changed_functions_from933"]==sorted(EXPECTED_CHANGED_933),"exact canonical972 contract")
 need(value["projector_sha256"]==PROJECT_SHA,"frozen original projector identities")
 return value
def input_inventory():
 locked=contract();actual=_inventory_unsealed()
 need(actual==locked["source_inputs"],"complete source input closure changed")
 return {str(REPOSITORY/relative):digest for relative,digest in actual.items()}
def verify_inputs():
 inventory=input_inventory()
 return {Path(p):read(Path(p),digest) for p,digest in inventory.items()}

def apply_extension(source933):
 locked=contract();before=input_inventory()
 stages,proof=_construct(source933)
 need(proof["stages"]==locked["stages"] and sha(stages["sqrt_exha972"])==locked["source_sha256"],
      "frozen complete972 source identity")
 need(before==input_inventory(),"source closure changed during projection")
 return stages["sqrt_exha972"]
def project(fixed858):
 need(sha(fixed858)==FIXED858,"exact original fixed858 source")
 source933=module("threshold").predecessor(fixed858)
 return apply_extension(source933)
def verify_from933(source933,candidate):
 before=input_inventory();stages,proof=_construct(source933);locked=contract()
 need(stages["sqrt_exha972"]==candidate and proof["stages"]==locked["stages"],"complete candidate differs")
 need(sha(candidate)==locked["source_sha256"],"sealed candidate SHA256")
 need(before==input_inventory(),"source closure changed during verification")
 proof["source_contract_sha256"]=sha(read(HERE/"source-contract.json"))
 proof["source_inputs"]=before
 return proof
def verify(fixed858,candidate):
 need(sha(fixed858)==FIXED858,"exact original fixed858 source")
 source933=module("threshold").predecessor(fixed858)
 proof=verify_from933(source933,candidate)
 parent=module("threshold").base_module()
 ancestry=parent.verify(fixed858,source933)
 need(ancestry["complete_source_inverse_chain_verified"] is True,"full earlier933 source chain")
 proof.update(fixed858_sha256=sha(fixed858),inherited933_source_proof=ancestry,
              complete_fixed858_to972_source_chain_verified=True)
 return proof
def recover_933(source933,candidate):
 verify_from933(source933,candidate)
 return source933

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent-source",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--expected-build",type=Path)
 args=parser.parse_args()
 parent=read(args.parent_source,FIXED858)
 source933=module("threshold").predecessor(parent)
 candidate=apply_extension(source933);proof=verify(parent,candidate)
 stages,_=_construct(source933)
 args.output.mkdir(parents=True,exist_ok=False)
 (args.output/"lineage").mkdir()
 for name,raw in stages.items():(args.output/"lineage"/(name+".hepta")).write_bytes(raw)
 (args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 command=[sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
 "--runtime",str(args.output/"aggregate.hepta"),"--name","canonical972-integrated-public-runtime",
 "--prefix","canonical972","--output",str(args.output/"source")]
 if args.expected_build:command+=["--expected-build",str(args.expected_build)]
 subprocess.run(command,check=True)
 need(read(args.parent_source,FIXED858)==parent,"fixed858 source changed")
 input_inventory()
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=972,
 complete_fixed858_to972_source_chain_verified=True,output=str(args.output),
 numerical_qualification_transferred=False),sort_keys=True))
if __name__=="__main__":main()
