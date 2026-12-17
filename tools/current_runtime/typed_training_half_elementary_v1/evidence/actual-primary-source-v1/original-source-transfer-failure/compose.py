#!/usr/bin/env python3
"""Exact2962 Half/BFloat16 neg/square layer, whole old Half inverse and original full checks."""
import argparse,hashlib,importlib.util,json,re,stat,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT="4b7aa8d03b681fa8e8ca3e2647ff43a33f09895171c3ead79e5591c21254d4ac"
PARENT_BYTES=9649970
PREFIX="halfgraph2914_"
OWN=("compose.py","emit.py","build.py","freeze_lock.py","kernels.hepta","emission.json",
     "build-derivation.json","source-lock.json","adaptation.py")
COMMON="tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
COMMON_PIN={"bytes":17145,"sha256":"f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194"}
STRICT_PARSER="tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
STRICT_PIN={"bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"}
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}')
READONLY=("halfgraph2914_saved_state","halfgraph2914_unary_structure","halfclone2806_node_valid")
UNCHANGED=("command","command_argument","binary","half_neg_tensor","native_half_square","half_mul_tensor",
 "record","view_previous_record","mixed_original_record","record_body","binary_saved_bind",
 "halfclone2806_accumulate","halfclone2806_retained_sum","halfclone2806_seed","halfclone2806_empty_like",
 "halfad2774_leaf_valid","halfretained2914_incoming","graph_collect_since","graph_node_release",
 "release_backward_saved","graph_saved_check","f64ad_backward","f64ad_node_valid","f64ad_step",
 "typedclone2711_previous_tensor_row_release")

def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary whole source "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"physical source unchanged while read")
 need(expected is None or identity(raw)==expected,"complete frozen source "+str(path))
 return raw
def module(path,name):
 raw=read(path);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 need(read(path)==raw,"all imported source unchanged");return m
