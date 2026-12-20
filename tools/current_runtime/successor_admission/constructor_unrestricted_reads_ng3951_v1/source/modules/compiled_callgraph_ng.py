"""Complete unit-local linkage and conditional legacy command reachability.

External declarations are never parsed as definitions. Private RNG primitives
retain their unit identities, even when their names match runtime primitives.
The single command cut is a separately executed source-domain theorem. This
module does not claim that incoming requests or descriptor memory satisfy it.
"""
import collections,json,re
from _heptatorch_original_command_v1_common import need,sha

ACTUAL='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
FULL='7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235'
HEADER=re.compile(rb'fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (entry\([A-Za-z_][A-Za-z0-9_]*\)|external\(\))\n')
CALL=re.compile(rb'  ((?:[A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+,)*[A-Za-z_][A-Za-z0-9_]*:[A-Za-z0-9_]+) = call\(([^\n]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}\n')

def signature(header):
 m=HEADER.fullmatch(header);need(m is not None,'complete HIA function signature')
 arguments=[]
 for word in m[2].split(b',')if m[2]else():
  pair=word.split(b':');need(len(pair)==2,'complete typed argument');arguments.append(pair[1].decode())
 return dict(arguments=arguments,result=m[3].decode(),effects=m[4].decode())

def parse(raw):
 lines=raw.splitlines(keepends=True);definitions={};externals={};exports=None;active=None;chunk=[];program=None
 for line in lines:
  if active is not None:
   need(not line.startswith(b'fn '),'nested or unterminated function');chunk.append(line)
   if line==b'end\n':definitions[active]=b''.join(chunk);active=None
  elif line.startswith(b'fn '):
   m=HEADER.fullmatch(line);need(m is not None,'complete unit function header');name=m[1].decode()
   need(name not in definitions and name not in externals,'unique local definition or declaration')
   if m[5]==b'external()':externals[name]=line
   else:active=name;chunk=[line]
  elif line.startswith(b'exports('):
   need(exports is None and line.endswith(b')\n'),'one complete export declaration')
   exports=line[8:-2].decode().split(',')if line[8:-2]else[]
   need(len(exports)==len(set(exports)),'unique exports in unit')
  elif line.startswith(b'hia-asm.'):
   need(program is None and line.endswith(b'\n'),'one complete program declaration');program=line.decode().rstrip('\n')
  else:need(not line.strip(),'no ignored top-level HIA source')
 need(active is None and program is not None,'complete terminated HIA program')
 if exports is not None:need(set(exports)<=definitions.keys(),'exports refer to actual local definitions')
 return definitions,externals,exports or [],program

def callsites(body):
 rows=[]
 for number,line in enumerate(body.splitlines(keepends=True),1):
  if b' = call('not in line and b'"function"'not in line:continue
  m=CALL.fullmatch(line);need(m is not None,'every actual direct call parsed completely')
  rows.append(dict(line=number,callee=m[3].decode(),argument_count=len(m[2].split(b','))if m[2]else 0,result_types=[part.split(b':')[1].decode()for part in m[1].split(b',')],instruction=line.decode()))
 return rows

