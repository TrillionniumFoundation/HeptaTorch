function reviewTrackedComplexIntegerAdmission(specs, makeEvaluator, pin) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const E=makeEvaluator({}),P0=E.parse(specs[0].before.whole_utf8),P1=E.parse(specs[0].after.whole_utf8),H0=E.parse(specs[1].before.whole_utf8),H1=E.parse(specs[1].after.whole_utf8);
 function slice(block,target,boundary){
  const map=new Map(block.instructions.map(x=>[x.name,x])),required=new Set(),active=new Set();
  function visit(n){
   if(boundary.includes(n)||required.has(n))return;
   need(!active.has(n),"acyclic scalar slice");const x=map.get(n);need(x&&x.op!=="call","no external call in scalar slice "+n);
   active.add(n);x.args.forEach(visit);active.delete(n);required.add(n);
  }
  visit(target);return block.instructions.filter(x=>required.has(x.name));
 }
 const S={
  old:slice(P0.blocks.select,"cxi_selected",["sd","st","sr","sm","real224_requires"]),
  now:slice(P1.blocks.select,"cxi_selected",["sd","st","sr","sm","real224_requires"]),
  source:slice(H1.blocks.cast_source,"sr_complex",["sr_source_dtype"]),
  half:slice(H1.blocks.cast_complex,"ct_selected",["ct_requires","ct_target"]),
  public:slice(P1.blocks.start,"accepted",["valid_result"]),
  graph:slice(P1.blocks.complex_integer_check,"cxc_valid",["cxc_graph"]),
  strict:slice(H1.blocks.cast_tracked_complex_check,"tcc_valid",["tcc_graph"]),
  width:slice(H1.blocks.cast_complex_load,"cx_component_width",["cx_source_dtype"]),
  dtype:slice(H1.blocks.cast_complex_load,"cx_component_dtype",["cx_source_dtype"]),
  output:slice(H1.blocks.b6,"v43",["v37"]),
  truth:slice(H1.blocks.cast_truth,"tr_truth",["tr_real_result","tr_imag_result"])
 };
 function calc(key,env,output){const e={...env};for(const x of S[key])E.instruction(x,e,0);return e[output];}
 const max=(1n<<64n)-1n,types=[...Array.from({length:18},(_,i)=>BigInt(i)),max],requires=[0n,1n,2n,max],ranks=[0n,1n,4n,5n,64n,max],modes=[0n,1n,2n,3n,max],integer=t=>t===1n||t===2n||(t>=9n&&t<=12n);
 let count=0,changed=0,beforeSelected=0,afterSelected=0,unchanged13=0;
 const additions=[],allRows=[];
 for(const sd of types)for(const st of types)for(const q of requires)for(const rank of ranks)for(const mode of modes){
  const env={sd,st,sr:rank,sm:mode,real224_requires:q},old=calc("old",env,"cxi_selected"),now=calc("now",env,"cxi_selected");
  const expectedOld=sd===13n&&integer(st)&&q===1n&&rank<=4n&&mode<=1n;
  const expectedNew=(sd===7n||sd===8n||sd===13n)&&integer(st)&&q===1n&&rank<=4n&&mode<=1n;
  need(old===expectedOld&&now===expectedNew,"exact public predicate");
  need(!old||now,"no old admission removed");
  if(sd===13n){need(old===now,"C32 domain unchanged");unchanged13++;}
  if(old!==now){need((sd===7n||sd===8n)&&now,"only new C64/C128 domain");changed++;additions.push([sd.toString(),st.toString(),q.toString(),rank.toString(),mode.toString()]);}
  count++;beforeSelected+=Number(old);afterSelected+=Number(now);
  allRows.push([sd.toString(),st.toString(),q.toString(),rank.toString(),mode.toString(),old,now]);
 }
 const halfRows=[];
 for(const sd of types)for(const t of types)for(const q of requires){
  const source=calc("source",{sr_source_dtype:sd},"sr_complex");
  const selected=calc("half",{ct_requires:q,ct_target:t},"ct_selected");
  const actual=source&&selected,expected=(sd===7n||sd===8n)&&q===1n&&integer(t);
  need(actual===expected,"exact half-copy special branch");
  halfRows.push([sd.toString(),t.toString(),q.toString(),source,selected,actual]);
 }
 const checks=[];
 for(const x of [0n,1n,2n,9n,max]){
  const p=calc("public",{valid_result:x},"accepted"),g=calc("graph",{cxc_graph:x},"cxc_valid"),s=calc("strict",{tcc_graph:x},"tcc_valid");
  need(p===(x===1n)&&g===(x!==0n)&&s===(x===1n),"exact public/graph return guards");
  checks.push({return_value:x.toString(),public_valid_accepted:p,normalization_graph_nonzero:g,complex_ad_graph_equals_one:s});
 }
 const output=[];
 for(const target of [1n,2n,9n,10n,11n,12n]){
  need(calc("output",{v37:target},"v43")===false,"target is nonzero");
  need(H1.blocks.b6.terminal.kind==="branch"&&H1.blocks.b6.terminal.no==="b9"&&H1.blocks.b6.terminal.noArgs.at(-1)==="v42","zero req forwarded");
  const zero=H1.blocks.b6.instructions.find(x=>x.name==="v42");need(zero.op==="const"&&zero.value===0n,"zero requires literal");
  const allocation=H1.blocks.b9.instructions.find(x=>x.name==="v69");
  need(allocation.callee==="typed_descriptor"&&allocation.args.join(",")==="v59,v65,v67,v64,v68,v61","full descriptor inputs unchanged");
  output.push({target:target.toString(),requires:0,target_forwarded_unchanged:true});
 }
 const components=[];
 for(const source of [7n,8n]){
  const w=calc("width",{cx_source_dtype:source},"cx_component_width"),d=calc("dtype",{cx_source_dtype:source},"cx_component_dtype");
  need(w===(source===7n?4n:8n)&&d===(source===7n?0n:4n),"real/imag component width and dtype");
  components.push({source:source.toString(),component_width:w.toString(),component_dtype:d.toString()});
 }
 const truths=[];
 for(const r of [0n,1n])for(const i of [0n,1n]){
  const actual=calc("truth",{tr_real_result:r,tr_imag_result:i},"tr_truth");
  need(actual===(r!==0n||i!==0n?1n:0n),"boolean OR");
  truths.push([r.toString(),i.toString(),actual.toString()]);
 }
 const oldTail=specs[1].before.whole_utf8.slice(specs[1].before.whole_utf8.indexOf("  cx_eight:u64 = const()"));
 const newTail=specs[1].after.whole_utf8.slice(specs[1].after.whole_utf8.indexOf("  cx_eight:u64 = const()"));
 need(oldTail===newTail,"complete load/conversion/output tail identical");
 const bodyOf=(raw,name)=>{const p=raw.indexOf("block "+name+"(");need(p>=0,"block exists");const n=raw.indexOf("\nblock ",p+1);return raw.slice(p,n<0?raw.lastIndexOf("\nend"):n);};
 const unchanged=["b0","b1","b2","b3","b4","b5","b6","b7","b9","b11","b12","b16","b17","b18","b19","b21","cast_select","cast_source","cast_word","cast_half_complex","cast_real","cast_destination","cast_pair","cast_scalar","cast_truth","cast_store"];
 for(const b of unchanged)need(bodyOf(specs[1].before.whole_utf8,b)===bodyOf(specs[1].after.whole_utf8,b),"unchanged block "+b);
 const serializedSlices=JSON.stringify(S,(_,v)=>typeof v==="bigint"?v.toString():v);
 return {schema:"r47.tracked-complex-integer.static-scalar-review.v1",status:"PASS_FINITE_SCALAR_ADMISSION_AND_WHOLE_SPAN_REVIEW",
  public_count:count,public_before_selected:beforeSelected,public_after_selected:afterSelected,new_admissions:changed,unchanged_dtype13_rows:unchanged13,
  half_internal_count:halfRows.length,half_internal_selected:halfRows.filter(x=>x[5]).length,checks,output,components,truths,
  full_unchanged_tail:pin(oldTail),unchanged_blocks:unchanged,slices:JSON.parse(serializedSlices),
  tables:{new_admissions:additions,public_all:allRows,half_internal:halfRows},
  table_pins:{public_all:pin(JSON.stringify(allRows)+"\n"),half_internal:pin(JSON.stringify(halfRows)+"\n")},
  scope:{host_processes:false,raw_memory_fixture:false,graph_validator_executed:false,address_helper_executed:false,typed_load_store_executed:false,integer_conversion_executed:false,whole_function_executed:false,native:false},
  qualifications:{SOURCE:null,cold:null,native:null,Owner:null}};
}