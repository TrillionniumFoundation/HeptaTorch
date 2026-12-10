#!/usr/bin/env python3
"""Mutate the complete executing1119 source and execute the original111 ancestor gate once."""
import argparse,ast,importlib.util,json,re,subprocess,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_LOCAL=215
NAN_LOCAL=62
COMPOSITION_LOCAL=8
LOCAL_CONTROLS=PARENT_LOCAL+NAN_LOCAL+COMPOSITION_LOCAL
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def global_mutant(p,original,damaged,actual):
 if damaged==original[:-1]:return actual[:-1]
 if damaged==original+b"\n":return actual+b"\n"
 for invalid in (b"wrong_runtime",b"invalid_runtime",b"incorrect_runtime"):
  if damaged==original.replace(b"heptatorch_runtime",invalid,1):return p.replace(actual,b"heptatorch_runtime\n",invalid+b"\n")
 return None
def integrate_parent_body(p,name,body,flexible=False):
 result=body;changes=[]
 for fn,before,after,original_before,original_after in p.integration_hooks():
  if fn!=name:continue
  if flexible and result.count(before)!=1:
   if fn=="record_body":
    matches=list(re.finditer(rb"  v378:u64 = select\((\w+),v377,v363\)\n",result))
    p.need(len(matches)==1,"one original damaged Saved-input result")
    before=matches[0][0];prior=matches[0][1]
    after=p.replace(after,b"bool.or(prelu_save_input,nan_to_num_selected)",b"bool.or("+prior+b",nan_to_num_selected)")
   elif fn=="gradient_direct":
    matches=list(re.finditer(rb"  direct_edge:bool = bool.or\(v11,(\w+)\)\n",result))
    p.need(len(matches)==1,"one original damaged direct-edge result")
    before=matches[0][0];prior=matches[0][1]
    after=p.replace(after,b"bool.or(prelu_or_previous,nan_to_num_selected)",b"bool.or("+prior+b",nan_to_num_selected)")
   elif fn=="to_original_incoming_describe":
    p.need(result.count(original_before)==1,"only removed PReLU incoming hook may expose original F32 branch")
    before,after=original_before,original_after
   elif fn=="native_incoming_mark_merge_preserve_targets":
    matches=list(re.finditer(rb"  mul_preserve:bool = ([^\n]+)\n",result))
    p.need(len(matches)==1,"one original damaged preservation result")
    before=matches[0][0]
    after=p.replace(after,b"  nan_to_num_previous_preserve:bool = bool.or(previous_mul_preserve,prelu_preserve)\n",
      b"  nan_to_num_previous_preserve:bool = "+matches[0][1]+b"\n")
   else:raise ValueError("undeclared flexible source mutation")
  result=p.replace(result,before,after);changes.append((before,after))
 alias=p.nan_component().RENAMED.get(name,name)
 if alias!=name:
  before=("fn "+name+"(").encode();after=("fn "+alias+"(").encode()
  result=p.replace(result,before,after);changes.append((before,after))
 inverse=result
 for before,after in reversed(changes):inverse=p.replace(inverse,after,before)
 p.need(inverse==body,"whole original damaged parent function preserved by the explicit integration")
 return alias,result
def lift_parent(p,parent,damaged,candidate):
 top=global_mutant(p,parent,damaged,candidate)
 if top is not None:return top
 old,new,actual=p.bodies(parent),p.bodies(damaged),p.bodies(candidate)
 removed=set(old)-set(new);changed={n for n in old.keys()&new.keys() if old[n]!=new[n]}
 p.need(not(new.keys()-old.keys()) and len(removed|changed)==1,"one entire original corrected1102 source mutation")
 name=next(iter(removed|changed))
 p.need(p.replace(parent,old[name],b"" if name in removed else new[name])==damaged,"all other corrected parent bytes unchanged")
 target,expected=integrate_parent_body(p,name,old[name])
 p.need(actual[target]==expected,"whole executing1119 parent body before mutation")
 if name in removed:return p.replace(candidate,actual[target],b"")
 target2,body=integrate_parent_body(p,name,new[name],True);p.need(target2==target,"same actual mutated function")
 return p.replace(candidate,actual[target],body)
