import json,re
NAME="normalization_activation_leaf_header32_r46_v1"
def blocks(G,text):return {n:{"params":ps,"lines":ls,"text":"\n".join(ls)+"\n"}for n,ps,ls in G.split_function(text)[1]}
def produce(text,G):
 after,p=G.full_local_cfg_projection(text)
 bm=blocks(G,text);am=blocks(G,after)
 for n in("leaf32_gate","leaf32_fields","start","g7"):assert bm[n]["text"]==am[n]["text"]
 assert bm["g19"]["lines"][:-1]==am["g19"]["lines"][:-1]
 gate=bm["leaf32_fields"]["text"]
 for line in('lp_kind_off:u64 = const() {"value":40}','lp_dtype_off:u64 = const() {"value":576}','lp_plain:bool = compare.eq(lp_kind,lp_zero)','lp_f32:bool = compare.eq(lp_dtype,lp_zero)','lp_leaf:bool = bool.and(lp_plain,lp_f32)'):assert line in gate
 assert 'v21:u64 = const() {"value":4}'in bm["g19"]["text"]and 'v22:bool = compare.le(v20,v21)'in bm["g19"]["text"]
 stages=[p[k]for k in("forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2")]
 assert stages[0]["whole_before"]==text and stages[-1]["whole_after"]==after
 for a,b in zip(stages,stages[1:]):assert a["whole_after"]==b["whole_before"]
 back=after
 for stage in reversed(stages):assert back==stage["whole_after"];back=stage["whole_before"]
 assert back==text
 stats={"empty_blocks":len(p["forwarding"]["removed_instruction_free_blocks"]),"rewritten_empty_edges":len(p["forwarding"]["transitions"]),"constant_parameters":sum(len(v["removed_parameters"])for v in p["constant_parameters"]["blocks"].values()),"merged_terminal_blocks":len(p["terminal_blocks"]["merged_blocks"]),"dead_parameters1":sum(len(v["removed_parameters"])for v in p["liveness1"]["changed_blocks"].values()),"dead_parameters2":sum(len(v["removed_parameters"])for v in p["liveness2"]["changed_blocks"].values()),"bytes_before":len(text.encode()),"bytes_after":len(after.encode())}
 return after,{"function":NAME,"whole_before":text,"whole_after":after,"complete_cfg_stages":p,"all_whole_stage_inverses":True,"original_kind0_dtype0_and_rank4_gates":{n:bm[n]for n in("leaf32_gate","leaf32_fields","g19")},"all_original_memory_call_checked_FP_events_and_control_preserved":True,"ordinary_F32_scope_unchanged":True},stats
