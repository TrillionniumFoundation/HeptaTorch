function reviewCompleteGatherOriginalScope(G,defs,callers,need){
 const same=(a,b)=>G.same(a,b),body=n=>{need(Object.hasOwn(defs,n),"complete original scope function "+n);return defs[n];};
 const rows=n=>G.splitFunction(body(n))[1];
 const blocks=n=>Object.fromEntries(rows(n).map(([k,p,l])=>[k,[p,l]]));
 const block=(n,k)=>{const bs=blocks(n);need(Object.hasOwn(bs,k),"original scope block "+n+"."+k);return bs[k][1].join("\n")+"\n";};
 const requireLines=(n,k,ls)=>{const actual=block(n,k);for(const l of ls)need(actual.includes(l),"original complete scope line "+n+"."+k);return actual;};
 const expected={gather:["gather_command"],gather_command:["softmin_protocol_previous_command"],concat_shape:["tensor_join"],tensor_join:["cat","stack"],cat:["concat_command"],stack:["concat_command"],concat_command:["softmin_protocol_previous_command"]};
 need(same(Object.fromEntries(Object.keys(expected).map(n=>[n,[...(callers[n]||[])].sort()])),expected),"original complete logical caller graph");
 const gate={};
 gate.valid_f32_entry=requireLines("valid_f32","b0",['  v2:u64 = call(v0,v1) {"function":"valid"}','  v4:bool = compare.eq(v2,v3)','  branch v4 b1(v0) b2(v0,v1)']);
 gate.valid_f32_dtype=requireLines("valid_f32","b2",['  v10:u64 = call(v7,v8) {"function":"tensor_dtype"}','  v11:u64 = const() {"value":0}','  v12:bool = compare.ne(v10,v11)','  branch v12 b3(v7) b4(v7)']);
 gate.dtype_rejection=requireLines("valid_f32","b3",['  v17:u64 = const() {"value":7}','  v18:u64 = call(v13,v17) {"function":"terror"}','  ret(v18)']);
 gate.dtype_acceptance=requireLines("valid_f32","b4",['  v19:u64 = const() {"value":1}','  ret(v19)']);
 gate.rank_guard=requireLines("valid","inspect",['  v4:u64 = call(s_inspect,x_inspect) {"function":"dptr"}','  v5:u64 = call(s_inspect,v4) {"function":"f64selection_state_word_v1"}','  v6:u64 = const() {"value":4}','  v7:bool = compare.gt(v5,v6)','  branch v7 refuse(s_inspect) resize_valid_geometry(s_inspect,v4,r_inspect)']);
 gate.rank_rejection=requireLines("valid","refuse",['  v8:u64 = const() {"value":7}','  v9:u64 = call(s_refuse,v8) {"function":"terror"}','  ret(v9)']);
 gate.terror_returns_zero=requireLines("terror","b3",['  v13:u64 = const() {"value":0}','  ret(v13)']);
 gate.dtype_offset=requireLines("tensor_dtype","b0",['  v2:u64 = call(v0,v1) {"function":"dptr"}','  v3:u64 = const() {"value":576}','  v4:u64 = int.add.wrap(v2,v3)','  v5:u64 = call(v0,v4) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}']);
 const readers=["f64selection_state_word_v1","r43_local_getw_scan3920v1_19","r43_local_getw_alpha_f64_partition_r39_v1"];
 const canonical=body(readers[0]).replace("fn "+readers[0]+"(","fn CHECKED_WORD(");
 for(const n of readers)need(body(n).replace("fn "+n+"(","fn CHECKED_WORD(")===canonical,"same whole original checked word reader");
 gate.same_complete_checked_word_reader=canonical;
 const g={};
 const grows={
 b0:['  v7:u64 = call(v1,v2) {"function":"valid_f32"}','  v8:bool = compare.eq(v7,v6)','  branch v8 b1(v0,v1) b2(v0,v1,v2,v3,v4,v5)'],
 b1:['  v23:u64 = const() {"value":0}','  ret(v23)'],
 b10:['  v101:u64 = call(v92,v96) {"function":"getr"}','  v102:u64 = call(v93,v94) {"function":"dptr"}','  v103:u64 = const() {"value":4}','  v104:bool = compare.gt(v101,v103)'],
 b11:['  v125:u64 = call(v106,v113) {"function":"r43_local_getw_scan3920v1_19"}','  v126:bool = compare.ne(v112,v125)'],
 b12:['  branch v124 b13(v115,v116) b14(v115,v116,v117,v118,v119,v122,v123)'],
 b13:['  v145:u64 = const() {"value":2}','  v146:u64 = call(v128,v145) {"function":"terror"}','  ret(v146)']};
 for(const[k,ls]of Object.entries(grows))g[k]=requireLines("gather",k,ls);
 const gb=blocks("gather"),reachable=new Set(["b0"]),pending=["b0"];
 while(pending.length){const n=pending.pop();for(const[d]of G.parseTerm(gb[n][1].at(-1)).edges||[]){if(n==="b0"&&d==="b2")continue;if(!reachable.has(d)){reachable.add(d);pending.push(d);}}}
 need(same([...reachable].sort(),["b0","b1"]),"original gather rejected prefix cannot reach later work");
 const c={},crows={
 b0:['  v6:u64 = const() {"value":0}','  jump b1(v0,v1,v2,v3,v4,v5,v6,v6,v6)'],
 b2:['  v38:u64 = call(v17,v18,v37) {"function":"wire_node"}','  v39:u64 = call(v18,v38) {"function":"valid_f32"}','  v41:bool = compare.eq(v39,v40)','  branch v41 b4(v17,v18) b5(v17,v18,v19,v20,v21,v22,v23,v24,v25,v38)'],
 b4:['  v62:u64 = const() {"value":0}','  ret(v62)'],
 b5:['  v63:u64 = call(v53,v61) {"function":"dptr"}','  v64:u64 = call(v53,v63) {"function":"r43_local_getw_scan3920v1_19"}'],
 b13:['  v187:u64 = select(v181,v178,v175)','  jump b14(v169,v170,v171,v172,v173,v174,v187,v176,v177)'],
 b14:['  jump b1(v188,v189,v190,v191,v192,v193,v194,v195,v201)'],
 b16:['  v240:u64 = call(v214,v219) {"function":"dptr"}','  v241:u64 = call(v214,v240) {"function":"r43_local_getw_scan3920v1_19"}','  v242:u64 = const() {"value":38}','  v246:u64 = select(v243,v245,v241)','  v247:u64 = const() {"value":4}','  v248:bool = compare.gt(v246,v247)','  branch v248 b17(v213,v214) b18(v213,v214,v215,v216,v217,v218,v219,v220,v246)'],
 b17:['  v269:u64 = const() {"value":2}','  v270:u64 = call(v250,v269) {"function":"terror"}','  ret(v270)']};
 for(const[k,ls]of Object.entries(crows))c[k]=requireLines("concat_shape",k,ls);
 const cb=blocks("concat_shape"),initial=G.parseTerm(cb.b0[1].at(-1)),gateedge=G.parseTerm(cb.b2[1].at(-1));
 need(initial.edges[0][0]==="b1"&&initial.edges[0][1][6]==="v6","original selected initial zero");
 need(gateedge.edges[1][0]==="b5"&&gateedge.edges[1][1].at(-1)==="v38","original successful checked wire result");
 const relations={b5:[6,9],b7:[6,9],b8:[6,9],b10:[6,9],b11:[6,9],b12:[6,9],b13:[6,9],b14:[6,null]},trace=[];
 for(const[n,[pi,ci]]of Object.entries(relations)){
  const[ps,ls]=cb[n],labels={[ps[pi][0]]:"previous"};if(ci!==null)labels[ps[ci][0]]="checked";
  if(n==="b13"){need(ps[pi][0]==="v175"&&ps[ci][0]==="v178","original selected combination");labels.v187="previous_or_checked";}
  for(const[d,args]of G.parseTerm(ls.at(-1)).edges||[]){
   if(Object.hasOwn(relations,d)){const[dpi,dci]=relations[d];need(["previous","previous_or_checked"].includes(labels[args[dpi]]),"original selected previous or checked edge");if(dci!==null)need(labels[args[dci]]==="checked","original selected checked edge");trace.push({from:n,to:d,previous:args[dpi],checked:dci===null?null:args[dci]});}
   else if(d==="b1")need(n==="b14"&&args[6]===ps[pi][0],"original selected loop carries previous");
   else need(d==="b6","original selected remaining edge");
  }
 }
 const callersEvidence={};for(const n of Object.keys(expected))if(!["gather","concat_shape"].includes(n))callersEvidence[n]=body(n);
 requireLines("tensor_join","b12",['  v122:u64 = call(v113,v117) {"function":"getr"}','  v123:u64 = const() {"value":0}','  v124:bool = compare.eq(v122,v123)','  branch v124 b13(v113,v114) b14(v113,v114,v115,v116,v117,v122)']);
 requireLines("tensor_join","b16",['  v170:u64 = call(v158,v159,v160,v161,v169,v165) {"function":"concat_shape"}']);
 requireLines("cat","b0",['  v5:u64 = const() {"value":37}','  v6:u64 = call(v0,v1,v5,v2,v3,v4) {"function":"tensor_join"}']);
 requireLines("stack","b0",['  v5:u64 = const() {"value":38}','  v6:u64 = call(v0,v1,v5,v2,v3,v4) {"function":"tensor_join"}']);
 for(const n of ["gather","concat_shape"])need(body(n).split('{"function":"valid_f32"}').length===2,"one original complete F32 gate "+n);
 return{status:"PASS_EXISTING_GATHER_AND_CAT_STACK_F32_GATE_SCOPE",direct_callers:expected,complete_gate_blocks:gate,gather:{entry:g,all_non_entry_work_dominated_by_valid_f32_success:true,rank_read_and_wire_rank_match_guard_preserved:true},concat:{blocks:c,selected_node_induction:trace,selected_node_zero_or_previously_checked_F32_node:true,each_wire_node_checked_before_metadata_reads:true,output_rank_limit4_guard_preserved:true,empty_and_rejection_paths_not_assumed_F32:true},complete_unchanged_callers:callersEvidence,scope_boundary:"Only two existing bounded F32 operator functions are candidates; generic gates/readers/geometry/F64 callers are unchanged, opaque and never executed. All arbitrary malformed/empty/rejected inputs remain covered by whole-CFG equivalence.",no_high_rank_or_other_dtype_acceptance_added:true};
}