def lift_nan(p,independent,damaged,candidate,label,parent):
 top=global_mutant(p,independent,damaged,candidate)
 if top is not None:return top
 m=p.nan_component()
 for index,(name,before,after) in enumerate(m.EXTRA_HOOKS):
  if label=="remove-integration-"+str(index)+"-"+name:
   p.need(damaged==p.replace(independent,after,before),"complete original NanToNum missing-hook mutation")
   hook=next(row for row in p.integration_hooks() if row[0]==name and row[3]==before and row[4]==after)
   return p.replace(candidate,hook[2],hook[1])
 old,new,actual=p.bodies(independent),p.bodies(damaged),p.bodies(candidate)
 removed=set(old)-set(new);changed={n for n in old.keys()&new.keys() if old[n]!=new[n]}
 p.need(not(new.keys()-old.keys()) and len(removed|changed)==1,"one full original NanToNum source mutation")
 name=next(iter(removed|changed))
 p.need(p.replace(independent,old[name],b"" if name in removed else new[name])==damaged,"all other independent NanToNum bytes unchanged")
 if name in m.RENAMED.values():
  original=next(k for k,v in m.RENAMED.items() if v==name)
  expected=p.replace(p.bodies(parent)[original],("fn "+original+"(").encode(),("fn "+name+"(").encode())
  p.need(name in removed and actual[name]==expected,"delete the complete actual current predecessor dispatch")
 else:p.need(actual[name]==old[name],"entire independently sealed numerical/helper/dispatcher body")
 return p.replace(candidate,actual[name],b"" if name in removed else new[name])
def composition_variants(p,candidate):
 rows=p.bodies(candidate)
 edits=[
  ("incoming-boolean-order","to_original_incoming_describe",
   b"nan_to_num_previous(v0,v1,v2,v3,v6,v8,v11,v33,prelu_selected,f32_mul_selected)",
   b"nan_to_num_previous(v0,v1,v2,v3,v6,v8,v11,v33,f32_mul_selected,prelu_selected)"),
  ("incoming-prelu-edge","to_original_incoming_describe",b"prelu_layout(ns,ny,ne,nz)",b"prelu_layout(ns,ny,nz,ne)"),
  ("incoming-old-mul-flag","to_original_incoming_describe",
   b"prelu_previous(ns,ny,nt,ne,nz,nd,no,nr,nm)",b"prelu_previous(ns,ny,nt,ne,nz,nd,no,nr,np)"),
  ("input-saved-graph","record_body",b'nan_to_num_graph:u64 = const() {"value":78}',b'nan_to_num_graph:u64 = const() {"value":77}'),
  ("input-prior-prelu-membership","record_body",b"bool.or(prelu_save_input,nan_to_num_selected)",b"bool.or(selu_or_previous,nan_to_num_selected)"),
  ("direct-prior-membership","gradient_direct",b"bool.or(prelu_or_previous,nan_to_num_selected)",b"bool.or(mish_or_previous,nan_to_num_selected)"),
  ("merge-prior-prelu","native_incoming_mark_merge_preserve_targets",
   b"nan_to_num_previous_preserve:bool = bool.or(previous_mul_preserve,prelu_preserve)",
   b"nan_to_num_previous_preserve:bool = compare.ne(select_other,zero_select)"),
  ("previous-autograd-dispatch","partial_apply_node",
   b'"function":"nan_to_num_previous_apply_node"',b'"function":"prelu_previous_apply_node"'),
 ]
 p.need(len(edits)==COMPOSITION_LOCAL,"all eight independent cross-layer source mutations")
 return [(label,p.replace(candidate,rows[fn],p.replace(rows[fn],before,after))) for label,fn,before,after in edits]
