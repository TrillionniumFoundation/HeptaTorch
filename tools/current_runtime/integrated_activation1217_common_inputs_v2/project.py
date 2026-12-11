#!/usr/bin/env python3
"""Compose six frozen HIA repairs with complete source ancestry."""
import argparse,hashlib,importlib.util,json,re,stat,subprocess,sys
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1177_view_saved"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT_PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
PARENT_CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
FUNCTIONS=1217
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
COMPOSER="f6bf302de23d365e23b5d45037591c3bdeb262193d5df2b7ee792d1c7df3a880"
CONFIG="014629e3103dcc65b568d23d05dacd1415a030f3784b9a65fe21524c7f6f51b5"
COMPONENTS_SHA="93dc4d91fa2905d6f3c3c30063ec11eb5b4f068ac6e59a42be6a3e3be261e436"
CHANGED=set(["binary_saved_get","gradient_direct","history_backward_root","history_route_new_edges","incoming_construct","native_f32_rrelu","native_parameterized_elu_unary","partial_apply_node","record_body","retained_enable","scalar_previous_incoming_mark_preserve_targets","to_original_incoming_describe","unary"])
ADDED=set(["expm1_previous_apply_node","expm1_previous_incoming_describe","expm1_previous_unary","native_expm1_gradient_priority","native_expm1_gradient_word","native_expm1_incoming_layout","native_expm1_word","native_f32_expm1","native_f32_expm1_backward","native_f32_rsqrt","native_f32_rsqrt_backward","native_f32_softmin","native_incoming_preserve_prepare","native_incoming_preserve_replace","native_rsqrt_contiguous_stride","native_rsqrt_cube_stride","native_rsqrt_gradient_axis_order","native_rsqrt_gradient_compare_axes","native_rsqrt_gradient_priority","native_rsqrt_gradient_word","native_rsqrt_incoming_layout","native_rsqrt_multiply_words","native_rsqrt_ordered_stride","native_rsqrt_result_channels_last","native_rsqrt_result_contiguous","native_rsqrt_scaled_seed_channels_last","native_rsqrt_scaled_seed_contiguous","native_rsqrt_scaled_seed_stride","native_rsqrt_word","native_softmin_saved_alias_origin","native_softmin_saved_result_get","native_softmin_saved_result_unpack","rsqrt_previous_apply_node","rsqrt_previous_incoming_describe","rsqrt_previous_unary","softmin_output_previous_backward_root","softmin_output_previous_retained_enable","softmin_output_previous_route_new_edges","softmin_output_previous_saved_get","softmin_previous_parameterized_unary"])
LOCAL=tuple(["project.py","source_controls.py","README.md","composer.py","composer-origin.json","composition-inputs.json","components.json","source-models.json","roles.json","generic_preflight.py","preflight.py","seal.py","build_pair.py","runtime-validation-framework-derivation.json","framework-origin/generic_preflight.py","framework-origin/preflight.py","framework-origin/seal.py","framework-origin/build_pair.py","input_graph.py","input-graph-derivation.json","input-sharing-project-origin.json"])
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("Common1217 source: "+message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical complete single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (expected is None or sha(raw)==expected),"stable entire input "+str(path));return raw
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one complete exact replacement");return raw.replace(before,after,1)
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 read(RUNTIME/PARENT_DIRECTORY/"source-contract.json",PARENT_CONTRACT)
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"common1217_frozen_parent")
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
def components():
 row=json.loads(read(HERE/"components.json",COMPONENTS_SHA))
 need(set(row)=={"schema","components"} and row["schema"]=="heptatorch.common1217.frozen-component-producers.v1" and len(row["components"])==6,"all six frozen producers")
 need(len({x["name"] for x in row["components"]})==6,"unique producer names");return row["components"]
def extension(name):
 row=next(x for x in components() if x["name"]==name)
 need(set(row)=={"name","directory","project_sha256","contract_sha256"} and "/" not in row["directory"] and "\\" not in row["directory"] and row["directory"] not in ("",".",".."),"canonical producer directory")
 root=RUNTIME/row["directory"];read(root/"source-contract.json",row["contract_sha256"])
 return module(root/"project.py",row["project_sha256"],"common1217_component_"+name.replace("-","_"))
def composer():return module(HERE/"composer.py",COMPOSER,"common1217_frozen_executed_composer")
def configuration():
 cfg=json.loads(read(HERE/"composition-inputs.json",CONFIG))
 need(cfg["parent"]["sha256"]==PARENT and cfg["parent"]["project_sha256"]==PARENT_PROJECT and cfg["parent"]["contract_sha256"]==PARENT_CONTRACT and cfg["new_functions"]==FUNCTIONS and not cfg["compiler_or_native_allowed"] and not cfg["qualification_transfer_allowed"],"original draft configuration")
 need([x["name"] for x in cfg["layers"]]==[x["name"] for x in components()],"complete component order");return cfg
