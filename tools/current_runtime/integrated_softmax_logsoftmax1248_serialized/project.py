#!/usr/bin/env python3
"""Strict selected-source serialization; all original parser and ancestry gates."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
SOURCE="80f394571a73ab8c234363a37ec8d097147289c6ceb6a6e1f06bafd2147c458e"
RAW_SOURCE="5da39b4feafee4079211e7ee72caae8dd67e8c28607ebe247da06a022852ea3d"
PARENT="7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9"
LEGACY_PARENT="ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"
COMMON="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
FUNCTIONS=1248
PARENT_FUNCTIONS=1233
CHANGED=("back_softmax_group","softmax_forward_group","softmax_group")
SEPARATORS=("retained_enable","native_softmin_protocol_nograd_neg","native_softmin_protocol_nograd_softmax","native_softmin_protocol_mode","native_softmin_protocol_word","native_softmin_protocol_reply","native_softmin_protocol_mode_command","native_softmin_protocol_public_count","native_softmin_protocol_public_acquire","native_softmin_protocol_public_audit","native_softmin_protocol_edge","native_softmin_protocol_seed_shape","native_softmin_protocol_targeted","native_softmin_protocol_targeted_command","softmin_protocol_previous_history_audit","softmin_protocol_previous_graph_reset")
MODULES={
 "raw":{"directory":"integrated_softmax_logsoftmax1248","project_sha256":"2a56569a0f6b67944379e05c0eec6b955731f58b29268ac3e78afd71cb10032c","contract_sha256":"9e75617395f64a202c256ee22048df1686267885480f539ae793eef5d7ca4773"},
 "parent":{"directory":"softmin_autograd_protocol_v2_serialized","project_sha256":"94a64ad2fde279057e718a5705e290f3cbd77ceb9bec56a5f41242495909d74d","contract_sha256":"cf8582a4860faf8e71f7e250bec21d94d337d4cda34aa274a4703d8211b57ea9"}
}
_CACHE={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and p.is_file() and not p.is_symlink() and a.st_nlink==1,"canonical complete regular source input")
 value=p.read_bytes();z=p.lstat()
 key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(z) and (pin is None or sha(value)==pin),"whole stable source input")
 return value
def load(name):
 row=MODULES[name];directory=RUNTIME/row["directory"]
 read(directory/"source-contract.json",row["contract_sha256"])
 p=directory/"project.py";value=read(p,row["project_sha256"])
 if name not in _CACHE:
  spec=importlib.util.spec_from_file_location("selected1248_"+name,p)
  m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
  exec(compile(value,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);_CACHE[name]=m
 return _CACHE[name]
def raw_project():return load("raw")
def base():return load("parent")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return raw_project().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def _restore_exact_bodies(canonical):
 parsed=bodies(canonical);envelope=raw_project().ENVELOPE
 need(envelope+b"".join(parsed.values())==canonical,"selected serialization has no unparsed interfunction bytes")
 need(tuple(n for n in parsed if n in SEPARATORS)==SEPARATORS,"all sixteen exact ancestral boundary roles")
 return envelope+b"".join(body+(b"\n" if name in SEPARATORS else b"") for name,body in parsed.items())
def canonicalize(raw):
 profiles={LEGACY_PARENT:(PARENT,PARENT_FUNCTIONS),RAW_SOURCE:(SOURCE,FUNCTIONS)}
 need(sha(raw) in profiles,"one complete frozen raw source")
 target,count=profiles[sha(raw)];parsed=bodies(raw)
 need(len(parsed)==count,"entire raw function domain")
 matches=list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]",raw));gaps=[]
 for i,m in enumerate(matches):
  name=m[1].decode();end=m.start()+len(parsed[name]);next_start=matches[i+1].start() if i+1<len(matches) else len(raw)
  gap=raw[end:next_start]
  need(gap in (b"",b"\n"),"at most one actual declared boundary LF")
  if gap:gaps.append(name)
 need(tuple(gaps)==SEPARATORS,"exactly the same sixteen complete-source separator LF")
 canonical=raw_project().ENVELOPE+b"".join(parsed.values())
 need(sha(canonical)==target and len(raw)-len(canonical)==16,"entire selected serialization identity")
 need(bodies(canonical)==parsed and _restore_exact_bodies(canonical)==raw,"every complete body and all original bytes restored")
 return canonical
def restore(canonical):
 profiles={PARENT:LEGACY_PARENT,SOURCE:RAW_SOURCE}
 need(sha(canonical) in profiles,"one entire selected source")
 raw=_restore_exact_bodies(canonical)
 need(sha(raw)==profiles[sha(canonical)] and canonicalize(raw)==canonical,"whole raw source inverse and exact reconstruction")
 return raw
def contract():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and __debug__ and not sys.flags.optimize,"isolated unoptimized CPython3.12")
 c=json.loads(read(HERE/"source-contract.json"))
 need(c["schema"]=="heptatorch.integrated-softmax-logsoftmax1248-strict-serialization.source.v1" and c["source_sha256"]==SOURCE and c["raw_source_sha256"]==RAW_SOURCE,"entire selected and retained raw identities")
 need(c["parent_source_sha256"]==PARENT and c["legacy_parent_source_sha256"]==LEGACY_PARENT and c["functions"]==FUNCTIONS and c["parent_functions"]==PARENT_FUNCTIONS,"exact whole ancestry identities")
 need(c["modules"]==MODULES and c["separator_roles"]==list(SEPARATORS) and c["removed_interfunction_LF"]==16,"complete serialization contract")
 need(c["changed_parent_functions"]==list(CHANGED) and c["added_functions"]==list(raw_project().ADDED),"complete original body change domain")
 need(set(c["source_files"])=={"project.py","prepare.py","derivation.json"},"all local production roles")
 for name,pin in c["source_files"].items():read(HERE/name,pin)
 return c
def source_sha256():return contract()["source_sha256"]
def construct(parent):
 contract();need(sha(parent)==PARENT,"entire canonical1233 parent")
 legacy=restore(parent);common=base().recover_parent(parent)
 need(sha(common)==COMMON and base().construct(common)==parent,"exact frozen canonical1233 constructor and inverse")
 need(raw_project().base().recover_parent(legacy)==common,"both actual1233 serializations restore the same complete1217")
 candidate=canonicalize(raw_project().construct(legacy))
 need(sha(candidate)==SOURCE,"entire selected1248 source");return candidate
def recover_branches(candidate):
 need(sha(candidate)==SOURCE,"whole selected1248 identity")
 raw=restore(candidate);branches=raw_project().recover_branches(raw)
 legacy=raw_project().recover_parent(raw);parent=canonicalize(legacy)
 need(sha(parent)==PARENT and construct(parent)==candidate,"complete canonical parent round trip")
 branches.update(raw_union=raw,legacy_parent=legacy,canonical_parent=parent)
 return branches
def recover_parent(candidate):
 parent=recover_branches(candidate)["canonical_parent"]
 need(sha(parent)==PARENT,"whole canonical1233 parent recovered");return parent
def generic_parse(candidate):
 need(sha(candidate)==SOURCE,"the actual selected source is parsed directly")
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"all original generic parser limits retained")
 sigs=signatures(parsed["definitions"])
 for body in parsed["definitions"].values():alpha().audit(body,sigs,True)
 return parsed
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one actual source repository")
 watched=dict(raw_project().verify_inputs(repository))
 for path,value in base().verify_inputs(repository).items():
  need(path not in watched or watched[path]==value,"same entire shared production input");watched[path]=value
 for row in MODULES.values():
  directory=RUNTIME/row["directory"]
  for name,key in (("project.py","project_sha256"),("source-contract.json","contract_sha256")):
   path=directory/name;value=read(path,row[key]);need(path not in watched or watched[path]==value,"one whole module identity");watched[path]=value
 for name,pin in contract()["source_files"].items():watched[HERE/name]=read(HERE/name,pin)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 return watched
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"actual complete parent and candidate identities")
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"entire source inverse in both directions")
 old=bodies(parent);new=bodies(candidate);raw=restore(candidate)
 need(list(new)==list(old)+list(raw_project().ADDED) and {n for n in old if old[n]!=new[n]}==set(CHANGED),"only declared original bodies and all exact helpers")
 need(bodies(raw)==new and len(raw)-len(candidate)==16,"all1248 function body bytes unchanged by serialization")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,raw_source_sha256=RAW_SOURCE,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=list(CHANGED),added_functions=list(raw_project().ADDED),complete_parent_byte_inverse=True,complete_forward_backward_dual_parent_inverse=True,complete_raw_source_byte_inverse=True,removed_interfunction_LF=16,all1248_complete_function_bodies_unchanged_from_raw=True,all_original_generic_and_alpha_gates_retained=True,native_execution_performed=False,native_qualification_transferred=False)
def apply_extension(parent):return construct(parent)
def project(fixed858):return construct(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"whole canonical parent fixed858 ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,value in watched.items():need(bind(path,sha(value))==value,"every complete production input bound")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"whole actual canonical1233 to original800 ancestry")
 for path,value in watched.items():need(read(path)==bind(path,sha(value))==value,"all complete production inputs unchanged")
 proof=verify_parent(parent,candidate)
 proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original))
 return original,proof
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 parent=read(a.parent_source.resolve(strict=True),PARENT);candidate=construct(parent);proof=verify_parent(parent,candidate)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
 (a.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=="__main__":main()