def local_variants(p,parent,candidate):
 pm=p.base();unfixed1102=pm.recover_parent(parent);pc=load(pm.HERE/"source_controls.py","actual1119_original_corrected1102_controls")
 variants=pc.local_variants(pm,unfixed1102,parent);p.need(len(variants)==PARENT_LOCAL,"all215 corrected parent variants")
 result=[]
 for label,damaged,origin in variants:
  result.append(("parent1102abi/"+label,lift_parent(p,parent,damaged,candidate),
   dict(parent_mutant_sha256=p.sha(damaged),original=origin,actual_complete_executing_source_mutated=True)))
 _,independent=p.standalone(parent);m=p.nan_component();nc=load(m.HERE/"source_controls.py","actual1119_original_nan_controls")
 variants=nc.corruptions(m,independent);p.need(len(variants)==NAN_LOCAL,"all62 final NanToNum variants")
 for label,damaged in variants:
  result.append(("nan/"+label,lift_nan(p,independent,damaged,candidate,label,parent),
   dict(component_mutant_sha256=p.sha(damaged),actual_complete_executing_source_mutated=True)))
 for label,damaged in composition_variants(p,candidate):
  result.append(("composition/"+label,damaged,dict(actual_complete_executing_source_mutated=True)))
 p.need(len(result)==len({name for name,_,_ in result})==LOCAL_CONTROLS,"all285 distinct complete actual-source mutations")
 return result
def interpret(p,fragment,environment):
 values=dict(environment)
 for line in fragment.decode().splitlines():
  match=re.fullmatch(r"  (\w+):(u64|bool) = (const|compare.eq|compare.ne|bool.or|select|int.add.wrap|call)\(([^)]*)\)(?: (\{.*\}))?",line)
  p.need(match is not None,"complete actual combined predicate instruction")
  target,typ,op,args,attributes=match.groups();p.need(target not in values,"unique actual predicate SSA")
  argv=[values[x] for x in args.split(",")] if args else []
  if op=="const":p.need(not argv and attributes is not None,"exact const ABI");result=json.loads(attributes)["value"]
  elif op in ("compare.eq","compare.ne"):
   p.need(len(argv)==2 and attributes is None,"exact comparison ABI")
   result=(argv[0]==argv[1]) if op=="compare.eq" else (argv[0]!=argv[1])
  elif op=="bool.or":
   p.need(len(argv)==2 and all(type(v) is bool for v in argv) and attributes is None,"exact bool union")
   result=argv[0] or argv[1]
  elif op=="select":
   p.need(len(argv)==3 and type(argv[0]) is bool and attributes is None,"exact select ABI")
   result=argv[1] if argv[0] else argv[2]
  elif op=="int.add.wrap":
   p.need(len(argv)==2 and all(type(v) is int for v in argv) and attributes is None,"exact word add")
   result=(argv[0]+argv[1])&((1<<64)-1)
  else:
   function=json.loads(attributes)["function"]
   if function=="dptr":
    p.need(argv==["Owner",23],"actual selected descriptor operands");result=4096
   else:
    p.need(function=="getw" and argv==["Owner",4136],"actual operation field read at descriptor+40")
    result=environment["__graph"]
  p.need(type(result) is (bool if typ=="bool" else int),"exact typed source result")
  values[target]=result
 return values