def compose(parent):
 need(sha(parent)==PARENT,"whole fixed final1177 parent");c=composer();cfg=configuration()
 need(c.read(cfg["parent"]["path"],PARENT)==parent,"whole physical parent source")
 sources={"baseline":parent};parts=[];added=set()
 for row in cfg["layers"]:
  own_parent=sources[row["parent"]];part=c.component(row,own_parent);p=extension(row["name"])
  need(p.apply_extension(own_parent)==part["raw"] and p.recover_parent(part["raw"])==own_parent,"complete independent production constructor and inverse "+row["name"])
  proof=p.verify_parent(own_parent,part["raw"]);need(proof["source_sha256"]==row["sha256"],"actual component source proof")
  need(not added&part["added"],"disjoint added namespaces");added|=part["added"];sources[row["name"]]=part["raw"];parts.append(part)
 need(added==ADDED and len(added)==40,"all complete added definitions")
 hooks=c.rsqrt_hooks(next(row for row in cfg["layers"] if row["name"]=="rsqrt"));current=parent;steps=[]
 for part in parts:current,step=c.apply_layer(current,part,hooks);steps.append(step)
 old=c.body_map(parent);actual=c.body_map(current)
 need(len(actual)==FUNCTIONS and set(actual)==set(old)|ADDED and {n for n in old if old[n]!=actual[n]}==CHANGED,"all and only declared common changes")
 need(calls(current)-actual.keys()==calls(parent)-old.keys() and all(calls(actual[n])<=actual.keys() for n in CHANGED|ADDED),"whole external ABI and resolved HIA calls")
 need(sha(current)==SOURCE,"exact previously checked common source");return current,steps
def construct(parent):return compose(parent)[0]
def reverse_steps(candidate,steps):
 current=candidate
 for step in reversed(steps):
  need(sha(current)==step["after_source_sha256"],"whole inverse successor identity");suffix=step["native_suffix"].encode()
  if suffix:need(current.endswith(suffix),"complete native suffix");current=current[:-len(suffix)]
  for row in reversed(step["replacements"]):current=once(current,row["after"].encode(),row["before"].encode())
  need(sha(current)==step["before_source_sha256"],"whole inverse predecessor identity")
 need(sha(current)==PARENT,"entire common source inverse");return current
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"entire common candidate")
 cfg=configuration();parent=read(cfg["parent"]["path"],PARENT);expected,steps=compose(parent)
 need(candidate==expected and reverse_steps(candidate,steps)==parent,"both whole common source directions");return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate);need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"original parser limits")
 sigs=signatures(parsed["definitions"]);[alpha().audit(body,sigs,True) for body in parsed["definitions"].values()]
 return parsed
def verify_framework(watched):
 path=HERE/"runtime-validation-framework-derivation.json";raw=read(path);record=json.loads(raw)
 need(set(record)=={"schema","files"} and record["schema"]=="heptatorch.common1217.complete-framework-inverse.v1","complete framework inverse schema")
 need(set(record["files"])=={"generic_preflight.py","preflight.py","seal.py","build_pair.py"},"all four original frameworks");watched[path]=raw
 for name,row in record["files"].items():
  need(set(row)=={"origin","original_sha256","derived_sha256","edits"},"all framework provenance fields")
  rel=PurePosixPath(row["origin"]);need(str(rel)==row["origin"] and not rel.is_absolute() and not {"",".",".."}&set(rel.parts) and "\\" not in row["origin"],"canonical framework path")
  origin=RUNTIME/row["origin"];before=read(origin,row["original_sha256"]);copy=read(HERE/"framework-origin"/name,row["original_sha256"]);after=read(HERE/name,row["derived_sha256"])
  need(copy==before,"complete original framework copy");expected=before
  for edit in row["edits"]:
   need(set(edit)=={"before","after","count"} and edit["count"]==1,"one exact metadata-only framework edit")
   expected=once(expected,edit["before"].encode(),edit["after"].encode())
  need(expected==after,"entire framework derivation");inverse=after
  for edit in reversed(row["edits"]):inverse=once(inverse,edit["after"].encode(),edit["before"].encode())
  need(inverse==before,"all original framework bytes recovered")
  watched[origin]=before;watched[HERE/"framework-origin"/name]=copy;watched[HERE/name]=after
 return record
