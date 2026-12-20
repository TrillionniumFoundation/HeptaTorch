"""Exact SSA identity flow and false-edge dominance, without loop unrolling."""
import collections,json
from ssa_paths import ASSIGN,BRANCH,JUMP,RET,body_parse,need,params,pin,type_proof,words
def analyze(key,definitions,resolutions,exports):
 body=definitions[key];name,entry,parameters,blocks=body_parse(body)
 typing=type_proof(key,body,definitions,resolutions)
 owners=[i for i,(v,t)in enumerate(parameters)if t=='mutbuf'];need(len(owners)==1,'one original mutable owner parameter');owner=('parameter',owners[0],'mutbuf')
 origins={};instructions={};edges=[];guards=[];pagecalls=[]
 entry_order={n:i for i,(n,t)in enumerate(parameters)}
 def define(n,origin):
  need(n not in origins,'globally distinct actual SSA definition');origins[n]=set(origin)
 for label,(pp,lines)in blocks.items():
  for v,t in pp:define(v,{('parameter',entry_order[v],t)}if label==entry else set())
  for pos,line in enumerate(lines):
   m=ASSIGN.fullmatch(line)
   if m:
    result=params(m[1])if m[1]!='_'else();av=words(m[3]);extra=json.loads(m[4])if m[4]else{}
    for v,t in result:
     token=('const',t,json.dumps(extra['value'],sort_keys=True))if m[2]=='const'else('definition',label,pos,v)
     define(v,{token});instructions[token]=dict(block=label,position=pos,operation=m[2],arguments=av,extra=extra,result=v,type=t,instruction=line)
    if m[2]=='compare.ge':guards.append((label,pos,result,av))
    if m[2]=='call'and resolutions[(key,extra['function'])]==exports['descriptor_page']:
     need(len(av)==2,'page call arity');pagecalls.append((label,pos,av))
   j=JUMP.fullmatch(line);b=BRANCH.fullmatch(line)
   if j:edges.append((label,'jump',j[1],words(j[2]),None))
   if b:
    edges.append((label,'true',b[2],words(b[3]),b[1]))
    edges.append((label,'false',b[4],words(b[5]),b[1]))
 need(pagecalls,'whole caller contains page invocation')
 # Block parameters propagate identities; computed values retain distinct
 # definition identities, even when an arithmetic rewrite could be equivalent.
 iterations=0
 while True:
  changed=False;iterations+=1;need(iterations<=len(origins)+1,'finite identity-flow fixed point')
  for src,kind,dst,av,condition in edges:
   pp=blocks[dst][0];need(len(pp)==len(av),'complete branch argument arity')
   for (target,typ),arg in zip(pp,av):
    new=origins[target]|origins[arg]
    if new!=origins[target]:origins[target]=new;changed=True
  if not changed:break
 succ={n:set()for n in blocks};pred={n:set()for n in blocks};edge_names={}
 for src,kind,dst,av,condition in edges:
  e='edge:'+src+':'+kind+':'+dst;need(e not in succ,'unique split CFG edge')
  succ[e]={dst};pred[e]={src};succ[src].add(e);pred[dst].add(e);edge_names[(src,kind,dst)]=e
 reachable=set();todo=[entry]
 while todo:
  n=todo.pop()
  if n in reachable:continue
  reachable.add(n);todo.extend(succ[n])
 dom={n:({entry}if n==entry else set(reachable))for n in reachable};dom_rounds=0
 while True:
  changed=False;dom_rounds+=1;need(dom_rounds<=len(reachable)+1,'finite complete edge-dominator fixed point')
  for n in sorted(reachable-{entry}):
   incoming=pred[n]&reachable;need(incoming,'reachable nonentry has predecessor')
   new={n}|set.intersection(*(dom[k]for k in incoming))
   if new!=dom[n]:dom[n]=new;changed=True
  if not changed:break
 proofs=[]
 for label,pos,av in pagecalls:
  need(label in reachable,'actual page site is reachable in complete CFG')
  need(origins[av[0]]=={owner},'page uses original owner')
  node=origins[av[1]];need(len(node)==1,'one immutable node-ID origin at page site')
  token=next(iter(node));need(token in instructions,'page node comes from actual instruction');origin=instructions[token]
  need(origin['operation']=='call'and resolutions[(key,origin['extra']['function'])]==exports['getw'],'page node is a complete next-node word read')
  args=origin['arguments'];need(len(args)==2 and origins[args[0]]=={owner}and origins[args[1]]=={('const','u64','8')},'page node reads exact owner next-node header')
  matches=[]
  for glabel,gpos,result,gav in guards:
   if len(result)!=1 or len(gav)!=2 or origins[gav[0]]!=node or origins[gav[1]]!={('const','u64','65536')}:continue
   cond=result[0][0]
   for src,kind,dst,edgeav,condition in edges:
    if src==glabel and kind=='false'and condition==cond:
     ename=edge_names[(src,kind,dst)]
     if ename in dom[label]:matches.append(dict(guard_block=glabel,guard_position=gpos,false_edge=ename,instruction=blocks[glabel][1][gpos]))
  need(matches,'strict node<65536 guard false-edge dominates every page invocation')
  proofs.append(dict(block=label,position=pos,source_call=blocks[label][1][pos],node_argument=av[1],immutable_origin=origin,strict_unsigned_node_domain=[0,65535],dominating_guards=matches))
 return dict(function=name,body=pin(body),status='PASS_COMPLETE_PAGE_CALLER_NODE_DOMAIN',whole_ssa_type_proof=typing,all_blocks=len(blocks),reachable_cfg_nodes=len(reachable),identity_fixed_point_rounds=iterations,dominator_fixed_point_rounds=dom_rounds,complete_page_sites=proofs,all_identity_sets={n:sorted(v,key=repr)for n,v in sorted(origins.items())},complete_cfg_edges=[dict(source=a,kind=b,destination=c,arguments=d,condition=e)for a,b,c,d,e in edges],no_loop_unrolling=True,no_guard_budget_change=True)
def prove(definitions,resolutions,exports,calls):
 sites=[r for r in calls if tuple(r['target'])==exports['descriptor_page']]
 wanted={'history_snapshot','scalar_previous_typed_descriptor','public_f64_empty_descriptor','mse3608_capacity_descriptor'}
 need(len(sites)==4 and {r['caller'][1]for r in sites}==wanted,'complete linked page caller population')
 results=[analyze(exports[n],definitions,resolutions,exports)for n in sorted(wanted)]
 need(sum(len(r['complete_page_sites'])for r in results)==4,'all page call sites discharged')
 return dict(status='PASS_ALL_FOUR_COMPLETE_PAGE_CALLER_DOMAINS',linked_calls=sites,callers=results,all_rank_and_loop_paths_covered_by_exact_CFG=True)