def shared_semantics(p,parent,candidate):
 legacy=p.base().base();pm=legacy.base();rows=p.bodies(candidate);cases=0;hooks=legacy.integration_hooks();nan_hooks=p.integration_hooks()
 for name,_,after,prefix,_,_ in pm.selu_hooks():
  fragment=prefix+after
  if name in ("record_body","gradient_direct"):
   item=next(r for r in hooks if r[0]==name and (name!="record_body" or b"v378:u64" in r[1]))
   fragment=p.replace(fragment,item[1],item[2])
  if name in ("record_body","gradient_direct"):
   nan_hook=next(row for row in nan_hooks if row[0]==name)
   fragment=p.replace(fragment,nan_hook[1],nan_hook[2])
  p.need(rows[name].count(fragment)==1,"actual whole composed three-operation membership prefix")
  operation=next(r[2] for r in pm.component("selu").HOOKS if r[0]==name)
  for graph in range(81):
   for inherited in (False,True):
    for other in (False,True):
     env={operation:graph,"mish_or_previous":inherited,"v377":37,"v363":19,"v11":other,"v352":other}
     observed=interpret(p,fragment,env);union=inherited or graph in (75,76,77,78)
     if name=="record_body":p.need(observed["v378"]==(37 if union else 19),"actual Saved input union includes PReLU")
     elif name=="gradient_direct":p.need(observed["direct_edge"]==(other or union),"actual direct-edge union includes PReLU")
     else:p.need(observed["owned_contribution"]==(other or inherited or graph in (75,76)),"old owned hook preserved; PReLU uses its earlier explicit layout branch")
     cases+=1
 for name,_,after,prefix,_,_ in pm.selu_extra_hooks():
  fragment=prefix+after;p.need(rows[name].count(fragment)==1,"complete inherited layout/preservation source block")
  for graph in range(81):
   for first in (False,True):
    for second in (False,True):
     if name=="scalar_previous_incoming_mark_preserve_targets":
      observed=interpret(p,fragment,dict(v61=graph,mish_preserve_previous=first,mish_preserve_selected=second))
      p.need(observed["v63"]==(first or second or graph in (75,76)),"unchanged actual older contribution preservation")
     else:
      observed=interpret(p,fragment,dict(lgo=graph,mish_or_tanhshrink_layout=first,elu_graph_match=second))
      p.need(observed["silu_or_elu_layout"]==(first or second or graph==76),"unchanged SELU-only same-shape layout")
     cases+=1
 weight=next(r for r in hooks if r[0]=="record_body" and b"v381:u64" in r[1])[2]
 p.need(rows["record_body"].count(weight)==1,"actual second-parent Saved-weight source")
 for graph in range(81):
  for old_enabled in (False,True):
   for previous in (19,23):
    observed=interpret(p,weight,dict(logsigmoid_selected=old_enabled,prelu_selected=graph==77,v377=37,logsigmoid_previous_save_b=previous))
    p.need(observed["v381"]==(37 if old_enabled or graph==77 else previous),"actual Saved-weight union")
    cases+=1
 merge=next(r for r in hooks if r[0]=="native_incoming_mark_merge_preserve_targets")[2]
 nan_hook=next(row for row in nan_hooks if row[0]=="native_incoming_mark_merge_preserve_targets")
 merge=p.replace(merge,nan_hook[1],nan_hook[2])
 p.need(rows["native_incoming_mark_merge_preserve_targets"].count(merge)==1,"actual complete PReLU merge preservation block")
 for graph in range(81):
  for previous in (0,1):
   observed=interpret(p,merge,dict(select_other=previous,zero_select=0,select_s="Owner",select_node=23,__graph=graph))
   p.need(observed["mul_preserve"]==(bool(previous) or graph in (77,78)),"actual selected operation and preservation union")
   cases+=1
 p.need(cases==2106,"every graph0..80 combined membership truth assignment")
 return dict(status="PASS_ACTUAL_SOURCE_MEMBERSHIP_INTERPRETATION_ONLY",cases=cases,graph_domain=[0,80],
  source_sha256=p.sha(candidate),native_runtime_executed=False)
