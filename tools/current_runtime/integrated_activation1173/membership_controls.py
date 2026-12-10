#!/usr/bin/env python3
"""Interpret complete actual1173 predicates with explicit RReLU unions and full predecessor inverses."""
import ast,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL="6adf4ef0e82ec5d42b79b558692d3a7bb7374665435bb6ec893b22a433bc3b78"
REPLACEMENTS=json.loads("{\"shared_semantics\":[[\"original=p.base().base();legacy=original.base().base();pm=legacy.base()\",\"original=p.base().base().base().base();legacy=original.base().base();pm=legacy.base()\",1],[\"for kind in p.ORDER:\",\"for layer,kind in ((p.base().base(),\\\"celu\\\"),(p.base().base(),\\\"gelu\\\"),(p,\\\"rrelu\\\")):\",2],[\"in p.integration_hooks(kind)\",\"in layer.integration_hooks(kind)\",2],[\"for function,before,after,_,_ in layer.integration_hooks(kind)[3:]:\\n    if function==name:fragment=p.replace(fragment,before,after)\",\"for function,before,after,_,_ in layer.integration_hooks(kind)[3:]:\\n    if function==name and (kind!=\\\"rrelu\\\" or name!=\\\"to_original_incoming_describe\\\"):fragment=p.replace(fragment,before,after)\",1],[\"graph in (75,76,77,78,79,80)\",\"graph in (75,76,77,78,79,80,81)\",1],[\"graph in (75,76,79,80)\",\"graph in (75,76,79,80,81)\",2],[\" weight=next(r for r in hooks if r[0]==\\\"record_body\\\" and b\\\"v381:u64\\\" in r[1])[2]\",\" weight=next(r for r in hooks if r[0]==\\\"record_body\\\" and b\\\"v381:u64\\\" in r[1])[2]\\n for name,before,after,_,_ in p.integration_hooks(\\\"rrelu\\\")[3:]:\\n  if name==\\\"record_body\\\":weight=p.replace(weight,before,after)\",1],[\"prelu_selected=graph==77,v377=37\",\"prelu_selected=graph==77,rrelu_selected=graph==81,v377=37\",1],[\"37 if old_enabled or graph==77 else previous\",\"37 if old_enabled or graph in (77,81) else previous\",1]],\"incoming_routes\":[[\"{\\\"nan_to_num_layout\\\",\\\"prelu_layout\\\",\\\"f32_mul_candidate\\\",\\\"f32_mul_existing\\\"}\",\"{\\\"nan_to_num_layout\\\",\\\"prelu_layout\\\",\\\"rrelu_layout\\\",\\\"f32_mul_candidate\\\",\\\"f32_mul_existing\\\"}\",1],[\"for graph in range(81):\",\"for graph in range(83):\",1],[\"    elif old_mul:expected=(\\\"f32_mul_candidate\\\",[\\\"Owner\\\",23,29,edge])\",\"    elif graph==81:expected=(\\\"rrelu_layout\\\",[\\\"Owner\\\",23])\\n    elif old_mul:expected=(\\\"f32_mul_candidate\\\",[\\\"Owner\\\",23,29,edge])\",1],[\"len(rows)==324,\\\"all graph0..80, prior-mul flags and first/second PReLU edges\\\"\",\"len(rows)==332,\\\"all graph0..82, prior-mul flags and first/second PReLU edges\\\"\",1]]}")
def source_function(raw,name):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name]
 if len(nodes)!=1:raise ValueError("one complete comparison function")
 return ast.get_source_segment(text,nodes[0]).encode()
