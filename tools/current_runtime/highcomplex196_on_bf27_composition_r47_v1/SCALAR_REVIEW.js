function reviewScalarComposition(P,makeReview){
 const R=makeReview(),need=(v,m)=>{if(!v)throw Error(m);},max=(1n<<64n)-1n,types=[...Array.from({length:18},(_,i)=>BigInt(i)),max],ranks=[0n,1n,4n,5n,6n,63n,64n,65n,max],qs=[0n,1n,2n,max],kinds=[0n,1n,3n,7n,43n,44n,64162n,max],views=[0n,1n,2n,max];
 const parsed={},slices={};
 function parsedBody(name,side){const k=name+"/"+side;return parsed[k]||(parsed[k]=R.parse(P.functions[name][side].text));}
 function add(key,name,side,outputs,boundary){const f=parsedBody(name,side),bs=Object.values(f.blocks).filter(b=>outputs.every(n=>b.instructions.some(x=>x.outputs.some(([m])=>m===n))));need(bs.length===1,"one output block "+key);slices[key]=R.slice(f,bs[0].name,outputs,boundary);}
 const get=(key,values)=>R.calculate(slices[key],values),num=x=>typeof x==="bigint"?(x<=BigInt(Number.MAX_SAFE_INTEGER)?Number(x):x.toString()):x,row=a=>a.map(num);
 const ranges=[
 ["rankn_to_copy_tensor","hho_cs_half","castad_cs_dtype"],["rankn_to_copy_tensor","hho_co_half","hho_co_dtype"],["rankn_to_copy_tensor","hho_rg_half","hho_rg_source_dtype"],["rankn_cast_ad_header_r46_v1","hho_cp_half","cp_dtype"],["normalization_cast_selected_r46_v1","hho_if_half","hho_if_dtype"],["rankn_views_tensor","hho_cfs_half","cfs_dtype"],["rankn_views_tensor","hho_ces_half","ces_dtype"],["normalization_cast_backward_r46_v1","hho_bf_half","hho_bf_dtype"]
 ];
 const rangeRows=[];
 ranges.forEach(([name,out,d],i)=>{for(const side of["before","after"])add("range"+i+side,name,side,[out],[d]);for(const type of types){const before=get("range"+i+"before",{[d]:type})[out],after=get("range"+i+"after",{[d]:type})[out];need(before===[5n,6n,13n].includes(type)&&after===[5n,6n,7n,8n,13n].includes(type),"exact union range "+name);rangeRows.push(row([i,type,before,after]));}});
 const geometryRows=[];
 for(const[nameIndex,name]of["ranknf64suffix_geometry","strided60015_gradient_structure","u1542_rankn_adview_geometry_valid"].entries()){
 add("geo"+nameIndex+"before",name,"before",["v364"],["rank_data","v359"]);add("geo"+nameIndex+"after",name,"after",["hc196_geo_allowed"],["rank_data","v359"]);
 for(const d of types)for(const rank of ranks){const a=get("geo"+nameIndex+"before",{v359:d,rank_data:rank}).v364,b=get("geo"+nameIndex+"after",{v359:d,rank_data:rank}).hc196_geo_allowed;need(b===(a||(rank>4n&&(d===7n||d===8n))),"geometry union");geometryRows.push(row([nameIndex,d,rank,a,b,rank<=64n&&a,rank<=64n&&b]));}}
 for(const side of["before","after"]){add("owned"+side,"native_half_owned_graph_type_admit_r47_v1",side,["combined_admitted"],["rank","dtype","kind"]);add("nograd"+side,"native_f32_nograd_fill_admit_v1",side,["hf_selected","hf_cast"],["hfr","hfd","hfq","hfk","hfv"]);add("audit"+side,"native_half_cast_fill_audit_r47_v1",side,["ht_selected","ht_expected"],["htd","htq","htk","htv"]);add("auditdomain"+side,"native_half_cast_fill_audit_r47_v1",side,["h_domain"],["hr","hd"]);add("fill"+side,"complex_fill_v1",side,["cc_selected","cc_typed","cc_tracked","cc_plain"],["cc_rank","cc_dtype","cc_req","cc_kind","cc_view"]);}
 add("fillAdded","complex_fill_v1","after",["hc196_fcselected","hc196_fccast"],["hc196_fcrank","hc196_fctyped","hc196_fctracked","hc196_fcplain","hc196_fckind"]);
 const naive=P.functions.native_f32_nograd_fill_admit_v1.after.text.replace("bool.and(hc196_hforiginal,hf_leaf)","bool.and(hf_typed,hf_leaf)");
 need(naive!==P.functions.native_f32_nograd_fill_admit_v1.after.text,"naive counterexample mutation");
 const nf=R.parse(naive);slices.nogradNaive=R.slice(nf,"high_half_fill_select",["hf_selected"],["hfr","hfd","hfq","hfk","hfv"]);
 const ownedRows=[];for(const d of types)for(const rank of ranks)for(const k of kinds){const v={rank,dtype:d,kind:k},a=get("ownedbefore",v).combined_admitted,b=get("ownedafter",v).combined_admitted;need(b===(a||(rank>4n&&rank<=64n&&(d===7n||d===8n)&&(k===0n||k===44n))),"owned type union");ownedRows.push(row([d,rank,k,a,b]));}
 const selectorRows=[],counterexamples=[],counts={rows:0,old_nograd:0,new_nograd:0,old_audit:0,new_audit:0,old_fill:0,new_fill:0,naive_FP8_leaf_disagreements:0,old_selector_removals:0};
 for(const d of types)for(const rank of ranks)for(const q of qs)for(const k of kinds)for(const v of views){
  const ng={hfd:d,hfr:rank,hfq:q,hfk:k,hfv:v},a=get("nogradbefore",ng),b=get("nogradafter",ng),naiveSelected=get("nogradNaive",ng).hf_selected;
  const high=rank>4n&&rank<=64n,wide=d===7n||d===8n,fp8=d>=14n&&d<=17n,tracked=q===1n,plain=v===0n;
  const wantNG=a.hf_selected||(fp8&&high&&tracked&&plain&&k===43n);need(b.hf_selected===wantNG&&a.hf_cast===b.hf_cast,"no-grad exact domain");
  const auditValues={htd:d,htq:q,htk:k,htv:v},domainA=get("auditdomainbefore",{hr:rank,hd:d}).h_domain,domainB=get("auditdomainafter",{hr:rank,hd:d}).h_domain;
  need(domainA===domainB,"audit outer domain retained");const aa=get("auditbefore",auditValues),ab=get("auditafter",auditValues),oldAudit=domainA&&aa.ht_selected,newAudit=domainB&&ab.ht_selected;
  need(newAudit===(oldAudit||(wide&&high&&tracked&&((k===0n&&plain)||(k===44n&&v===1n))))&&aa.ht_expected===ab.ht_expected,"audit exact added leaf/view family");
  const fv={cc_dtype:d,cc_rank:rank,cc_req:q,cc_kind:k,cc_view:v},fa=get("fillbefore",fv),fb=get("fillafter",fv);
  need(JSON.stringify(fa)===JSON.stringify(fb),"root three-fill first selector retained");
  const extra=get("fillAdded",{hc196_fcrank:rank,hc196_fctyped:fb.cc_typed,hc196_fctracked:fb.cc_tracked,hc196_fcplain:fb.cc_plain,hc196_fckind:k}),newFill=fb.cc_selected||extra.hc196_fcselected;
  need(newFill===(fa.cc_selected||(wide&&high&&tracked&&plain&&k===0n)),"complex fill exact added leaf domain");
  need(!(a.hf_selected&&!b.hf_selected)&&!(oldAudit&&!newAudit)&&!(fa.cc_selected&&!newFill),"no old selector removal");
  const graphMarker=newFill?(fb.cc_selected?2:extra.hc196_fccast?2:1):0;
  if(naiveSelected!==b.hf_selected){need(naiveSelected&&!b.hf_selected&&fp8&&high&&tracked&&plain&&k===0n,"only unsupported FP8 leaf naive difference");counterexamples.push(row([d,rank,q,k,v,a.hf_selected,naiveSelected,b.hf_selected]));counts.naive_FP8_leaf_disagreements++;}
  selectorRows.push(row([d,rank,q,k,v,a.hf_selected,b.hf_selected,oldAudit,newAudit,fa.cc_selected,newFill,graphMarker,naiveSelected]));
  counts.rows++;counts.old_nograd+=+a.hf_selected;counts.new_nograd+=+b.hf_selected;counts.old_audit+=+oldAudit;counts.new_audit+=+newAudit;counts.old_fill+=+fa.cc_selected;counts.new_fill+=+newFill;
 }
 need(counts.rows===21888&&counts.naive_FP8_leaf_disagreements===16,"complete boundary table and concrete FP8 counterexamples");
 for(const side of["before","after"])add("class"+side,"capacity_graph_classification_shared_r46_v1",side,["cxg_complex_inline"],["gcl_dtype","gcl_rank","gcl_origin","cxg_complex_type"]);
 const classRows=[];for(const d of types)for(const rank of ranks)for(const origin of[0n,111n,112n,113n,114n,max])for(const complexFlag of[false,true]){const x={gcl_dtype:d,gcl_rank:rank,gcl_origin:origin,cxg_complex_type:complexFlag},a=get("classbefore",x).cxg_complex_inline,b=get("classafter",x).cxg_complex_inline;need(b===(a||((d===7n||d===8n)&&rank>4n&&rank<=64n&&(origin===112n||origin===113n))),"classification exact addition");classRows.push(row([d,rank,origin,complexFlag,a,b]));}
 const widths=[["strided60015_allocate_gradient","span_num_width","span_num_dtype"],["stridedlayout60021_gather","start_num_width","start_num_dtype"],["stridedlayout60021_raw_scatter","start_num_width","start_num_dtype"],["stridedlayout60021_reduce","start_num_width","start_num_dtype"],["strided60015_scatter","start_num_width","start_num_dtype"],["strided60015_span","start_num_width","start_num_dtype"],["rank_transition_scatter_body_cast_r46_v1","start_num_width","start_num_dtype"]];
 const widthRows=[];widths.forEach(([name,out,dtype],i)=>{for(const side of["before","after"])add("width"+i+side,name,side,[out],[dtype]);for(const d of types){const a=get("width"+i+"before",{[dtype]:d})[out],b=get("width"+i+"after",{[dtype]:d})[out];need(b===(d===7n?8n:d===8n?16n:a),"complex width and old width preservation");widthRows.push(row([i,d,a,b]));}});
 const arithmeticRows=[];
 for(const[i,[name,out,dtype]]of [["strided60015_scatter","hh196_start_arithmetic_tag","start_num_dtype"],["strided60015_add_gradient","hh196_begin_arithmetic_tag","begin_num_dtype"]].entries()){
  for(const side of["before","after"])add("tag"+i+side,name,side,[out],[dtype]);for(const d of types){const a=get("tag"+i+"before",{[dtype]:d})[out],b=get("tag"+i+"after",{[dtype]:d})[out];need(a===b,"existing arithmetic tag retained");if(d===13n)need(b===13n,"packed complex32 tag");arithmeticRows.push(row([i,d,a,b]));}}
 for(const side of["before","after"])add("write"+side,"f32_grad_fill_previous_tensor_v1",side,side==="before"?["high_rw_preflight","rw_invalid"]:["high_rw_preflight","hc196_rw_any_invalid","high_rw_selected"],["rwd","rw_rank","rw_req","rw_kind","rw_view","rwg","rww"]);
 const writeRows=[];for(const d of[5n,13n,14n,17n,max])for(const rank of[4n,5n,64n,65n])for(const k of[0n,43n,64162n])for(const q of[0n,1n])for(const v of[0n,1n])for(const ng of[0n,1n])for(const word of[0n,255n,256n,max]){
  const values={rwd:d,rw_rank:rank,rw_req:q,rw_kind:k,rw_view:v,rwg:ng,rww:word},a=get("writebefore",values),b=get("writeafter",values),fp8=d>=14n&&d<=17n,newHigh=fp8&&rank>4n&&rank<=64n&&q===1n&&v===0n&&ng===1n&&(k===0n||k===43n);
  need(b.high_rw_preflight===(a.high_rw_preflight||newHigh),"write preflight exact union");
  need(b.hc196_rw_any_invalid===(a.rw_invalid||(newHigh&&word>255n)),"only FP8 oversize rejected");
  if(d===13n)need(b.high_rw_preflight===a.high_rw_preflight&&b.hc196_rw_any_invalid===a.rw_invalid,"C32 write preflight and word domain unchanged");
  if(fp8&&rank>4n&&rank<=64n&&k===0n)need(!get("nogradafter",{hfd:d,hfr:rank,hfq:q,hfk:k,hfv:v}).hf_selected,"new no-grad tracked FP8 leaf not selected");
  writeRows.push(row([d,rank,k,q,v,ng,word,a.high_rw_preflight,b.high_rw_preflight,a.rw_invalid,b.hc196_rw_any_invalid]));
 }
 const clientRows=[];for(const [name,f]of Object.entries(P.clients)){const list=t=>{const m=/if requires_grad and dtype.value not in \(([^)]*)\):/.exec(t);need(m,"literal dtype gate");return m[1].split(",").map(x=>BigInt(x.trim()));};const a=list(f.before.text),b=list(f.after.text);for(const d of types){const old=a.includes(d),cur=b.includes(d);need(cur===(old||d===7n||d===8n),"client dtype union");clientRows.push(row([name,d,old,cur]));}need(b.includes(13n),"client C32 retained");}
 return{schema:"r47.highcomplex196.bf27.scalar-review.v1",status:"PASS_COMPLETE_SOURCE_COMPOSITION_SCALAR_REVIEW",domains:{types:types.map(num),ranks:ranks.map(num),requires:qs.map(num),kinds:kinds.map(num),view_flags:views.map(num)},counts,rows:{rangeRows,geometryRows,ownedRows,selectorRows,counterexamples,classRows,widthRows,arithmeticRows,writeRows,clientRows},slices,scope:"Executed exact scalar instruction cones only, with named descriptor fields and any listed call results supplied as independent boundary values. No raw memory, graph, Owner, mutation, reference observation or native execution. Geometry rows also show the unchanged outer rank<=64 gate; slice-only results beyond that bound do not imply admission.",qualifications:{structure:null,model:null,SOURCE:null,cold:null,native:null,Owner:null,original196:null}};
}