SHARED_REPLACEMENTS=json.loads("[[\" pm=p.base();rows=p.bodies(candidate);cases=0;hooks=p.integration_hooks()\",\" legacy=p.base().base();pm=legacy.base();rows=p.bodies(candidate);cases=0;hooks=legacy.integration_hooks();nan_hooks=p.integration_hooks()\"],[\"  p.need(rows[name].count(fragment)==1,\\\"actual whole composed three-operation membership prefix\\\")\",\"  if name in (\\\"record_body\\\",\\\"gradient_direct\\\"):\\n   nan_hook=next(row for row in nan_hooks if row[0]==name)\\n   fragment=p.replace(fragment,nan_hook[1],nan_hook[2])\\n  p.need(rows[name].count(fragment)==1,\\\"actual whole composed three-operation membership prefix\\\")\"],[\"union=inherited or graph in (75,76,77)\",\"union=inherited or graph in (75,76,77,78)\"],[\" merge=next(r for r in hooks if r[0]==\\\"native_incoming_mark_merge_preserve_targets\\\")[2]\",\" merge=next(r for r in hooks if r[0]==\\\"native_incoming_mark_merge_preserve_targets\\\")[2]\\n nan_hook=next(row for row in nan_hooks if row[0]==\\\"native_incoming_mark_merge_preserve_targets\\\")\\n merge=p.replace(merge,nan_hook[1],nan_hook[2])\"],[\"observed[\\\"mul_preserve\\\"]==(bool(previous) or graph==77)\",\"observed[\\\"mul_preserve\\\"]==(bool(previous) or graph in (77,78))\"]]")
def source_function(raw,name):
 tree=ast.parse(raw.decode());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
 if len(nodes)!=1:raise ValueError("one complete original comparison function")
 return ast.get_source_segment(raw.decode(),nodes[0]).encode()
def verify_legacy_predicate_derivation(p):
 legacy=p.base().base();path=legacy.HERE/"source_controls.py"
 original=p.read(path,legacy.contract()["local_inputs"]["source_controls.py"]);actual=p.read(HERE/"source_controls.py")
 old=source_function(original,"shared_semantics");new=source_function(actual,"shared_semantics");expected=old
 for before,after in SHARED_REPLACEMENTS:expected=p.replace(expected,before.encode(),after.encode())
 p.need(expected==new,"entire original membership predicate except explicit registered graph78 composition")
 inverse=new
 for before,after in reversed(SHARED_REPLACEMENTS):inverse=p.replace(inverse,after.encode(),before.encode())
 p.need(inverse==old and source_function(actual,"interpret")==source_function(original,"interpret"),
  "whole original membership comparator inverse and byte-identical actual-HIA predicate interpreter")
 return dict(original_source_sha256=p.sha(original),original_membership_sha256=p.sha(old),derived_membership_sha256=p.sha(new),
  complete_original_membership_inverse=True,original_interpreter_unchanged=True,
  replacements=[dict(before=a,after=b) for a,b in SHARED_REPLACEMENTS])
