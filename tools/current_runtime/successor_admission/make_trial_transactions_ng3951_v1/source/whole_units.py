"""Complete unit-local/export-aware direct-call population for fixed NG3951."""
import collections,hashlib,json,re
from pathlib import Path
import address_word_derivation as E
import owner_flow as O
HEADER=re.compile(r'fn ('+E.ID+r')\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (?:entry\(('+E.ID+r')\)|external\(\))\n')
NONCALL={'const','bit.and','bit.or','bit.xor','bool.and','bool.or','bool.not','borrow.read','borrow.mut','loan.end','owner.drop','buffer.copy_range','buffer.fill_range','buffer.move_within','buffer.len','buffer.load','buffer.store','buffer.try_new','compare.eq','compare.ne','compare.gt','compare.ge','compare.lt','compare.le','int.add.checked','int.add.wrap','int.cast','int.div.checked','int.mul.checked','int.mul.wrap','int.rem.checked','int.shl.checked','int.shr.checked','int.sub.wrap','select'}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parameters(text):return E.parameters(text)
def unit(raw,name):
 lines=raw.decode().splitlines(keepends=True);E.need(re.fullmatch(r'hia-asm.v1 hepta.hia.program.v8 '+E.ID+r'\n',lines[0])is not None,'actual complete program header');m=re.fullmatch(r'exports\(([^\n]*)\)\n',lines[1]);E.need(m is not None,'whole module exports');exports=E.words(m[1]);E.need(len(exports)==len(set(exports)),'unique exports');definitions={};externals={};i=2
 while i<len(lines):
  if lines[i]=='\n':i+=1;continue
  h=HEADER.fullmatch(lines[i]);E.need(h is not None,'every top-level declaration parsed');fn=h[1];E.need(fn not in definitions and fn not in externals,'unique unit-local function symbol');record=dict(unit=name,name=fn,line=i+1,parameters=parameters(h[2]),returns=E.words(h[3]),effects=E.words(h[4]))
  if h[5]is None:record['whole_source']=lines[i];externals[fn]=record;i+=1;continue
  j=i+1
  while j<len(lines)and lines[j]!='end\n':j+=1
  E.need(j<len(lines),'whole definition terminator');body=''.join(lines[i:j+1]).encode();parsed=O.parse(body);E.need(parsed[0]==fn,'complete definition parse');record.update(entry=h[5],raw=body,blocks=parsed[4]);definitions[fn]=record;i=j+1
 E.need(set(exports)<=set(definitions),'exports name actual local definitions');return dict(name=name,exports=exports,definitions=definitions,externals=externals,pin=pin(raw))
def signature(row):return(tuple(t for _,t in row['parameters']),tuple(row['returns']))
def prove(root):
 manifest_raw=(root/'manifest.json').read_bytes();E.need(pin(manifest_raw)==dict(bytes=5571,sha256='24313b326e96b7323f5ae2e5de7fb4749f298d724287d1fdf15fd9513775a27a'),'complete fixed NG3951 source manifest');manifest=json.loads(manifest_raw);E.need(len(manifest['units'])==31,'full frozen 31 units');units={};global_exports={}
 for item in manifest['units']:
  raw=(root/item['path']).read_bytes();E.need(hashlib.sha256(raw).hexdigest()==item['sha256'],'whole pinned unit bytes');record=unit(raw,item['name']);E.need(item['name']not in units,'unique unit name');units[item['name']]=record
  for name in record['exports']:E.need(name not in global_exports,'unique actual exported symbol');global_exports[name]=(item['name'],name)
 calls=[];operators=collections.Counter();graph={};instruction_count=0
 for un,u in units.items():
  for fn,rec in u['definitions'].items():
   key=(un,fn);graph[key]=set()
   for block,(params,lines)in rec['blocks'].items():
    types=dict(params);E.need(len(types)==len(params),'unique block formals');ended=False
    for i,line in enumerate(lines):
     instruction_count+=1;j,b,r=E.JUMP.fullmatch(line),E.BRANCH.fullmatch(line),O.RET.fullmatch(line)
     if j or b or r:
      E.need(i==len(lines)-1,'complete actual terminator');ended=True
      if r:E.need(tuple(types.get(x)for x in E.words(r[1]))==tuple(rec['returns']),'actual full return types');continue
      if b:E.need(types.get(b[1])=='bool','typed actual branch')
      for target,args in([(j[1],j[2])]if j else[(b[2],b[3]),(b[4],b[5])]):E.need(target in rec['blocks']and tuple(types.get(x)for x in E.words(args))==tuple(t for _,t in rec['blocks'][target][0]),'typed actual block argument edges')
      continue
     m=O.ASSIGN.fullmatch(line);E.need(m is not None,'every source instruction parsed');out,op,args=m[1],m[2],m[3];outs=O.outputs(out);actual=tuple(types.get(x)for x in E.words(args));E.need(None not in actual and all(x not in types for x,_ in outs),'complete SSA definitions and inputs');extra=json.loads(m[4])if m[4]else{};operators[op]+=1
     if op=='call':
      E.need(set(extra)=={'function'},'only static named actual calls');name=extra['function']
      if name in u['definitions']:target=(un,name);callee=u['definitions'][name];link='unit-local definition'
      else:
       E.need(name in u['externals']and name in global_exports,'declared external resolves to one actual exported definition');target=global_exports[name];callee=units[target[0]]['definitions'][target[1]];E.need(signature(u['externals'][name])==signature(callee),'complete import/export signature');link='declared external to unique export'
      E.need((actual,tuple(t for _,t in outs))==signature(callee),'actual complete call arguments and results');graph[key].add(target);calls.append(dict(unit=un,caller=fn,block=block,position=i,source=line,target_unit=target[0],target_function=target[1],linkage=link,arguments=E.words(args),argument_types=list(actual),results=outs))
     else:E.need(op in NONCALL and 'function'not in extra,'actual closed non-invocation opcode population; no indirect or hidden function-reference opcode')
     types.update(outs)
    E.need(ended,'every complete block terminates')
 target=('owners','make_trial');E.need(target in graph,'actual local make_trial definition');matches=[r for r in calls if(r['target_unit'],r['target_function'])==target];reverse=collections.defaultdict(set)
 for src,targets in graph.items():
  for dst in targets:reverse[dst].add(src)
 reachable=set();todo=[target]
 while todo:
  x=todo.pop()
  if x not in reachable:reachable.add(x);todo.extend(reverse[x]-reachable)
 roots=sorted((un,n)for un,u in units.items()for n in u['exports']if(un,n)in reachable)
 report=dict(schema='heptatorch.make-trial-full-unit-call-population.v1',status='PASS_COMPLETE_31_UNIT_CALL_BINDING',units=[dict(name=un,**u['pin'],definitions=len(u['definitions']),externals=len(u['externals']),exports=u['exports'])for un,u in sorted(units.items())],definitions=len(graph),calls=len(calls),instructions=instruction_count,actual_opcode_population=dict(sorted(operators.items())),target_definition=dict(unit='owners',function='make_trial',**pin(units['owners']['definitions']['make_trial']['raw']),exported='make_trial'in units['owners']['exports']),complete_target_calls=matches,reverse_reachable_functions=[dict(unit=u,function=n)for u,n in sorted(reachable)],exported_roots=[dict(unit=u,function=n)for u,n in roots],all_call_edges=calls,all_call_signatures_checked=True,unit_local_names_preserved=True,noncall_opcode_whitelist=sorted(NONCALL),capacity_or_transaction_semantics_proved_by_census=False)
 return report,units