def functions(raw):
 rows=list(FUNCTION.finditer(raw));f={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(f)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique native bodies");return f
def closure(f,roots,allowed):
 todo=list(roots);done={};external=set()
 while todo:
  n=todo.pop()
  if n in done:continue
  if n not in f:
   need(n in allowed,"declared inherited machine external "+n);external.add(n);continue
  done[n]=identity(f[n]);todo.extend(m[1].decode() for m in CALL.finditer(f[n]))
 return dict(sorted(done.items())),sorted(external)
def source_paths(repository=None):
 root=ROOT if repository is None else Path(repository).resolve(strict=True);lock=json.loads(read(HERE/"source-lock.json"))
 return tuple(sorted({HERE/n for n in OWN}|{root/n for n in lock["producer_files"]}))
def inverse(source,lock):
 f=functions(source);suffix=b"".join(f[n] for n in lock["added_functions"])
 need(suffix and source.endswith(suffix),"entire ordered helper and fallback suffix");restored=source[:-len(suffix)]
 for n in reversed(lock["changed_functions"]):
  alias=PREFIX+"previous_"+n;body=f[alias].replace(("fn "+alias+"(").encode(),("fn "+n+"(").encode(),1)
  need(identity(body)==lock["original_bodies"][n] and restored.count(f[n])==1,"entire declaration-only original fallback "+n)
  restored=restored.replace(f[n],body,1)
 need(identity(restored)==dict(bytes=PARENT_BYTES,sha256=PARENT)==lock["parent_source"],"every original2962 byte and separator")
 return restored
def check(parent,source,kernels,lock,root,common):
 before,after,authored=map(functions,(parent,source,kernels))
 transition=module(HERE/"adaptation.py","halfgraph2962_complete_original_transition")
 parent_transition=transition.verify_parent(parent)
 parser=module(root/STRICT_PARSER,"halfgraph_whole_original_envelope")
 parsed_parent,parsed_source=parser.parse_source(parent),parser.parse_source(source)
 need(parsed_parent["definitions"]==before and parsed_source["definitions"]==after
  and not parsed_parent["imports"] and not parsed_parent["exports"] and not parsed_source["imports"] and not parsed_source["exports"],
  "strict complete original native source envelopes")
 need(identity(parent)==dict(bytes=PARENT_BYTES,sha256=PARENT) and len(before)==2962,"complete exact2962 parent")
 need(len(after)==lock["functions"] and set(after)==set(before)|set(lock["added_functions"]),"all and only declared candidate functions")
 changed=sorted(n for n in before if before[n]!=after[n])
 need(changed==sorted(lock["changed_functions"]) and set(authored)==set(changed)|set(lock["added_functions"]),"complete seven-body replacement and all helpers")
 need(all(after[n]==body for n,body in authored.items()),"entire frozen authored kernel bodies")
 need(inverse(source,lock)==parent and identity(source)==lock["source"] and identity(kernels)==lock["kernels"],"whole source inverse and exact identities")
 h=module(root/common.CHECKER,"halfgraph_complete_original_functions");allowed=h.external(before)
 current,external=closure(after,list(authored),allowed)
 previous,prior_external=closure(before,lock["parent_dependency_roots"],allowed)
 need(current==lock["actual_dependency_closure"] and external==lock["actual_external_closure"],"entire current dependency bodies and externals")
 need(previous==lock["parent_dependency_closure"] and prior_external==lock["parent_external_closure"],"entire actual-parent dependency bodies")
 structural=common.structural(parent,source)
 need(all(n in before and after[n]==before[n] for n in UNCHANGED),"all old numeric, leaf-layout, graph, F64 and public-route cores unchanged")
 readonly=module(root/common.READONLY,"halfgraph_complete_original_readonly")
 contract=json.loads(read(root/common.CONTRACT));allow=contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
 ro=readonly.readonly_closures(after,{"readonly_closures":{n:{"opcodes":allow} for n in READONLY}},types.SimpleNamespace(need=need))
 return dict(complete_parent_inverse=True,complete_original_fallbacks=True,
  whole_current_F64_unary_and_six_unchanged_Half_targets=parent_transition,
  changed_functions=changed,added_functions=lock["added_functions"],
  strict_native_envelopes={label:{k:v[k] for k in ("functions","blocks","instructions")}
   for label,v in (("parent",parsed_parent),("source",parsed_source))},
  complete_original_structural_checker=structural,new_complete_readonly_closures=ro,
  actual_dependency_closure=current,actual_external_closure=external,
  parent_dependency_closure=previous,parent_external_closure=prior_external,
  all_original_core_bodies={n:identity(before[n]) for n in UNCHANGED},
  no_new_descriptor_fields=True,no_new_public_opcode=True)
def compose_bytes(parent,repository=None):
 need(isinstance(parent,bytes),"complete immutable parent bytes");root=ROOT if repository is None else Path(repository).resolve(strict=True)
 captured={}
 def capture(path,expected=None):
  p=Path(path).absolute();raw=read(p,expected);need(captured.setdefault(str(p),raw)==raw,"one actual source identity");return raw
 transition=module(HERE/"adaptation.py","halfgraph2962_four_complete_python_inverses")
 original_package_inverse=transition.verify(root)
 for path in transition.source_paths(root):capture(path)
 lock=json.loads(capture(HERE/"source-lock.json"))
 need(lock["schema"]=="heptatorch.typed-training-half-elementary2975.source-lock.v1","exact whole-source lock schema")
 for n in OWN:
  if n!="source-lock.json":capture(HERE/n)
 for relative,pin in lock["producer_files"].items():capture(root/relative,pin)
 capture(root/COMMON,COMMON_PIN);capture(root/STRICT_PARSER,STRICT_PIN)
 need(identity(captured[str(HERE/"emit.py")])==lock["emitter"] and identity(captured[str(HERE/"build.py")])==lock["builder"],"whole emitter/builder identities")
 common=module(root/COMMON,"halfgraph_original_complete_common_checker")
 e=module(HERE/"emit.py","halfgraph_fixed_entire_emitter");source,kernels,emission=e.generate(parent,root)
 need(kernels==captured[str(HERE/"kernels.hepta")] and emission==json.loads(captured[str(HERE/"emission.json")]),"all full HIA bodies and every source inverse regenerated")
 b=module(HERE/"build.py","halfgraph_fixed_entire_builder");effective,build_proof=b.derive(root)
 need(build_proof==json.loads(captured[str(HERE/"build-derivation.json")]),"whole original build driver inverse regenerated")
 proof=check(parent,source,kernels,lock,root,common);f=functions(source)
 variants=[
  ("remove-original-unary-fallback",source.replace(f[PREFIX+"previous_unary"],b"",1)),
  ("alter-private-square-Saved-slot",source.replace(f[PREFIX+"saved_state"],f[PREFIX+"saved_state"].replace(b'"value":280}',b'"value":288}',1),1)),
  ("alter-square-derivative-scalar",source.replace(f[PREFIX+"square_gradient"],f[PREFIX+"square_gradient"].replace(b'"value":16384}',b'"value":0}',1),1)),
  ("alter-original-numeric-Half-guard",source.replace(f["half_neg_tensor"],f["half_neg_tensor"].replace(b'compare.ne(grad2,zero2)',b'compare.eq(grad2,zero2)',1),1)),
  ("alter-original-command-admission",source.replace(f["command_argument"],f["command_argument"].replace(b'"value":18}',b'"value":19}',1),1))]
 controls=[]
 for name,candidate in variants:
  need(candidate!=source,"actual bounded source corruption "+name)
  try:check(parent,candidate,kernels,dict(lock,source=identity(candidate)),root,common)
  except (ValueError,KeyError) as exc:controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc),complete_source_identity_rebound=True))
  else:raise ValueError("corrupted source admitted "+name)
 for p,raw in captured.items():need(read(p)==raw,"all actual complete source inputs unchanged")
 report=dict(schema="heptatorch.typed-training-half-elementary2975.source-admission.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent_source=identity(parent),source=identity(source),source_sha256=identity(source)["sha256"],functions=len(f),
  complete_emission=emission,complete_source_proof=proof,complete_original_native_driver=build_proof,
  complete_original_Half_package_inverse=original_package_inverse,
  corruption_controls=controls,inputs={p:identity(v) for p,v in sorted(captured.items())},
  all_inputs_unchanged=True,native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
 return source,report
def compose(parent_path,expected_parent_sha256=PARENT,repository=None):
 need(expected_parent_sha256==PARENT,"explicit fixed actual2962 parent")
 p=Path(parent_path).absolute();raw=read(p,dict(bytes=PARENT_BYTES,sha256=PARENT));source,report=compose_bytes(raw,repository)
 need(read(p)==raw,"whole original parent unchanged");report["inputs"][str(p)]=identity(raw);report["inputs"]=dict(sorted(report["inputs"].items()))
 return source,report
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--expected-parent-sha256",default=PARENT);p.add_argument("--repository",type=Path,default=ROOT);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 source,report=compose(a.parent,a.expected_parent_sha256,a.repository);a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source);(a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions")},sort_keys=True))
if __name__=="__main__":main()