def verify_composer(watched):
 path=HERE/"composer-origin.json";raw=read(path);row=json.loads(raw);watched[path]=raw
 need(row["schema"]=="heptatorch.common1217.executed-composer-origin.v1" and row["source_sha256"]==COMPOSER and row["configuration_sha256"]==CONFIG and row["full_original_bytes_unchanged"] is True,"exact executed composer origin")
 for local,original,pin in (("composer.py",row["source_path"],COMPOSER),("composition-inputs.json",row["configuration_path"],CONFIG)):
  a=read(HERE/local,pin);b=read(Path(original),pin);need(a==b,"whole original composer/config bytes")
  watched[HERE/local]=a;watched[Path(original)]=b
 result=Path(row["original_success_report_path"]);r=read(result,row["original_success_report_sha256"]);proof=json.loads(r);watched[result]=r
 need(proof["source_sha256"]==SOURCE and proof["functions"]==FUNCTIONS and proof["all_combined_layers_have_complete_byte_inverses"] and proof["all_independent_components_reconstructed_byte_for_byte"] and proof["original_parser_and_global_SSA_passed"],"actual original composition result")
 return row
def _model_tool_payload(row):
 need(isinstance(row,dict) and row.get("isError") is False and row.get("structuredContent") is None and isinstance(row.get("content"),list) and len(row["content"])==1 and row["content"][0].get("type")=="text","one actual successful original tool response")
 return json.loads(row["content"][0]["text"])
def verify_terminal_state(item,terminal):
 need(terminal["job_id"]==item["job_id"] and terminal["state"]=="succeeded" and type(terminal["exit_code"]) is int and terminal["exit_code"]==0,"exact successful original model job")
 for key in ("audit_recorded","output_complete","output_durable","terminal_publication_confirmed"):need(terminal[key] is True,"actual complete model terminal "+key)
 for key in ("automatic_retry","cancelled","timed_out"):need(terminal[key] is False,"no retry, cancellation or timeout "+key)
 need(terminal["terminal_publication_protocol"]==1 and re.fullmatch("[0-9a-f]{32}",terminal["launch_nonce"]) is not None,"actual original terminal publication")
 for stream,count in (("stdout",item["stdout_bytes"]),("stderr",0)):
  need(terminal["log_bytes"][stream]==dict(seen=count,stored=count) and terminal["log_errors"][stream] is None and terminal["log_synced"][stream] is True and terminal["log_truncated"][stream] is False,"entire actual durable model "+stream)
 return terminal
def verify_model_authority(item,raw):
 row=json.loads(raw);name=item["name"]
 if name=="rrelu":
  need(row["source_sha256"]==SOURCE,"bound RReLU authority source")
  terminal=_model_tool_payload(row["actual_status_tool_response"]);output=_model_tool_payload(row["actual_full_output_tool_response"])
 elif name=="incoming-cache":
  terminal=_model_tool_payload(row["authority"]);output=_model_tool_payload(row["output"])
 elif name=="preserve-marker":
  need(row["source_sha256"]==SOURCE,"bound marker authority source");terminal=row["authoritative_status"];output=row["complete_output"]
 else:
  need(name=="softmin-saved-alias","one explicit actual authority layout");terminal=row;output=None
 verify_terminal_state(item,terminal)
 if output is not None:
  need(output["job_id"]==item["job_id"] and output["audit_recorded"] is True,"same actual complete output job")
  for stream,count in (("stdout",item["stdout_bytes"]),("stderr",0)):
   part=output[stream];data=part["text"].encode()
   need(part["offset"]==0 and part["next_offset"]==part["size"]==len(data)==count and part["eof"] is True and bytes.fromhex(part["bytes_hex"])==data,"all actual output bytes and EOF "+stream)
 return terminal
def verify_models(watched):
 path=HERE/"source-models.json";raw=read(path);row=json.loads(raw);watched[path]=raw
 need(set(row)=={"schema","source_sha256","models"} and row["schema"]=="heptatorch.common1217.actual-source-model-bindings.v1" and row["source_sha256"]==SOURCE,"fixed common model bindings")
 need({x["name"] for x in row["models"]}=={"rrelu","incoming-cache","preserve-marker","softmin-saved-alias"} and len(row["models"])==4,"all four common interaction models")
 for item in row["models"]:
  need(set(item)=={"name","report","report_sha256","authority","authority_sha256","required_equal","required_lengths","job_id","stdout_bytes"},"complete actual model roles")
  report_path=Path(item["report"]);report=read(report_path,item["report_sha256"]);actual=json.loads(report)
  authority_path=Path(item["authority"]);authority=read(authority_path,item["authority_sha256"])
  verify_model_authority(item,authority)
  watched[report_path]=report;watched[authority_path]=authority;need(actual["source_sha256"]==SOURCE,"same entire common model source")
  for key,value in item["required_equal"].items():need(key in actual and type(actual[key]) is type(value) and actual[key]==value,"actual model predicate "+item["name"]+" "+key)
  for key,count in item["required_lengths"].items():need(isinstance(actual.get(key),list) and len(actual[key])==count,"all original model entries "+item["name"]+" "+key)
 return row
