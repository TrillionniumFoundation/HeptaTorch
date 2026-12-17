#!/usr/bin/env python3
"""Compose retained-gradient AD and recover every frozen2448 source byte."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent
HELPER=HERE.parent/"rankn_triangle_indices_v1/compose.py"
HELPER_SHA256="9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def compose(parent):
 helper_raw=HELPER.read_bytes()
 if hashlib.sha256(helper_raw).hexdigest()!=HELPER_SHA256:raise ValueError("entire fixed complete source checker")
 h=load(HELPER,"retained60018_complete_source_checker");inputs={}
 def capture(path):
  path=Path(path).resolve(strict=True);raw=h.read(path);pin=dict(bytes=len(raw),sha256=h.sha(raw))
  h.need(inputs.setdefault(str(path),pin)==pin,"all complete composition inputs stable")
  return raw
 original=capture(parent)
 for p in (HELPER,Path(__file__),HERE/"emit.py"):capture(p)
 e=load(HERE/"emit.py","retained60018_real_hia_emitter");capture(e.DSL)
 generated,emission=e.generate(original)
 kernels,proof_raw=capture(HERE/"kernels.hepta"),capture(HERE/"emission.json")
 h.need(generated.encode()==kernels and json.loads(proof_raw)==emission,"all generated HIA and source metadata match fresh emission")
 h.need(emission["parent"]==dict(bytes=len(original),sha256=h.sha(original)),"all complete original parent bytes in emission")
 before,authored=h.functions(original),h.functions(kernels)
 h.need(len(before)==e.PARENT_FUNCTIONS==2448 and len(authored)==30,"exact complete parent and30 native additions")
 h.need(not set(before)&set(authored) and e.PREFIX.encode() not in original,"entire new namespace absent from original")
 h.need(kernels==b"".join(authored.values()),"complete generated source contains only declared native functions")
 source,replacements,aliases=original,{},{}
 for name,wrapper in e.WRAPPERS.items():
  fallback=e.ALIASES[name]
  aliases[fallback]=h.once(before[name],("fn "+name+"(").encode(),("fn "+fallback+"(").encode())
  replacements[name]=h.once(authored[wrapper],("fn "+wrapper+"(").encode(),("fn "+name+"(").encode())
  h.need(h.once(aliases[fallback],("fn "+fallback+"(").encode(),("fn "+name+"(").encode())==before[name],
         "every inherited function body preserved under an exact alias")
  source=h.once(source,before[name],replacements[name])
 additions={name:body for name,body in authored.items() if name not in e.WRAPPERS.values()}
 additions.update(aliases);suffix=b"".join(additions.values());source+=suffix;after=h.functions(source)
 h.need(len(after)==e.FUNCTIONS==2478 and set(after)==set(before)|set(additions),"entire additive2478 native inventory")
 h.need({name for name in before if before[name]!=after[name]}==set(e.WRAPPERS),"all2439 other inherited functions byte-identical")
 inverse=source[:-len(suffix)]
 for name in reversed(e.WRAPPERS):inverse=h.once(inverse,replacements[name],before[name])
 h.need(inverse==original,"every original2448 source byte recovered")
 h.need(h.external(after)==h.external(before),"all original external native dependencies unchanged")
 for name,body in {**additions,**replacements}.items():
  h.check_function(name,body)
  h.need(all(m[1].decode() in after for m in h.CALL.finditer(body)),"every native direct callee bound")
  blocks=re.split(rb"(?=^block )",body,flags=re.M)[1:];edges={}
  for block in blocks:
   label=re.match(rb"block (\w+)\(",block)[1]
   edges[label]={target for line in block.splitlines() if line.startswith((b"  jump ",b"  branch "))
    for target in re.findall(rb"(\w+)\([^()]*\)",line)}
  pending=[re.search(rb"entry\((\w+)\)",body)[1]];visited=set()
  while pending:
   label=pending.pop()
   if label not in visited:visited.add(label);pending.extend(edges[label])
  h.need(visited==set(edges),"all native blocks reachable")
 dependencies,pending,external=set(),list(additions)+list(replacements),set()
 while pending:
  name=pending.pop()
  for m in h.CALL.finditer(after[name]):
   target=m[1].decode()
   if target not in after:
    h.need(target in h.external(before),"only exact inherited external calls");external.add(target)
   elif target not in dependencies:dependencies.add(target);pending.append(target)
 guards,pending=set(),[e.PREFIX+"chain_depth"]
 forbidden={"tensor_row_release","dtype_original_graph_node_release","graph_node_release",
  "retained_row_release_original","u1542_rankn_adview_or_original_descriptor_valid",e.PREFIX+"refresh"}
 while pending:
  name=pending.pop()
  if name in guards:continue
  guards.add(name);h.need(name not in forbidden,"complete chain admission never mutates or destroys graph edges")
  pending.extend(m[1].decode() for m in h.CALL.finditer(after[name]) if m[1].decode() in after)
 unchanged=["stridedchain2409_chain_depth","stridedchain2409_contribution",
  "strided60015_make","strided60015_contribution","stridedchain2414_incoming_valid",
  "tb221_graph_node_release_ordered","graph_collect_since","half_div_f32",
  "stridedlayout60017_edge_contribution","stridedlayout60017_divide_input",
  "stridedlayout60017_reduce","stridedlayout60017_gather","strided60015_accumulate",
  "rankn_f64_unary_command","rankn_f64_unary_value"]
 h.need(all(after[n]==before[n] for n in unchanged),"all original mathematical and qualified ownership functions remain complete")

 for path,pin in inputs.items():
  raw=h.read(path);h.need(pin==dict(bytes=len(raw),sha256=h.sha(raw)),"every complete source input unchanged")
 report=dict(schema="heptatorch.rankn-strided-retained-gradient.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
  parent=dict(bytes=len(original),sha256=h.sha(original)),source=dict(bytes=len(source),sha256=h.sha(source)),
  parent_functions=2448,functions=2478,complete_parent_inverse=True,changed_parent_functions=list(e.WRAPPERS),
  unchanged_parent_functions=2439,added_functions=list(additions),complete_alias_inverses=True,emission=emission,inputs=inputs,
  complete_transitive_dependency_identities={n:dict(bytes=len(after[n]),sha256=h.sha(after[n])) for n in sorted(dependencies)},
  unchanged_external_dependencies=sorted(external),new_external_dependencies=[],
  existing_opcodes_preserved=[60015,60016,60017],new_opcodes=[60018],chain_validation_dependency_names=sorted(guards),
  no_destruction_or_refresh_recursion_in_chain_validation=True,whole_original_functions_unchanged=unchanged,
  root_contiguous_leaf=True,intermediate_contiguous_required=False,maximum_view_depth=8,
  leaf_elements_limit=256,intermediate_elements_limit=256,view_elements_limit=4096,
  native_input_overlap_normalization=True,native_strided_gradient_gather=True,native_shared_version_graph_edge_refresh=True,
  dtype_ids=[0],ranks=[5,64],create_graph=False,retained_nonleaf_gradient=True,
  native_retained_gradient_clone_and_out_of_place_sum=True,existing_tensor_row_retention_bit_used=True,
  no_descriptor_word_repurposing=True,legacy60015_60016_retained_backward_explicitly_refused=True,
  native_executed=False,torch_executed=False,runtime_qualified=False,
  parent_runtime_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 return source,report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();source,report=compose(a.parent);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","functions","source","complete_parent_inverse")},sort_keys=True))
if __name__=="__main__":main()