def incoming_routes(p,candidate):
 body=p.bodies(candidate)["to_original_incoming_describe"].decode()
 marker="  nan_to_num_graph:u64 =";p.need(body.count(marker)==1,"one actual NanToNum incoming dispatch prefix")
 start=body.index(marker);end=body.index("\nblock ",start)
 blocks={}
 for m in re.finditer(r"(?m)^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",body,re.M|re.S):
  p.need(m[1] not in blocks,"unique actual incoming block")
  blocks[m[1]]=([v.split(":")[0] for v in m[2].split(",")] if m[2] else [],[x.strip() for x in m[3].splitlines() if x.strip()])
 blocks["__actual_new_prefix"]=([],[x.strip() for x in body[start:end].splitlines() if x.strip()])
 stops={"nan_to_num_layout","prelu_layout","f32_mul_candidate","f32_mul_existing"}
 def run(initial):
  label="__actual_new_prefix";env=dict(initial);values=[]
  for _ in range(5):
   if label in stops:return label,values
   p.need(label in blocks,"actual bounded incoming destination");params,lines=blocks[label]
   if label!="__actual_new_prefix":
    p.need(len(params)==len(values),"actual incoming block ABI");env=dict(zip(params,values))
   for line in lines:
    if line.startswith("branch "):
     m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
     p.need(m is not None and type(env[m[1]]) is bool,"typed actual incoming branch")
     selected=2 if env[m[1]] else 4;label=m[selected];values=[env[v] for v in m[selected+1].split(",")] if m[selected+1] else [];break
    m=re.fullmatch(r"(\w+):(u64|bool) = (const|compare.eq)\(([^)]*)\)(?: (\{.*\}))?",line)
    p.need(m is not None,"all actual new incoming predicate instructions interpreted")
    out,typ,op,args,attr=m.groups();p.need(out not in env,"unique actual incoming SSA result")
    operands=[env[v] for v in args.split(",")] if args else []
    if op=="const":p.need(not operands and attr is not None,"actual const ABI");value=json.loads(attr)["value"]
    else:p.need(len(operands)==2 and attr is None,"actual equality ABI");value=operands[0]==operands[1]
    p.need(type(value) is (bool if typ=="bool" else int),"actual predicate result type");env[out]=value
   else:raise ValueError("actual incoming block has no terminal")
  raise ValueError("unbounded incoming source predicate")
 rows=[]
 for graph in range(81):
  for old_mul in (False,True):
   for edge in (0,1):
    env=dict(v0="Owner",v1=23,v2=29,v3=edge,v6=0,v8=0,v11=graph,v33=True,
      prelu_selected=graph==77,f32_mul_selected=old_mul)
    actual=run(env)
    if graph==78:expected=("nan_to_num_layout",["Owner",23])
    elif graph==77:expected=("prelu_layout",["Owner",23,edge,0])
    elif old_mul:expected=("f32_mul_candidate",["Owner",23,29,edge])
    else:expected=("f32_mul_existing",["Owner",23,29,edge,0,0,graph,True])
    p.need(actual==expected,"actual NanToNum/PReLU/previous incoming route and every argument")
    rows.append([graph,old_mul,edge,*actual])
 p.need(len(rows)==324,"all graph0..80, prior-mul flags and first/second PReLU edges")
 return dict(status="PASS_ACTUAL_COMBINED_INCOMING_ROUTES_ONLY",cases=len(rows),
  transcript_sha256=p.sha(json.dumps(rows,separators=(",",":"),sort_keys=True).encode()),source_sha256=p.sha(candidate),
  native_execution_performed=False)