def expected_contract():
 roles=json.loads(read(HERE/"roles.json"));need(roles==dict(schema="heptatorch.common1217.complete-local-roles.v1",files=list(LOCAL)) and len(set(LOCAL))==len(LOCAL),"explicit complete local roles")
 return dict(schema="heptatorch.common1217.source-contract.v1",parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,
  source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),unchanged_original_functions=1164,
  local_inputs={n:sha(read(HERE/n)) for n in LOCAL},frozen_component_producers=components(),original_composer_sha256=COMPOSER,original_configuration_sha256=CONFIG,
  complete_layer_byte_inverses=True,all_independent_component_production_constructors_checked=True,all_native_kernel_suffixes_unchanged=True,
  original_parser_parameter_limit=16,shared_hooks_explicit_union_of_graph82_and_graph83=True,native_execution_performed=False,native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize,"unoptimized CPython3.12")
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"entire common source contract");return actual
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one fixed source repository");watched={}
 def add(path,raw):
  path=Path(path);need(path not in watched or watched[path]==raw,"one complete physical identity");watched[path]=raw
 graph=module(HERE/"input_graph.py","cdc4c4c7caf5a1cefc21f1133402cc14f35b32a4c93597be1f6fdb598b28811c","common1217_explicit_input_graph")
 for path,raw in graph.collect(base(),[extension(x["name"]) for x in components()],components(),read).items():add(path,raw)
 graph.verify_project_origin(HERE/"project.py",HERE/"input-sharing-project-origin.json",read,watched)
 for name,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):add(RUNTIME/PARENT_DIRECTORY/name,read(RUNTIME/PARENT_DIRECTORY/name,pin))
 for row in components():
  for name,key in (("project.py","project_sha256"),("source-contract.json","contract_sha256")):
   path=RUNTIME/row["directory"]/name;add(path,read(path,row[key]))
 for name,pin in contract()["local_inputs"].items():add(HERE/name,read(HERE/name,pin))
 add(HERE/"source-contract.json",read(HERE/"source-contract.json"));cfg=configuration()
 add(Path(cfg["parent"]["path"]),read(cfg["parent"]["path"],PARENT))
 for row in cfg["layers"]:add(Path(row["source"]),read(row["source"],row["sha256"]))
 verify_framework(watched);verify_composer(watched);verify_models(watched);signatures({},watched)
 return watched
def apply_extension(parent):
 candidate=construct(parent);need(sha(candidate)==source_sha256(),"bound entire common candidate");return candidate
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"whole parent/candidate identities")
 expected,steps=compose(parent);need(expected==candidate and reverse_steps(candidate,steps)==parent,"whole common composition and inverse");parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),
  unchanged_original_functions=1164,complete_parent_byte_inverse=True,independent_component_constructors_and_inverses=True,whole_layer_byte_inverses=True,
  component_layers=[{k:s[k] for k in ("name","before_source_sha256","after_source_sha256","independent_source_sha256","functions","changed","added","aliases","native_suffix_sha256","native_suffix_bytes")} for s in steps],
  exact_shared_hook_unions=next(s["explicit_overlaps"] for s in steps if s["name"]=="rsqrt"),native_execution_performed=False,native_qualification_transferred=False)
def project(fixed858):return apply_extension(base().project(fixed858))
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"entire original ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all complete actual inputs bound")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"whole actual parent to original800 ancestry")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete inputs unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original));return original,proof
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 args=a.parse_args();watched=verify_inputs();parent=read(args.parent_source.resolve(strict=True),PARENT)
 candidate=apply_extension(parent);proof=verify_complete(read(args.fixed858_source.resolve(strict=True),FIXED858),candidate)
 args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(candidate)
 (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
 _,steps=compose(parent);(args.output/"complete-layer-inverses.json").write_text(json.dumps(steps,sort_keys=True,indent=2)+"\n")
 subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),"--runtime",str(args.output/"aggregate.hepta"),"--name","integrated-activation1217-common","--prefix","common1217","--output",str(args.output/"source")],check=True)
 need(all(read(path)==raw for path,raw in watched.items()),"every complete source input unchanged")
 print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)
if __name__=="__main__":main()
