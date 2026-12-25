import hashlib,json,re,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def j(read,e):return json.loads(read(e["path"],e))
def mod(read,e,name):
 m=types.ModuleType(name);m.__file__=e["path"];exec(compile(read(e["path"],e),e["path"],"exec"),m.__dict__);return m
def post_mode_projection(read,E,before,M):
 helper="capacity_f32_conv2d_forward_body_r46_v1"
 D=j(read,E["details"]);FP=j(read,E["fixed_point"]);INV=j(read,E["inventory"]);HIST=j(read,E["history"])
 SC=j(read,E["scope"]);MD=j(read,E["mode_details"]);DD=j(read,E["mode_derivation"])
 assert D["helper"]==helper and D["whole_before"].encode()==before and D["before"]==pin(before)
 assert read(SC["helper_before"]["path"],SC["helper_before"])==before and SC["owner"]=="scan3920v1_19"
 assert HIST["source"]==SC["source"]and HIST["derivation"]==E["mode_derivation"]and HIST["original_details"]==E["mode_details"]
 assert DD["transform"]["details"]==E["mode_details"]and DD["transform"]["producer"]==E["producer"]and DD["transform"]["validator"]==E["validator"]
 assert read(DD["functions"][helper]["after"]["path"],DD["functions"][helper]["after"])==before
 original_pair=read(SC["original_pair_before"]["path"],SC["original_pair_before"])
 assert original_pair==read(DD["functions"][helper]["before"]["path"],DD["functions"][helper]["before"])
 assert MD["whole_before"].encode()==original_pair and MD["whole_projected_static_only"].encode()==before
 assert HIST["whole_before"].encode()==original_pair and HIST["whole_after"].encode()==before
 T=mod(read,E["cfg_transform"],"unchanged_complete_CFG_parser")
 def current_verifier_put(path,b):
  ep=D["original_parameter_verifier"];assert read(ep["path"],ep)==b;return ep
 def history_verifier_put(path,b):
  ep=HIST["original_parameter_verifier"];assert read(ep["path"],ep)==b;return ep
 producer=read(E["producer"]["path"],E["producer"]).decode()
 start=producer.index("def parseblocks(t):");end=producer.index('projection_pin=parameter_verify(new_projection,"combined")',start)
 segment=producer[start:end];assert segment==MD["exact_liveness_producer_segment"]
 assert segment.endswith('new_projection={"method":"complete fixed-point block parameter liveness; every original noncontrol instruction retained","before":compressed,"after":projected,"parameter_projection":proj}\n')
 env={"re":re,"compressed":before.decode()};exec(compile(segment,E["producer"]["path"]+"#complete-unchanged-liveness-producer","exec"),env)
 original_full_live=env["live"];params=env["params"];projected=env["projected"];pj=env["new_projection"];entry=env["entry"]
 hh,ee,B=T.parse(before,helper);ph,pe,PB=T.parse(projected.encode(),helper)
 assert entry==ee==pe=="b4"and len(B)==len(PB)==36 and hh==ph and list(B)==list(PB)
 T.typed(B);T.typed(PB);assert T.dominators(B,ee)==T.dominators(PB,pe)
 # A second synchronous least-fixed-point solution, starting only with direct uses and the preserved entry ABI.
 direct={};edges={};all_use_sites={};live={}
 def edges_of(tr):
  if "edge"in tr:return[tr]
  if "return"in tr:return[]
  return edges_of(tr["true"])+edges_of(tr["false"])
 for n,b in B.items():
  pn={v for v,t in b["params"]};used=set();sites=[]
  for line in b["lines"][:-1]:
   args=T.operation(line)[3];used.update(args);sites.append({"line":line,"arguments":args})
  tr=T.term(b["lines"][-1]);edges[n]=edges_of(tr)
  if "condition"in tr:used.add(tr["condition"])
  if "return"in tr:used.add(tr["return"])
  direct[n]=pn&used;live[n]=set(direct[n]);all_use_sites[n]=sites
 live[entry]={n for n,t in B[entry]["params"]};states=[{n:sorted(v)for n,v in live.items()}];rounds=[]
 parameter_total=sum(len(b["params"])for b in B.values())
 while True:
  old_live={n:set(v)for n,v in live.items()};next_live={n:set(v)for n,v in old_live.items()}
  for n,b in B.items():
   own={v for v,t in b["params"]}
   for edge in edges[n]:
    dest=B[edge["edge"]]["params"];assert len(dest)==len(edge["args"])
    for arg,(parameter,ty)in zip(edge["args"],dest):
     if parameter in old_live[edge["edge"]]and arg in own:next_live[n].add(arg)
  assert all(old_live[n]<=next_live[n]for n in live)
  rounds.append({n:sorted(next_live[n]-old_live[n])for n in live if next_live[n]!=old_live[n]})
  states.append({n:sorted(v)for n,v in next_live.items()});live=next_live
  if live==old_live:break
  assert len(rounds)<=parameter_total+1
 assert live==original_full_live and rounds[-1]=={}
 removed={n:[p["name"]for p in ps if p["name"]not in live[n]]for n,ps in params.items()}
 removed={n:vs for n,vs in removed.items()if vs}
 assert not removed.get(entry)
 assert not any(v.startswith("cap_mode_")for vs in removed.values()for v in vs)
 inventory={n:{"parameters":params[n],"directly_used_parameters":sorted(direct[n]),"complete_noncontrol_use_sites":all_use_sites[n],"original_terminator":b["lines"][-1],"successor_edges":edges[n],"live_fixed_point":sorted(live[n]),"dead_parameters":removed.get(n,[]),"preserved_entry_ABI":n==entry}for n,b in B.items()}
 def compare_projection(oldblocks,newblocks,removed_names):
  block_proofs={};edge_deleted=0
  for n,b in oldblocks.items():
   nb=newblocks[n];gone=set(removed_names.get(n,[]))
   assert nb["params"]==[(v,t)for v,t in b["params"]if v not in gone]
   assert b["lines"][:-1]==nb["lines"][:-1]
   left=T.term(b["lines"][-1]);right=T.term(nb["lines"][-1])
   def paired(a,z):
    nonlocal edge_deleted
    if "return"in a:assert a==z;return
    if "condition"in a:
     assert a["condition"]==z["condition"];paired(a["true"],z["true"]);paired(a["false"],z["false"]);return
    assert a["edge"]==z["edge"];dest=a["edge"];mask=[v not in set(removed_names.get(dest,[]))for v,t in oldblocks[dest]["params"]]
    assert len(a["args"])==len(mask);expected=[v for v,keep in zip(a["args"],mask)if keep]
    assert z["args"]==expected and not(set(expected)&gone);edge_deleted+=mask.count(False)
   paired(left,right)
   for line in nb["lines"]:assert not any(re.search(r"\b"+re.escape(v)+r"\b",line)for v in gone)
   block_proofs[n]={"original_parameters":b["params"],"retained_parameters":nb["params"],"removed_parameters":sorted(gone),"complete_original_noncontrol_operations":b["lines"][:-1],"complete_projected_noncontrol_operations":nb["lines"][:-1],"original_terminator":b["lines"][-1],"projected_terminator":nb["lines"][-1]}
  return block_proofs,edge_deleted
 block_proofs,removed_edge_arguments=compare_projection(B,PB,removed)
 assert M.CALL.findall(before)==M.CALL.findall(projected.encode())
 assert sum(len(x["lines"])for x in B.values())==sum(len(x["lines"])for x in PB.values())
 recovered=ph+"".join(B[n]["header"]+"".join(PB[n]["lines"][:-1])+B[n]["lines"][-1]for n in PB)+"end\n"
 assert recovered.encode()==before
 validator=read(E["validator"]["path"],E["validator"]).decode();vcore=validator[validator.index("def blocks(f):"):validator.index("\nsource_q=")]
 assert vcore==MD["exact_original_verifier_core"]
 venv={"re":re,"q":{"projections":{helper:pj},"definitions":{helper:projected}},"O":Path("/unused-static-parameter-check/current"),"put":current_verifier_put,"enc":enc}
 exec(compile(vcore,E["validator"]["path"]+"#complete-original-verifier","exec"),venv)
 verifier_pin=venv["projection_pins"][helper]
 # Preserve and independently validate the previous, already published mode-only projection and all 29 edge removals.
 oldh,olde,OLD=T.parse(original_pair,helper);assert oldh==hh and olde==ee and list(OLD)==list(B)
 historical_removed={n:[v]for n,v in MD["dead_mode_parameters"].items()}
 historical_blocks,historical_edges=compare_projection(OLD,B,historical_removed)
 assert sum(len(v)for v in historical_removed.values())==10 and historical_edges==29
 oldenv={"re":re,"compressed":original_pair.decode()};exec(compile(segment,E["producer"]["path"]+"#original-published-mode-history","exec"),oldenv)
 assert {n:sorted(v)for n,v in oldenv["live"].items()}==MD["complete_fixed_point_parameters"]
 assert all(live[n]==oldenv["live"][n]for n in B)
 previous_projection=j(read,MD["parameter_verifier"])
 assert previous_projection["before"]==original_pair.decode()and previous_projection["after"]==before.decode()
 henv={"re":re,"q":{"projections":{helper:previous_projection},"definitions":{helper:before.decode()}},"O":Path("/unused-static-parameter-check/history"),"put":history_verifier_put,"enc":enc}
 exec(compile(vcore,E["validator"]["path"]+"#original-mode-projection-history","exec"),henv)
 assert enc(inventory)==read(E["inventory"]["path"],E["inventory"])
 full_fp=dict(method="original complete producer plus independent synchronous monotone least-fixed-point solution",producer=E["producer"],exact_original_segment=segment,original_iterations=env["iterations"],independent_rounds=rounds,independent_states=states,direct_uses={n:sorted(v)for n,v in direct.items()},successor_edges=edges,entry_parameters_preserved=[n for n,t in B[entry]["params"]],finite_parameter_lattice_size=parameter_total,complete_solution={n:sorted(v)for n,v in live.items()},fixed_point_reached=True,original_and_independent_solutions_equal=True)
 assert enc(full_fp)==read(E["fixed_point"]["path"],E["fixed_point"])
 full_projection=dict(helper=helper,whole_before=before.decode(),whole_projected_static_only=projected,before=pin(before),projected=pin(projected.encode()),complete_parameter_projection=pj,all_block_proofs=block_proofs,removed_parameters=removed,removed_parameter_count=sum(len(v)for v in removed.values()),removed_edge_arguments=removed_edge_arguments,entry_ABI_unchanged=True,all_noncontrol_instructions_conditions_destinations_call_order_unchanged=True,whole_reverse_exact=True,original_parameter_verifier=verifier_pin,source_candidate_not_written=True)
 assert enc(full_projection)==read(E["details"]["path"],E["details"])
 full_history=dict(source=SC["source"],derivation=E["mode_derivation"],original_details=E["mode_details"],whole_before=original_pair.decode(),whole_after=before.decode(),original_removed_parameters=historical_removed,removed_parameter_count=10,removed_edge_arguments=29,all_block_proofs=historical_blocks,full_original_liveness_replayed=True,original_parameter_verifier=henv["projection_pins"][helper],not_counted_again_in_new_projection=True)
 assert enc(full_history)==read(E["history"]["path"],E["history"])
 assert D["removed_parameter_count"]==11 and removed_edge_arguments==32 and parameter_total==323
 assert not any(v.startswith("cap_mode_")for vs in removed.values()for v in vs)
 return projected.encode(),D


