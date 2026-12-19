function reviewSaved6Prefix(input,U){
 const checks=[];function need(x,n,detail=null){checks.push({name:n,pass:!!x,detail});if(!x)throw Error(n);}
 function canonical(x){if(Array.isArray(x))return x.map(canonical);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));return x;}
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 for(const [key,pin]of [["complete_original_diagnostic_raw",{bytes:890502,sha256:"13c59ffe81f3ab17907328aed4b757c250f58771f803ba9c5535a2e45ee56d1b"}],["complete_original_fixture_raw",{bytes:524490,sha256:"4d80154f146cefa5c10c509e21b57d267780e2aaabaaae3cda4422b08e23b580"}]])need(eq(U.identity(input[key]),pin),"complete fixed "+key);
 const d=JSON.parse(input.complete_original_diagnostic_raw),f=JSON.parse(input.complete_original_fixture_raw);
 need(f.cases.length===22&&d.complete_negative_events.length===29,"all22 and29 retained");
 need(eq(d.complete_offending_cases.map(x=>x.index),[13,21]),"exact actual two cases");
 const S=input.complete_original_source_files,H=input.complete_historical_scheduler_bodies,C=input.complete_original_ordinary57_packet.complete_current_support_functions;
 for(const[n,x]of Object.entries(S))need(eq(U.identity(x.content),x.identity),"whole source "+n);
 for(const[n,x]of Object.entries(H))need(eq(U.identity(x.complete_body),x.identity),"historical whole body "+n);
 for(const[n,x]of Object.entries(C))need(eq(U.identity(x.body),{bytes:x.bytes,sha256:x.sha256}),"current ordinary whole body "+n);
 function b(n,k){let s=C[n]?.body??H[n]?.complete_body;let p=s.indexOf("\nblock "+k+"(");need(p>=0,"block "+n+"."+k);let end=s.indexOf("\nblock ",p+1);return s.slice(p,end<0?s.lastIndexOf("\nend\n"):end);}
 const ex=C.ranknf32dag_execute.body;
 need(ex.split('"function":"ranknf32dag_check"').length===2&&b("ranknf32dag_execute","saved_gate").includes("call(saved_gate_s,saved_gate_root)"),"Saved upfront root only");
 need(b("ranknf32dag_execute","run").includes(" failed(run_s)")&&!/partial_clear|hold_release|finish_command/.test(b("ranknf32dag_execute","failed")),"failed run bypasses complete success cleanup");
 need(b("ranknf32dag_apply","start").includes('"function":"ranknf32dag_check"')&&b("ranknf32dag_apply","start").includes(" zero()"),"node Saved before any leaf or VJP action");
 need(b("ranknf32dag_run","apply").includes(" zero()")&&b("ranknf32dag_run","consume").includes('"function":"ranknf64partial_edges"'),"failed node does not decrement parent edges");
 need(b("ranknf32dag_leaf","commit").includes('"function":"ranknmmad3128_accumulate"'),"ready leaf updates trial through original accumulate");
 need(b("ranknf64partial_clear","clear").includes('{"value":400}')&&b("ranknf64partial_clear","clear").includes("compare.eq(v12,v13)")&&b("ranknf64partial_clear","clear").includes("compare.le(v17,v18)"),"cleanup only unbound temporary gradient roots");
 need(H.partial_push.complete_body.includes('{"value":9223372036854775808}')&&H.history_key_less.complete_body.includes("compare.lt(v10,v11)")&&H.partial_pop.complete_body.includes('"function":"history_key_less"'),"historical heap gives ready leaves high priority");
 need(S["torch_case.py"].content.includes("native atomicity contract")&&S["cases.py"].content.includes("refused-backward-zero-gradient:"),"old profile requires atomic refusal and all gradients null");
 const ag=S["official:torch/csrc/autograd/functions/accumulate_grad.cpp"].content,sv=S["official:torch/csrc/autograd/saved_variable.cpp"].content,en=S["official:torch/csrc/autograd/engine.cpp"].content;
 need(ag.includes("Node(/*sequence_nr=*/UINT64_MAX)")&&ag.includes("variable_grad = std::move(grad_update);"),"fixed Torch leaf priority and immediate binding update");
 need(sv.includes("saved_version_ != current_version")&&sv.includes("TORCH_CHECK(false, std::move(message).str())"),"fixed Torch node-local Saved refusal");
 need(en.includes("!local_graph_task->has_error_.load()")&&en.includes("graph_task->set_exception(std::current_exception(), fn);"),"fixed Torch propagates error and stops subsequent work");
 let maxBits=0,math=[];
 function N(n,e){if(n===0n)return{n:0n,e:0};while((n&1n)===0n){n>>=1n;e++;}return{n,e};}
 const B=n=>(n<0n?-n:n).toString(2).length;
 function E(x){let n=x.n===0n?0:B(x.n);maxBits=Math.max(maxBits,n);if(n>24||x.n!==0n&&(n-1+x.e< -126||n-1+x.e>127))throw Error("fixture arithmetic not exact normal F32");return x;}
 const R=x=>({numerator:x.n.toString(),power2:x.e,significand_bits:x.n===0n?0:B(x.n)});
 function A(a,b,label){let e=Math.min(a.e,b.e),o=E(N((a.n<<BigInt(a.e-e))+(b.n<<BigInt(b.e-e)),e));math.push({op:"add",label,a:R(a),b:R(b),out:R(o)});return o;}
 function M(a,b,label){let o=E(N(a.n*b.n,a.e+b.e));math.push({op:"mul",label,a:R(a),b:R(b),out:R(o)});return o;}
 function W(x){if(x.n===0n)return 0;let n=x.n<0n?-x.n:x.n,z=B(n),k=z-1+x.e;E(x);return Number((x.n<0n?0x80000000n:0n)|(BigInt(k+127)<<23n)|((n<<BigInt(24-z))&0x7fffffn));}
 const hex=a=>a.map(x=>[0,8,16,24].map(k=>((W(x)>>>k)&255).toString(16).padStart(2,"0")).join("")).join("");
 function num(x){let b=new ArrayBuffer(4),v=new DataView(b);v.setUint32(0,W(x),true);return v.getFloat32(0,true);}

 function read(t,label){need(t.dtype===0&&t.offset===0&&t.shape.slice(0,-2).every(v=>v===1),"matrix domain "+label);let a=[];
  for(let i=0;i<t.physical_hex.length;i+=8){let w=parseInt(t.physical_hex.slice(i,i+8).match(/../g).reverse().join(""),16),e=(w>>>23)&255,m=w&0x7fffff;need(e>0&&e<255||w===0,"finite normal or zero input "+label+":"+i);a.push(E(N(BigInt(e?m+0x800000:m)*(w>>>31?-1n:1n),e?e-150:-149)));}
  need(eq(a.map(num),t.logical_values),"complete physical/logical inputs "+label);return{r:t.shape.at(-2),c:t.shape.at(-1),a};}
 function T(x){let a=[];for(let j=0;j<x.c;j++)for(let i=0;i<x.r;i++)a.push(x.a[i*x.c+j]);return{r:x.c,c:x.r,a};}
 function mm(a,b,label){need(a.c===b.r,"dimensions "+label);let out=[];for(let i=0;i<a.r;i++)for(let j=0;j<b.c;j++){let s=N(0n,0);for(let k=0;k<a.c;k++)s=A(s,M(a.a[i*a.c+k],b.a[k*b.c+j],label+":"+i+","+j+","+k),label+":"+i+","+j);out.push(s);}return{r:a.r,c:b.c,a:out};}
 function plus(a,b,label){need(a.r===b.r&&a.c===b.c,"sum dimensions "+label);return{r:a.r,c:a.c,a:a.a.map((x,i)=>A(x,b.a[i],label+":"+i))};}
 const D=x=>({rows:x.r,cols:x.c,values:x.a.map(num),logical_hex:hex(x.a),exact_dyadics:x.a.map(R)});
 const results=[];
 for(const index of[13,21]){math=[];const original=f.cases[index],r=original.recipe,ref=original.reference,actual=d.complete_offending_cases.find(x=>x.index===index);
  need(eq(actual.complete_original_fixture,original),"complete actual/original fixture "+index);
  need(r.no_gradient_committed_on_refusal===true&&r.backward_expected_error===6&&eq(r.pre_backward_mutation,{input:"a",public_opcode:201,no_grad:1,value:0.25}),"explicit old atomic contract "+index);
  let values={},nodes={},order={},ord=0;for(const[n,x]of Object.entries(r.inputs)){values[n]=read(x,index+":"+n);nodes[n]={kind:"leaf",parents:[]};order[n]=++ord;}
  for(const o of r.operations){need(o.kind==="matmul","original matmul "+o.name);values[o.name]=mm(values[o.a],values[o.b],index+":forward:"+o.name);nodes[o.name]={kind:"matmul",parents:[o.a,o.b]};order[o.name]=++ord;need(hex(values[o.name].a)===ref.forward[o.name].logical_hex,"independent forward bits "+index+":"+o.name);}
  let root=r.operations.at(-1).name,seed=read(r.seed,index+":seed"),pending=Object.fromEntries(Object.keys(nodes).map(n=>[n,0]));
  for(const n of Object.values(nodes))for(const p of n.parents)pending[p]++;
  const initial={...pending},g={[root]:seed},q=[root],committed={},trace=[];let stopped=null;
  while(q.length){q.sort((a,b)=>(nodes[b].kind==="leaf")-(nodes[a].kind==="leaf")||order[b]-order[a]);let queue=[...q],n=q.shift(),node=nodes[n],grad=g[n],row={node:n,queue_before:queue,pending_before:{...pending},incoming:D(grad)};need(pending[n]===0&&!!grad,"ready contributions complete "+index+":"+n);
   if(n==="m"){row.action="Saved(a) fails6 before VJP";trace.push(row);stopped=6;break;}
   if(node.kind==="leaf"){committed[n]=grad;row.action="predicted trial leaf accumulation";}
   else{let[l,rr]=node.parents,pairs=[[l,mm(grad,T(values[rr]),index+":VJP:"+n+":left")],[rr,mm(T(values[l]),grad,index+":VJP:"+n+":right")]];row.action="complete VJP and per-edge decrements";row.contributions=pairs.map(([name,v])=>({name,...D(v)}));for(const[name,v]of pairs)g[name]=g[name]?plus(g[name],v,index+":deposit:"+name):v;}
   delete g[n];for(const p of node.parents){pending[p]--;need(pending[p]>=0,"pending edge nonnegative "+index+":"+p);if(pending[p]===0)q.push(p);}row.pending_after={...pending};row.queue_after=[...q];trace.push(row);
  }
  need(stopped===6&&eq(Object.keys(committed),["c"]),"only c reached before first stale node "+index);
  const event=d.complete_negative_events.find(x=>x.case_index===index&&x.label==="backward-first-retained"),rows=event.complete_before_after_leaf_rows;
  need(eq(rows.map(x=>x.name),["a","b","c"])&&!event.recomputed_all_after_gradients_none,"complete actual three leaves "+index);
  for(const row of rows){need(row.complete_before===null,"actual before null "+index+":"+row.name);if(row.name!=="c")need(row.complete_after===null,"actual unvisited remains null "+index+":"+row.name);
   else{let a=row.complete_after;need(hex(committed.c.a)===a.logical_bytes_hex&&a.storage_bytes_hex===a.logical_bytes_hex&&a.logical_bytes_hex===ref.leaf_gradients.c.logical_hex,"exact BigInt c equals actual and original reference "+index);
    need(a.version===0&&a.dtype==="torch.float32"&&a.storage_offset_bytes===0&&a.storage_offset_elements===0&&a.storage_bytes===16&&a.logical_bytes===16&&eq(a.shape,[1,1,1,2,2])&&eq(a.strides,[4,4,4,2,1])&&a.requires_grad===false&&a.is_leaf===true&&a.is_view===false,"actual c full values/layout/version "+index);}}
  results.push({index,name:r.name,forward:Object.fromEntries(r.operations.map(o=>[o.name,D(values[o.name])])),initial_pending:initial,predicted_order:trace.map(x=>x.node),complete_abstract_prefix_trace:trace,expected_c:D(committed.c),complete_actual_event:event,complete_exact_arithmetic:math,discarded_native_trial_observed:false});
 }

 const expected=d.complete_negative_events.map(e=>{const selected=[13,21].includes(e.case_index)&&e.label==="backward-first-retained";need(selected===!e.recomputed_all_after_gradients_none,"exact changed policy "+e.case_index+":"+e.event_ordinal);return{case_index:e.case_index,label:e.label,event_ordinal:e.event_ordinal,policy:selected?"audited-Saved6-prefix-leaf-commit":"original-whole-Owner-atomic-refusal",complete_original_actual_event:e,independent_c:selected?results.find(x=>x.index===e.case_index).expected_c:null};});
 const contract={schema:"heptatorch.saved6_prefix_commit.full22_refusal_contract.v1",original_fixture_identity:input.fixture_identity,original_diagnostic_identity:input.diagnostic_identity,original_profile_status:"FAIL_PRESERVED",new_profile_status:"PENDING_IMPLEMENTATION_AND_EXECUTION",all22_original_cases_retained:true,complete_original_fourteen_fields:d.all_original_fourteen_fields_in_order,complete_expected_negative_events:expected,selected_cases:[13,21],selected_public_opcode:57,selected_retain:1,selected_error:6,original27_negatives_and_capacity_retry_atomic:true,physical_identifiers_process_local:true,required_commit_conditions:["explicit failure origin in node Saved check before that VJP","all prior successful node/leaf updates preserved","all pending private-gradient slots cleared","work Hold retired and original floor finished","full resource/reference and stale-tolerant structural audit","Owner admits exact error6 only with successful cleanup witness"],existing_retained_freed7_branch_preserved:true,original_profile_predicate_not_deleted:true,native_or_Torch_execution:false};
 return{schema:"heptatorch.saved6_prefix_commit.source_math_review.v1",status:"PASS_ACTUAL_DATA_AND_SOURCE_MATH_ONLY",checks,check_count:checks.length,max_exact_F32_significand_bits:maxBits,cases:results,complete_new_contract:contract,complete_source_identity_by_name:Object.fromEntries(Object.entries(S).map(([n,r])=>[n,r.identity])),heap_current_body_binding_pending:true,full_six_original_reports_received:false,discarded_native_trial_observed:false,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,runtime_qualified:false};
}