def run_local(p,parent,candidate):
 derivation=verify_legacy_predicate_derivation(p)
 memberships=shared_semantics(p,parent,candidate)
 routes=incoming_routes(p,candidate);route_refusals=[]
 for label,damaged in composition_variants(p,candidate)[:3]:
  try:incoming_routes(p,damaged)
  except (ValueError,KeyError):route_refusals.append(label)
  else:raise ValueError("actual incoming predicate admitted corrupted dispatch: "+label)
 p.need(len(route_refusals)==3,"all semantic incoming-route corruptions refused")
 original1063=p.common1063(parent)
 refresh=p.component("refresh");guard=load(refresh.HERE/"guard_controls.py","actual1119_frozen_refresh_guards")
 refresh_report=guard.observe(refresh,original1063,candidate)
 metadata=p.component("metadata");guard=load(metadata.HERE/"guard_controls.py","actual1119_frozen_metadata_guards")
 metadata_report=guard.observe(metadata,original1063,candidate)
 abi=load(p.nan_component().HERE/"check_source_abi.py","actual1119_complete_source_interfaces")
 scope=types.SimpleNamespace(ADDED=p.ADDED|p.prelu_component().ADDED,
  CHANGED=p.CHANGED|p.prelu_component().CHANGED,bodies=p.bodies)
 interfaces=abi.observe(scope,candidate)
 p.need(len(interfaces["functions"])==42,"complete42 new or shared PReLU and NanToNum function interfaces")
 parsed=p.generic_parse(candidate);rows=[]
 for name,damaged,origin in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"entire executing source changed")
  refusals=0
  for admit in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:admit()
   except (ValueError,KeyError):refusals+=1
   else:raise AssertionError("damaged actual1119 source admitted: "+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),origin=origin,production_refusals=refusals))
 p.need(len(rows)==LOCAL_CONTROLS and all(row["production_refusals"]==2 for row in rows),
  "all285 complete source variants refused by both production paths")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=LOCAL_CONTROLS,production_refusals=2*LOCAL_CONTROLS,controls=rows,
  all215_corrected_parent_mutations_preserved=True,all62_nan_mutations_preserved=True,
  composition_mutations=COMPOSITION_LOCAL,original_comparator_derivation=derivation,
  shared_membership=memberships,incoming_routes=routes,incoming_semantic_refusals=route_refusals,
  static_interfaces=interfaces,original_generic_parser_passed=True,parsed_blocks=parsed["blocks"],
  refresh_guards=refresh_report,metadata_guards=metadata_report,
  native_execution_performed=False,numerical_qualification_transferred=False)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,required=True,type=Path)
 parser.add_argument("--local-only",action="store_true");args=parser.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","actual1119_source_controls_project");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);p.generic_parse(candidate);proof=p.verify_parent(parent,candidate)
 local=run_local(p,parent,candidate);inherited=None;process=None
 args.output.parent.mkdir(parents=True,exist_ok=True)
 local_path=args.output.with_suffix(".local.json")
 with local_path.open("x") as f:json.dump(local,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(dict(stage="all285-local-controls",source_sha256=p.sha(candidate),
  corrupted_candidates=LOCAL_CONTROLS,production_refusals=2*LOCAL_CONTROLS,
  membership_cases=local["shared_membership"]["cases"],incoming_route_cases=local["incoming_routes"]["cases"])),flush=True)
 if not args.local_only:
  abi=p.base();old1102=abi.recover_parent(parent);module1102=abi.base()
  original1083=module1102.recover_parent(old1102);module1083=module1102.base()
  original1063=module1083.recover_parent(original1083);module1063=module1083.base()
  original1056=module1063.recover_parent(original1063)
  p.need(p.sha(original1063)==p.COMMON1063,"one complete original1063 source for inherited gate")
  directory=args.output.parent/"inherited-source-controls";directory.mkdir(parents=True,exist_ok=False)
  parent_path=directory/"original1056.hepta";parent_path.write_bytes(original1056);report=directory/"report.json"
  argv=[sys.executable,"-I","-S","-B",str(module1063.HERE/"source_controls.py"),
   "--parent-source",str(parent_path),"--fixed858-source",str(args.fixed858_source),"--output",str(report)]
  started=time.monotonic()
  with (directory/"stdout").open("xb") as stdout,(directory/"stderr").open("xb") as stderr:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
   stdout_EOF=True,stderr_EOF=True,stdout_bytes=(directory/"stdout").stat().st_size,
   stderr_bytes=(directory/"stderr").stat().st_size,
   stdout_sha256=p.sha((directory/"stdout").read_bytes()),stderr_sha256=p.sha((directory/"stderr").read_bytes()))
  p.need(child.returncode==0,"all original111 source controls execute exactly once")
  inherited=json.loads(p.read(report.resolve(strict=True)))
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.COMMON1063
   and inherited["functions"]==1063 and inherited["corrupted_candidates"]==111 and inherited["production_refusals"]==222
   and inherited["all_inputs_unchanged"] and parent_path.read_bytes()==original1056,"complete inherited111 gates and all actual input bytes")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.integrated-activation1119.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,
  local_controls=local,inherited_controls=inherited,inherited_process=process,
  inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_CONTROLS+(0 if args.local_only else 111),
  production_refusals=2*LOCAL_CONTROLS+(0 if args.local_only else 222),
  all_inputs_unchanged=True,native_execution_performed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")}),flush=True)
if __name__=="__main__":main()