def verify_original(p):
 path=p.RUNTIME/"integrated_activation1154/membership_controls.py";old=p.read(path,ORIGINAL);new=p.read(HERE/"membership_controls.py")
 previous=p.module(path,ORIGINAL,"actual1173_full_prior_membership_inverse")
 inherited=previous.verify_original(p.base().base());records={}
 for name,edits in REPLACEMENTS.items():
  original=source_function(old,name);expected=original
  for before,after,count in edits:
   p.need(expected.count(before.encode())==count,"every full explicit comparator edit")
   expected=expected.replace(before.encode(),after.encode())
  actual=source_function(new,name);p.need(actual==expected,"complete original comparison function and exact declared union additions")
  inverse=actual
  for before,after,count in reversed(edits):
   p.need(inverse.count(after.encode())==count,"every full inverse comparator edit")
   inverse=inverse.replace(after.encode(),before.encode())
  p.need(inverse==original,"entire prior comparison function restored")
  records[name]=dict(before_sha256=p.sha(original),after_sha256=p.sha(actual),replacements=edits,complete_original_inverse=True)
 p.need(source_function(old,"interpret")==source_function(new,"interpret"),"complete typed HIA interpreter remains unchanged")
 return dict(original_sha256=ORIGINAL,whole_original_interpreter_unchanged=True,complete_predecessor_inverse=inherited,
  functions=records,all_original_cases_preserved=True,additional_incoming_routes=8,native_execution_performed=False)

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
 original=p.base().base().base().base();legacy=original.base().base();pm=legacy.base();rows=p.bodies(candidate);cases=0;hooks=legacy.integration_hooks();nan_hooks=original.integration_hooks()
 for name,_,after,prefix,_,_ in pm.selu_hooks():
  fragment=prefix+after
  if name in ("record_body","gradient_direct"):
   item=next(r for r in hooks if r[0]==name and (name!="record_body" or b"v378:u64" in r[1]))
   fragment=p.replace(fragment,item[1],item[2])
  if name in ("record_body","gradient_direct"):
   nan_hook=next(row for row in nan_hooks if row[0]==name)
   fragment=p.replace(fragment,nan_hook[1],nan_hook[2])
  for layer,kind in ((p.base().base(),"celu"),(p.base().base(),"gelu"),(p,"rrelu")):
   for function,before,after,_,_ in layer.integration_hooks(kind)[:3]:
    if function==name:fragment=p.replace(fragment,before,after)
  p.need(rows[name].count(fragment)==1,"actual whole composed three-operation membership prefix")
  operation=next(r[2] for r in pm.component("selu").HOOKS if r[0]==name)
  for graph in range(83):
   for inherited in (False,True):
    for other in (False,True):
     env={operation:graph,"mish_or_previous":inherited,"v377":37,"v363":19,"v11":other,"v352":other}
     observed=interpret(p,fragment,env);union=inherited or graph in (75,76,77,78,79,80,81)
     if name=="record_body":p.need(observed["v378"]==(37 if union else 19),"actual Saved input union includes PReLU")
     elif name=="gradient_direct":p.need(observed["direct_edge"]==(other or union),"actual direct-edge union includes PReLU")
     else:p.need(observed["owned_contribution"]==(other or inherited or graph in (75,76,79,80,81)),"old owned hook preserved; PReLU uses its earlier explicit layout branch")
     cases+=1
 for name,_,after,prefix,_,_ in pm.selu_extra_hooks():
  fragment=prefix+after
  for layer,kind in ((p.base().base(),"celu"),(p.base().base(),"gelu"),(p,"rrelu")):
   for function,before,after,_,_ in layer.integration_hooks(kind)[3:]:
    if function==name and (kind!="rrelu" or name!="to_original_incoming_describe"):fragment=p.replace(fragment,before,after)
  p.need(rows[name].count(fragment)==1,"complete inherited layout/preservation source block")
  for graph in range(83):
   for first in (False,True):
    for second in (False,True):
     if name=="scalar_previous_incoming_mark_preserve_targets":
      observed=interpret(p,fragment,dict(v61=graph,mish_preserve_previous=first,mish_preserve_selected=second))
      p.need(observed["v63"]==(first or second or graph in (75,76,79,80,81)),"unchanged actual older contribution preservation")
     else:
      observed=interpret(p,fragment,dict(lgo=graph,mish_or_tanhshrink_layout=first,elu_graph_match=second))
      p.need(observed["silu_or_elu_layout"]==(first or second or graph in (76,79,80)),"unchanged SELU-only same-shape layout")
     cases+=1
 weight=next(r for r in hooks if r[0]=="record_body" and b"v381:u64" in r[1])[2]
 for name,before,after,_,_ in p.integration_hooks("rrelu")[3:]:
  if name=="record_body":weight=p.replace(weight,before,after)
 p.need(rows["record_body"].count(weight)==1,"actual second-parent Saved-weight source")
 for graph in range(83):
  for old_enabled in (False,True):
   for previous in (19,23):
    observed=interpret(p,weight,dict(logsigmoid_selected=old_enabled,prelu_selected=graph==77,rrelu_selected=graph==81,v377=37,logsigmoid_previous_save_b=previous))
    p.need(observed["v381"]==(37 if old_enabled or graph in (77,81) else previous),"actual Saved-weight union")
    cases+=1
 merge=next(r for r in hooks if r[0]=="native_incoming_mark_merge_preserve_targets")[2]
 nan_hook=next(row for row in nan_hooks if row[0]=="native_incoming_mark_merge_preserve_targets")
 merge=p.replace(merge,nan_hook[1],nan_hook[2])
 p.need(rows["native_incoming_mark_merge_preserve_targets"].count(merge)==1,"actual complete PReLU merge preservation block")
 for graph in range(83):
  for previous in (0,1):
   observed=interpret(p,merge,dict(select_other=previous,zero_select=0,select_s="Owner",select_node=23,__graph=graph))
   p.need(observed["mul_preserve"]==(bool(previous) or graph in (77,78)),"actual selected operation and preservation union")
   cases+=1
 p.need(cases==2158,"every graph0..82 combined membership truth assignment")
 return dict(status="PASS_ACTUAL_SOURCE_MEMBERSHIP_INTERPRETATION_ONLY",cases=cases,graph_domain=[0,82],
  source_sha256=p.sha(candidate),native_runtime_executed=False)

