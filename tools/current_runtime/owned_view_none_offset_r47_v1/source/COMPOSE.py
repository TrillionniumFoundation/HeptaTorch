"""Exact None-offset/feeb composition with same-block u64 reuse in three owners."""
import ast,copy,hashlib,json,pathlib,re,sys,types,zlib
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";PREFIX="tools/current_runtime/source/"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(read,name,e):
 m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def decoded(read,e):
 d=zlib.decompressobj();b=d.decompress(read(e["file"]));b+=d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["decoded"];return json.loads(b)
def sources(read,I):return {n:read(e)for n,e in I["source82"].items()}
def clients(read,I):return {r:{n:read(e)for n,e in I[r].items()}for r in("client14","canonical_client14")}
def const_apply(source,S,M,CT,inverse=False):
 out=dict(source);out[RR]=CT.replace_functions(source[RR],dict(functions=S),inverse)
 owners=sorted({row["owner"]for row in S.values()})
 for owner in owners:
  part={n:r for n,r in S.items()if r["owner"]==owner}
  out[owner]=CT.replace_functions(source[owner],dict(functions=part),inverse)
 man=json.loads(source[MR]);p=M.parse_source(out[RR])
 man["runtime"].update(sha256=pin(out[RR])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
 for row in man["units"]:
  path=PREFIX+row["path"]
  if path in owners:row["sha256"]=pin(out[path])["sha256"]
 out[MR]=M.json_bytes(man)
 assert {n for n in source if source[n]!=out[n]}=={RR,MR,*owners}
 return out
def compose(read,q,M,base,bc,root,rc):
 AH=json.loads(read(q["analysis_handoff"]));AR=json.loads(read(AH["report"]));AQ=json.loads(read(AH["request"]));AC=read(AH["controller"])
 assert AH["status"]==AR["status"]=="PASS_EXACT_COMPOSITION_AND_VERIFIED_CONST_CENSUS_ONLY"
 I=json.loads(read(AQ["combined_index"]))
 NH=json.loads(read(AQ["none_static_handoff"]));NQ=json.loads(read(NH["request"]));NS=json.loads(read(NH["spec"]))
 assert NS==NQ["spec"]
 T=module(read,"none_feeb_original_presence_transform",NH["transform"]);V=module(read,"none_feeb_original_presence_verifier",NH["verifier"])
 PI=json.loads(read(NQ["parent_index"]));NI=json.loads(read(NH["source_index"]))
 assert M.LIMITS==I["limits"]==NI["limits"]==PI["limits"]and len(M.LIMITS)==14
 def endpoint(src,cs,index):
  assert len(src)==len(index["source82"])==82 and set(src)==set(index["source82"])
  for n,b in src.items():assert pin(b)=={k:index["source82"][n][k]for k in("bytes","sha256")}
  assert set(cs)=={"client14","canonical_client14"}
  for role,rows in cs.items():
   assert len(rows)==len(index[role])==14 and set(rows)==set(index[role])
   for n,b in rows.items():assert pin(b)=={k:index[role][n][k]for k in("bytes","sha256")}
 endpoint(base,bc,PI);endpoint(root,rc,I)
 none,nc=T.apply(base,bc,NS,M);endpoint(none,nc,NI)
 assert T.apply(none,nc,NS,M,True)==(base,bc)
 original_fact=decoded(read,q["recorded_original_fact"])
 assert original_fact["status"]=="PASS_EXACT_FEEB_NONE_COMPOSITION_AND_SAME_BLOCK_LITERAL_PROOF_ONLY"
 rf=original_fact["parent_feeb_fact"];nf=original_fact["parent_none_fact"]
 assert T.apply(base,bc,NS,M)==(none,nc)
 SP=json.loads(read(AH["composed_spec"]));assert SP["clients"]==NS["clients"]and SP["contract"]==NS["contract"]and SP["schema"]==NS["schema"]
 bd=M.parse_source(base[RR])["definitions"];rd=M.parse_source(root[RR])["definitions"];nd=M.parse_source(none[RR])["definitions"]
 assert set(bd)==set(rd)==set(nd)
 changed={n for n in bd if bd[n]!=rd[n]};overlap=changed&set(NS["functions"])
 assert overlap=={"native_f32_owned_graph_query_r46_v1"}and sorted(changed)==AR["root_changed"]
 for name,row in SP["functions"].items():
  assert row["owner"]==NS["functions"][name]["owner"]and row["edits"]==NS["functions"][name]["edits"]and row["before"].encode()==rd[name]
  made=rd[name]
  for e in row["edits"]:
   a,b=e["before"].encode(),e["after"].encode();assert made.count(a)==1;made=made.replace(a,b,1)
  assert made==row["after"].encode()
  if name not in overlap:assert row==NS["functions"][name]
 composed,cc=T.apply(root,rc,SP,M);assert T.apply(composed,cc,SP,M,True)==(root,rc)
 vp=V.verify(root,composed,rc,cc,SP,M,json.loads(read(NQ["frozen58_observations"])))
 assert vp==json.loads(read(AR["original_none_verifier"]))
 locations={}
 for row in json.loads(base[MR])["units"]:
  path=PREFIX+row["path"]
  for name in M.parse_source(base[path],unit=True)["definitions"]:locations.setdefault(name,[]).append(path)
 assert all(len(locations[n])==1 for n in changed)
 owners={n:p[0]for n,p in locations.items()if len(p)==1}
 env=dict(M=M,owners=owners,RR=RR,MR=MR,PREFIX=PREFIX,pin=pin,re=re,json=json)
 at=ast.parse(AC);lines=AC.decode().splitlines(keepends=True);pure={}
 for name in("block_parts","project_function","update"):
  nodes=[n for n in at.body if isinstance(n,ast.FunctionDef)and n.name==name];assert len(nodes)==1;n=nodes[0]
  text="".join(lines[n.lineno-1:n.end_lineno]);pure[name]=dict(source=text,pin=pin(text.encode()));exec(compile(text,AH["controller"]["path"],"exec"),env)
 project,update=env["project_function"],env["update"];base_name=json.loads(base[MR])["name"];root_name=json.loads(root[MR])["name"]
 assert dict(before=base_name,after=root_name)==AQ["manifest_name_projection"]
 assert update(base,{n:rd[n]for n in changed},root_name)==root
 assert update(none,{n:project(nd[n],bd[n],rd[n])for n in changed},root_name)==composed
 cd=M.parse_source(composed[RR])["definitions"]
 assert update(composed,{n:project(cd[n],rd[n],bd[n])for n in changed},base_name)==none
 RP=decoded(read,AH["root_projection"]);assert RP["manifest_name_projection"]==AQ["manifest_name_projection"]and set(RP["functions"])==changed
 for n,r in RP["functions"].items():assert r==dict(owner=owners[n],before=bd[n].decode(),after=rd[n].decode(),composed=cd[n].decode())
 other={r:dict(nc[r])for r in nc}
 for role,rows in RP["client_edits"].items():
  for row in rows:
   name=row["name"];assert bc[role][name]==row["whole_before_utf8"].encode()and rc[role][name]==row["whole_after_utf8"].encode()
   for e in row["edits"]:
    a,b=e["before"].encode(),e["after"].encode();assert other[role][name].count(a)==1;other[role][name]=other[role][name].replace(a,b,1)
   assert other[role][name]==cc[role][name]
   rev=other[role][name]
   for e in reversed(row["edits"]):assert rev.count(e["after"].encode())==1;rev=rev.replace(e["after"].encode(),e["before"].encode(),1)
   assert rev==nc[role][name]
 assert other==cc
 QP=decoded(read,AH["query_four_preimages"]);assert QP==dict(common=bd["native_f32_owned_graph_query_r46_v1"].decode(),none=nd["native_f32_owned_graph_query_r46_v1"].decode(),feeb=rd["native_f32_owned_graph_query_r46_v1"].decode(),composed=cd["native_f32_owned_graph_query_r46_v1"].decode())
 CF=decoded(read,AH["const_candidates_and_proofs"]);assert CF["status"]=="CENSUS_ONLY_NOT_APPLIED"and CF["verifier"]==AH["constant_verifier"]
 CV=module(read,"none_feeb_same_block_const_verifier",AH["constant_verifier"]);CT=module(read,"none_feeb_same_block_whole_transform",q["constant_transform"])
 allowed=set(q["constant_policy"]["owners"]);excluded=set(q["constant_policy"]["excluded_functions"]);pattern=q["constant_policy"]["excluded_name_regex"]
 assert allowed=={PREFIX+"units/"+n+".hepta"for n in("alpha_f64_partition_r39_v1","scan3920v1_04","f32_f64_fill_joint_partition_r40_v1_extra_1")}
 graphH=json.loads(read(q["root_graph_handoff"]));assert set(graphH["changed_functions"])<=excluded
 selected={n:r for n,r in CF["functions"].items()if r["owner"]in allowed and n not in excluded and not re.search(pattern,n)}
 assert selected and "native_f32_owned_graph_query_r46_v1"not in selected
 proofs={};oparsed={p:M.parse_source(composed[p],unit=True)for p in allowed}
 for name,row in selected.items():
  b,a=row["before"].encode(),row["after"].encode();assert b==cd[name]==oparsed[row["owner"]]["definitions"][name]
  pr=CV.verify_function(b,a,oparsed[row["owner"]]["signatures"]);assert pr==CF["proofs"][name];proofs[name]=pr
 final=const_apply(composed,selected,M,CT);assert const_apply(final,selected,M,CT,True)==composed
 fd=M.parse_source(final[RR])["definitions"];assert set(fd)==set(cd)and {n for n in cd if cd[n]!=fd[n]}==set(selected)
 assert fd["native_f32_owned_graph_query_r46_v1"]==cd["native_f32_owned_graph_query_r46_v1"]
 for role in cc:
  assert len(cc[role])==14
  for name,b in cc[role].items():ast.parse(b,name)
 changed_owners={r["owner"]for r in SP["functions"].values()}|{r["owner"]for r in selected.values()}
 assert {n for n in root if root[n]!=final[n]}=={RR,MR,*changed_owners}
 function_proof={n:dict(owner=owners[n],root_before=pin(rd[n]),intermediate=pin(cd[n]),final=pin(fd[n]),whole_root_before_utf8=rd[n].decode(),whole_intermediate_utf8=cd[n].decode(),whole_final_utf8=fd[n].decode())for n in sorted(set(SP["functions"])|set(selected))}
 fact=dict(status="PASS_EXACT_FEEB_NONE_COMPOSITION_AND_SAME_BLOCK_LITERAL_PROOF_ONLY",analysis_handoff=q["analysis_handoff"],parent_feeb_fact=rf,parent_none_fact=nf,
  root_index=AQ["combined_index"],none_index=NH["source_index"],common_index=NQ["parent_index"],root_projection=AH["root_projection"],pure_projection_functions=pure,
  original_none_spec=NH["spec"],composed_none_spec=AH["composed_spec"],original_none_proof=vp,root_changed_functions=sorted(changed),
  constant_transform=q["constant_transform"],constant_verifier=AH["constant_verifier"],constant_policy=q["constant_policy"],constant_selected=sorted(selected),removed_constants=sum(p["removed_constants"]for p in proofs.values()),constant_proofs=proofs,
  selected_const_whole_functions=selected,changed_functions=sorted(function_proof),changed_owners=sorted(changed_owners),full_functions=function_proof,
  both_source82_orders_equal=True,both_two14_orders_equal=True,all_complete_inverses=True,original14limits=M.LIMITS,compiler_executed=False,native_executed=False,recorded_parent_facts_not_reexecuted=True)
 return dict(builder=M,root_index=I,none_index=NI,root_source=root,none_source=none,intermediate=composed,source=final,root_clients=rc,none_clients=nc,clients=cc,fact=fact)