def prove(unit_raw,projected,aggregate,manifest_raw,canonical,G,prefix_module):
 need(sha(projected)==ACTUAL and sha(aggregate)==FULL,'fixed NG projected and full aggregate identities')
 a,ai,_,_=parse(projected);full,fi,_,_=parse(aggregate)
 need(not ai and not fi and len(a)==3747 and len(full)==3951,'complete projected and aggregate definitions')
 need(set(a)<=full.keys()and all(full[n]==b for n,b in a.items()),'entire projected source is an exact full-source subset')
 manifest=json.loads(manifest_raw);wanted={row['path'].split('/',1)[1]:row for row in manifest['units']}
 need(len(wanted)==31 and set(unit_raw)==set(wanted),'all and only the actual 31 compile units')
 units={};exports={};rows=[];all_definitions={};declared=[]
 for unit,raw in sorted(unit_raw.items()):
  need(sha(raw)==wanted[unit]['sha256'],'whole compiled unit SHA '+unit)
  definitions,externals,public,program=parse(raw);units[unit]=(definitions,externals,public)
  rows.append(dict(unit=unit,program=program,bytes=len(raw),sha256=sha(raw),definitions=len(definitions),external_declarations=len(externals),exports=public))
  for name in public:
   need(name not in exports,'globally unique exported symbol');exports[name]=(unit,name)
  for name,body in definitions.items():all_definitions[(unit,name)]=body
 for unit,(definitions,externals,public)in units.items():
  for name,header in externals.items():
   need(name in exports,'every external declaration has one actual export')
   target=exports[name];definition=all_definitions[target]
   need(signature(header)==signature(definition.splitlines(keepends=True)[0]),'complete imported/exported signature')
   declared.append(dict(unit=unit,name=name,target=list(target),declaration_sha256=sha(header),definition_sha256=sha(definition)))
 projected_bindings={}
 for name,body in sorted(a.items()):
  need(name in exports,'projected function is exported from actual compile partition')
  target=exports[name];need(all_definitions[target]==body,'whole projected function equals linked definition '+name);projected_bindings[name]=list(target)
 graph={};call_rows=[]
 for key,body in sorted(all_definitions.items()):
  unit,name=key;definitions,externals,_=units[unit];edges=set()
  for row in callsites(body):
   callee=row['callee']
   if callee in definitions:target=(unit,callee);kind='local'
   else:need(callee in externals and callee in exports,'no undeclared external call');target=exports[callee];kind='external'
   target_signature=signature(all_definitions[target].splitlines(keepends=True)[0]);need(row['argument_count']==len(target_signature['arguments']),'resolved call arity')
   need(row['result_types']==target_signature['result'].split(','),'resolved complete call result types')
   edges.add(target);call_rows.append(dict(caller=list(key),target=list(target),resolution=kind,**row))
  graph[key]=edges
 # This calls the original, unchanged prefix evaluator on actual NG bodies.
 # Every one of its symbolic state/dtype/request premises remains mandatory.
 prefix=prefix_module.prove(a,canonical,G)
 need(prefix['status']=='PASS_DEVELOPMENT_COMPLETE_COMMAND_PREFIX'and prefix['cases']==1824,'complete original prefix domain evidence')
 command=exports['command'];delegate=exports['softmin_protocol_previous_command']
 scan=exports['scanad3845_make'];scan_callers=sorted(key for key,edges in graph.items()if scan in edges)
 need([name for unit,name in scan_callers]==['publiccumprod3844_float_tensor','publiccumsum3595_float_tensor'],'complete scan constructor caller population')
 closures={}
 for root in ['command','softmin_protocol_previous_command','to_command','entry','step']:
  start=exports[root];todo=[start];seen=set();edges=[]
  while todo:
   key=todo.pop()
   if key in seen:continue
   seen.add(key);next_keys={delegate}if key==command else graph[key]
   for target in sorted(next_keys):
    edges.append(dict(caller=list(key),target=list(target),relation='original-domain-exact-command-delegation'if key==command else'actual-complete-direct-call'))
    todo.append(target)
  need(scan not in seen and not set(scan_callers)&seen,'original-domain complete closure excludes scan constructors')
  closures[root]=dict(functions=len(seen),members=[dict(unit=k[0],name=k[1],sha256=sha(all_definitions[k]))for k in sorted(seen)],edges=edges,scan_make_reachable=False,scan_callers_reachable=False)
 return dict(status='PASS_COMPLETE_LINKAGE_AND_CONDITIONAL_LEGACY_REACHABILITY',projected_sha256=sha(projected),aggregate_sha256=sha(aggregate),manifest_sha256=sha(manifest_raw),units=rows,unit_local_definitions=len(all_definitions),distinct_function_names=len({n for u,n in all_definitions}),full_aggregate_uncompiled_definitions=sorted(set(full)-a.keys()),projected_exact_unit_bindings=projected_bindings,external_declarations=declared,all_call_sites=call_rows,source_function_pins=[dict(unit=k[0],name=k[1],bytes=len(b),sha256=sha(b))for k,b in sorted(all_definitions.items())],complete_prefix_proof=prefix,scan_make_callers=[list(x)for x in scan_callers],conditional_closures=closures,request_domain_proved_here=False,descriptor_kind_invariant_proved_here=False,full_source33_admission='HOLD',native_executed=False)