def incoming_routes(p,candidate):
 body=p.bodies(candidate)["to_original_incoming_describe"].decode()
 marker="  nan_to_num_graph:u64 =";p.need(body.count(marker)==1,"one actual NanToNum incoming dispatch prefix")
 start=body.index(marker);end=body.index("\nblock ",start)
 blocks={}
 for m in re.finditer(r"(?m)^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",body,re.M|re.S):
  p.need(m[1] not in blocks,"unique actual incoming block")
  blocks[m[1]]=([v.split(":")[0] for v in m[2].split(",")] if m[2] else [],[x.strip() for x in m[3].splitlines() if x.strip()])
 blocks["__actual_new_prefix"]=([],[x.strip() for x in body[start:end].splitlines() if x.strip()])
 stops={"nan_to_num_layout","prelu_layout","rrelu_layout","f32_mul_candidate","f32_mul_existing"}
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
 for graph in range(83):
  for old_mul in (False,True):
   for edge in (0,1):
    env=dict(v0="Owner",v1=23,v2=29,v3=edge,v6=0,v8=0,v11=graph,v33=True,
      prelu_selected=graph==77,f32_mul_selected=old_mul)
    actual=run(env)
    if graph==78:expected=("nan_to_num_layout",["Owner",23])
    elif graph==77:expected=("prelu_layout",["Owner",23,edge,0])
    elif graph==81:expected=("rrelu_layout",["Owner",23])
    elif old_mul:expected=("f32_mul_candidate",["Owner",23,29,edge])
    else:expected=("f32_mul_existing",["Owner",23,29,edge,0,0,graph,True])
    p.need(actual==expected,"actual NanToNum/PReLU/previous incoming route and every argument")
    rows.append([graph,old_mul,edge,*actual])
 p.need(len(rows)==332,"all graph0..82, prior-mul flags and first/second PReLU edges")
 return dict(status="PASS_ACTUAL_COMBINED_INCOMING_ROUTES_ONLY",cases=len(rows),
  transcript_sha256=p.sha(json.dumps(rows,separators=(",",":"),sort_keys=True).encode()),source_sha256=p.sha(candidate),
  native_execution_performed=False)
