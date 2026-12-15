#!/usr/bin/env python3
"""Preserve exact2280; avoid queuing graph-owned views that cannot release their row."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_SHA="784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9"
PARENT_BYTES=6996791
FUNCTIONS=2281
PREVIOUS_SHA="f1fd58d5edbdebf420142d4a777e981afa51f503120a07dec936e74edb47ccaf"
CHECKER_SHA="3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def module(path,name,pinned):
 raw=path.read_bytes();need(sha(raw)==pinned,"entire fixed helper source")
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
 need(path.read_bytes()==raw,"whole helper unchanged");return value,raw
def compose(ancestor,parent):
 parent=Path(parent).resolve(strict=True);ancestor=Path(ancestor).resolve(strict=True)
 previous,old_source=module(HERE.parent/"cross_family_add_v1/compose.py","Add2281_complete_parent",PREVIOUS_SHA)
 checker,checker_raw=module(HERE.parent/"cross_family_contract_v1/compose.py","Add2281_SSA_checker",CHECKER_SHA)
 raw=checker.read(parent);need(pin(raw)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA),"complete frozen failed2280 source")
 original_admission_path=parent.parent/"source-admission.json";original_admission_raw=checker.read(original_admission_path)
 original_admission=json.loads(original_admission_raw)
 replayed,previous_proof=previous.compose(ancestor,Path(original_admission["parent"]["path"]))
 need(replayed==raw and previous_proof==original_admission,"entire2280/2230/2228/2191 source proofs reexecuted")
 before=checker.functions(raw);need(len(before)==2280 and "cross224_gc_previous"not in before,"complete2280 original population")
 old=before["gradient_gc_enqueue"]
 head=b"fn gradient_gc_enqueue(";need(old.startswith(head),"one complete original GC enqueue function")
 alias=b"fn cross224_gc_previous("+old[len(head):]
 replacement=checker.read(HERE/"gradient_gc_enqueue.hepta")
 need(set(checker.functions(replacement))=={"gradient_gc_enqueue"}and raw.count(old)==1,"only explicit complete gateway replacement")
 candidate=raw.replace(old,replacement,1)+alias;after=checker.functions(candidate)
 need(len(after)==FUNCTIONS and set(after)==set(before)|{"cross224_gc_previous"},"complete2281 source population")
 need(all(after[n]==b for n,b in before.items()if n!="gradient_gc_enqueue"),"every other2279 full old body unchanged")
 inverse=candidate[:-len(alias)]
 need(inverse.count(replacement)==1,"one exact gateway inverse");inverse=inverse.replace(replacement,old,1)
 need(inverse==raw and alias.replace(b"fn cross224_gc_previous(",head,1)==old,"whole2280 byte inverse and full original alias")
 signatures={m[1]:([p[1]for p in checker.parameters(m[2])],m[3])for m in checker.FUNCTION.finditer(candidate)}
 need({m[1]for m in checker.CALL.finditer(candidate)}-set(signatures)=={m[1]for m in checker.CALL.finditer(raw)}-set(signatures),"no new undeclared dependency")
 for name in("gradient_gc_enqueue","cross224_gc_previous"):checker.check_ssa(name,after[name],signatures)
 proof=dict(schema="heptatorch.cross-family-terminal-add.gc-preservation-source.v2",
  status="PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",parent=dict(path=str(parent),**pin(raw),functions=2280),
  candidate=dict(**pin(candidate),functions=FUNCTIONS),complete2280_source_admission=dict(path=str(original_admission_path),**pin(original_admission_raw)),
  producer_sources={n:pin(checker.read(HERE/n))for n in("compose.py","gradient_gc_enqueue.hepta")},
  previous_composer=pin(old_source),checker=pin(checker_raw),complete_parent_byte_inverse=True,
  all2279_other_parent_bodies_unchanged=True,complete_original_GC_enqueue_alias_preserved=True,
  unchanged_original_gradient_math_descriptor_validation_and_ordered_destruction=True,
  all_previous_source_inverses_reexecuted=True,typed_SSA_all_new_and_changed=True,
  changed_functions={"gradient_gc_enqueue":dict(before=pin(old),after=pin(replacement),alias="cross224_gc_previous")},
  added_functions={"cross224_gc_previous":pin(alias)},family=224,
  only_skip_partial_row_release_queue_for_valid_tagged_views_with_positive_incoming_edges=True,
  zero_incoming_edges_and_all_other_roles_use_complete_original_enqueue=True,
  native_runtime_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 need(checker.read(parent)==raw and checker.read(original_admission_path)==original_admission_raw,"frozen full parent unchanged")
 return candidate,proof
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("ancestor","parent","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();raw,proof=compose(a.ancestor,a.parent);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").open("xb").write(raw)
 (a.output/"source-admission.json").write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
 print(json.dumps({k:proof[k]for k in("status","candidate","complete_parent_byte_inverse")}),flush=True)
if __name__=="__main__":main()
