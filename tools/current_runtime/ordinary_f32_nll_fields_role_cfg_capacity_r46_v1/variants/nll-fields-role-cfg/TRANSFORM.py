import hashlib,json,re
OWNER="nll_saved_failure_owner32_r46_v1"
ROOT="classnll3410_backward_check"
PRIVATE=("nll_saved_failure_owner32_r46_v1","nll_saved_metadata32_r46_v1","nll_saved_private_logsoftmax_header32_r46_v1","nll_saved_weight_metadata32_r46_v1")
ROOT_BLOCKS=("nll_order_axis","nll_order_compare","nll_order_outer","nll_order_swap","nll_order_tie")
def blocks(G,text):return {n:"\n".join(ls)+"\n"for n,ps,ls in G.split_function(text)[1]}
def produce(before,fields,role,cfg,root_after):
 assert set(before)==set(PRIVATE)|{ROOT}
 f_input={n:before[n]for n in fields.EXPECTED}
 f_after,added,pf=fields.produce(f_input);stage1=dict(before);stage1.update(f_after)
 owner,newrole,rd=role.transform(stage1[OWNER],before[OWNER])
 rp=role.prove(stage1[OWNER],owner,newrole,fields.Model)
 stage2=dict(stage1);stage2[OWNER]=owner;added=dict(added);assert role.HELPER not in added;added[role.HELPER]=newrole
 assert set(added)=={fields.HELPER,role.HELPER}
 final=dict(stage2);newfinal=dict(added);cfgproof={}
 for name in PRIVATE:final[name],cfgproof[name]=cfg.full_local_cfg_projection(stage2[name])
 for name,text in added.items():newfinal[name],cfgproof[name]=cfg.full_local_cfg_projection(text)
 proposed,changes,_=cfg.transform_function(before[ROOT]);bm=blocks(cfg,before[ROOT]);am=blocks(cfg,proposed);root=before[ROOT]
 for bn in ROOT_BLOCKS:assert root.count(bm[bn])==1;root=root.replace(bm[bn],am[bn],1)
 assert root==root_after;final[ROOT]=root;rootproof=cfg.verify_pair(before[ROOT],root)
 assert blocks(cfg,final[ROOT])["nll_contiguous_start"]==bm["nll_contiguous_start"]
 for name in before:assert fields.blocks(final[name])[0]==fields.blocks(before[name])[0]
 for name in added:assert fields.blocks(newfinal[name])[0]==fields.blocks(added[name])[0]
 for name,p in cfgproof.items():
  chain=[p[k]for k in("forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2")]
  expected=stage2[name]if name in stage2 else added[name];result=final[name]if name in final else newfinal[name]
  assert chain[0]["whole_before"]==expected and chain[-1]["whole_after"]==result
  for a,b in zip(chain,chain[1:]):assert a["whole_after"]==b["whole_before"]
  back=result
  for step in reversed(chain):assert back==step["whole_after"];back=step["whole_before"]
  assert back==expected
 stages={"original":before,"after_fields":stage1,"after_role":stage2,"new_helpers_before_cfg":added,"final":final,"new_helpers_after_cfg":newfinal}
 proof={"schema":"heptatorch.nll.fields-role-cfg.scoped.whole-effect-composition.r46.v1","stages":stages,"fixed_fields":pf,"role_subgraph":rp,"role_inverse":rd,"whole_cfg":cfgproof,"classnll_scoped_pure":rootproof,"all_whole_stage_inverses":True,"all_original_opaque_events_checked_operations_and_control_semantics_preserved":True,"all_original_typed_function_headers_unchanged":True,"new_helpers_same_interface_owner":True,"source_only":True,"behavior_qualified":False}
 stats={}
 for name,p in cfgproof.items():
  b=stage2[name]if name in stage2 else added[name];a=final[name]if name in final else newfinal[name]
  stats[name]={"bytes_before_cfg":len(b.encode()),"bytes_after_cfg":len(a.encode()),"empty_blocks":len(p["forwarding"]["removed_instruction_free_blocks"]),"forwarding_edges":len(p["forwarding"]["transitions"]),"constant_parameters":sum(len(v["removed_parameters"])for v in p["constant_parameters"]["blocks"].values()),"merged_terminal_blocks":len(p["terminal_blocks"]["merged_blocks"]),"dead_parameters1":sum(len(v["removed_parameters"])for v in p["liveness1"]["changed_blocks"].values()),"dead_parameters2":sum(len(v["removed_parameters"])for v in p["liveness2"]["changed_blocks"].values())}
 return final,newfinal,proof,stats
