function reviewPlanRoot(X,H){
 const cp=x=>JSON.parse(JSON.stringify(x)),sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x,eq=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b)),pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});let checks=0;const need=(x,m)=>{if(!x)throw Error(m);checks++;};
 const A=X.oldPlan.value,B=X.plan.value,S=X.source.value,O=X.oldSource.value;
 for(const r of [X.oldPlan,X.plan])need(eq(H.identity(r.raw),pin(r.pin)),"whole reassembled plan");
 const names=[15,19,27,61].map(n=>"main_callforward_3908_v1_"+n),moves=[["native_elu_fma64",15],["f64tanh3136_previous_avx512_word",19],["f64tanh3136_avx2_q0",27],["f64tanh3136_avx2_q1",27],["f64tanh3136_avx2_q2",27],["f64tanh3136_avx2_q3",27]].map(([name,n])=>({name,from_unit:"main_callforward_3908_v1_"+n,to_unit:"main_callforward_3908_v1_61"})),mm=new Map(moves.map(m=>[m.name,m]));
 const allowed=["source_interface","canonical_component","complete_counts","qualification_calls","placements","unit_roster","complete_provider_ABIs","original_physical_unit_order","old_function_moves","complete_function_moves","pure_math_group_revision"];
 const unchanged=[];for(const k of new Set([...Object.keys(A),...Object.keys(B)]))if(!allowed.includes(k)){need(eq(A[k],B[k]),"unchanged plan field "+k);unchanged.push(k);}
 for(const k of ["complete_source_identity","source","limits","qualification"])need(eq(S[k],O[k]),"unchanged SOURCE "+k);
 const order=A.original_physical_unit_order.filter(n=>n!==names[3]);order.splice(order.indexOf("main_callforward_3908_v1_16")+1,0,names[3]);
 need(eq(order,B.original_physical_unit_order)&&eq(order,B.unit_roster.map(r=>r.name))&&eq(order,S.complete_units.map(r=>r.name)),"sole module move61 after16");
 need(eq(B.pure_math_group_revision,S.pure_math_group_revision)&&eq(B.pure_math_group_revision.complete_module_order,order),"same complete relocation revision");
 need(eq(B.source_interface,S.source_interface)&&eq(B.canonical_component,S.canonical_component)&&eq(B.source,S.complete_source_identity),"whole SOURCE bindings");
 const placements=cp(A.placements);for(const m of moves){need(placements[m.name]===m.from_unit,"old function home");placements[m.name]=m.to_unit;}need(eq(placements,B.placements),"only six placements change");
 need(B.old_function_moves===7&&B.complete_function_moves.length===7&&eq(B.complete_function_moves.slice(0,1),A.complete_function_moves),"old one move retained");
 for(const m of moves){const r=B.complete_function_moves.find(x=>x.name===m.name);need(r&&r.from_unit===m.from_unit&&r.to_unit===m.to_unit,"exact new move");}
 const oldRows=new Map(A.unit_roster.map(r=>[r.name,r])),src=new Map(S.complete_units.map(r=>[r.name,r])),p=new Map(B.complete_provider_ABIs.map(r=>[r.name,r])),op=new Map(A.complete_provider_ABIs.map(r=>[r.name,r])),pos=new Map(order.map((n,i)=>[n,i]));
 need(oldRows.size===64&&B.unit_roster.length===64&&src.size===64&&p.size===4016&&op.size===4016&&B.complete_provider_ABIs.length===4016,"all full populations unique");
 let unchangedRows=0,imports=0;const totals={definitions:0,all_calls:0,external_calls:0},rows=[];
 for(const r of B.unit_roster){
  need(eq(r.source,src.get(r.name)),"complete unit source binding");
  if(!names.includes(r.name)){need(eq(r,oldRows.get(r.name)),"whole unchanged unit row "+r.name);unchangedRows++;}
  else{
   const f=X.files.find(x=>x.pin.path===r.source.path);need(f&&eq(H.identity(f.raw),pin(r.source)),"actual physical changed unit");
   const hs=[...f.raw.matchAll(/^fn ([^(\s]+)\([^\n]*\n/gm)],im=hs.filter(h=>h[0].trimEnd().endsWith("external()")),df=hs.filter(h=>!h[0].trimEnd().endsWith("external()")),ex=/^exports\((.*)\)$/m.exec(f.raw);
   need(eq(df.map(h=>h[1]),r.definition_order)&&eq(im.map(h=>h[1]),r.imports.map(x=>x.name))&&ex&&eq(ex[1]?ex[1].split(","):[],r.exports),"actual full definition/import/export orders");
   const rr=X.four.units.find(x=>x.which==="new"&&x.unit===Number(r.name.slice(-2)));need(rr&&eq(pin(rr.pin),pin(r.source)),"independent four-unit body proof binding");
   for(const k of ["definitions","signatures","blocks","instructions","all_calls","external_calls"])need(r.metrics[k]===rr[k],"actual complete metric "+r.name+"/"+k);
   need(r.metrics.signatures<=256&&r.metrics.blocks<=2560&&r.metrics.instructions<=8192,"original per-unit limits");
   for(let j=0;j<hs.length;j++)if(!hs[j][0].trimEnd().endsWith("external()"))need((f.raw.slice(hs[j].index,j+1<hs.length?hs[j+1].index:f.raw.length).match(/^block /gm)||[]).length<=256,"original per-function block limit");
  }
  for(const x of r.imports){const q=p.get(x.name);need(q&&pos.get(q.unit)<pos.get(r.name)&&eq(q.ABI,x.ABI),"actual earlier ABI provider");imports++;}
  for(const k of Object.keys(totals))totals[k]+=r.metrics[k];
  rows.push({name:r.name,source:r.source,whole_row_unchanged:!names.includes(r.name),definitions:r.metrics.definitions,imports:r.imports.length,all_calls:r.metrics.all_calls,external_calls:r.metrics.external_calls});
 }
 need(unchangedRows===60&&totals.definitions===4033&&totals.all_calls===45255&&totals.external_calls===31700,"all64 whole metric totals");
 const providerMoves=[];for(const q of B.complete_provider_ABIs){const o=op.get(q.name);need(!!o,"old exported provider");const e=cp(o);if(mm.has(q.name)){need(e.unit===mm.get(q.name).from_unit,"old exported move home");e.unit=mm.get(q.name).to_unit;providerMoves.push({before:o,after:q});}need(eq(e,q),"whole exported ABI unchanged");}
 need(providerMoves.length===6&&eq(B.complete_provider_ABIs.map(p=>p.name),B.unit_roster.flatMap(r=>r.exports)),"all4016 exported providers follow actual units");
 const back=cp(B),by=new Map(back.unit_roster.map(r=>[r.name,r]));for(const n of names)by.set(n,cp(oldRows.get(n)));back.unit_roster=A.unit_roster.map(r=>by.get(r.name));back.original_physical_unit_order=cp(A.original_physical_unit_order);const bp=new Map(back.complete_provider_ABIs.map(r=>[r.name,r]));for(const m of moves){back.placements[m.name]=m.from_unit;bp.get(m.name).unit=m.from_unit;}back.complete_provider_ABIs=A.complete_provider_ABIs.map(r=>bp.get(r.name));
 for(const k of ["source_interface","canonical_component","complete_counts","qualification_calls","old_function_moves","complete_function_moves"])back[k]=cp(A[k]);delete back.pure_math_group_revision;
 need(JSON.stringify(back,null,2)+"\n"===X.oldPlan.raw,"complete exact prior plan byte inverse");
 need(X.four.full_body_count===430&&X.four.totals.old.calls===5873&&X.four.totals.new.calls===5873,"bound all-four-unit function/call identity");
 return{schema:"heptatorch.pure-math-canonical-root-plan-review.v1",status:"PASS_FINITE_PLAN_ORDER_AND_PHYSICAL_UNIT_BINDINGS",checks,old_plan:X.oldPlan.pin,new_plan:X.plan.pin,whole_unchanged_fields:unchanged,complete_unit_rows:rows,whole_unchanged_plan_rows:unchangedRows,complete_import_provider_checks:imports,complete_exported_ABIs:4016,complete_provider_moves:providerMoves,complete_metrics:totals,complete_old_plan_byte_inverse:true,actual_CPython:false,actual_compiler:false,actual_native:false,source_flag_clarification_pending:true};
}
function reviewFinalCanonicalSource(X,H){
 const r=reviewPlanRoot(X,H),cp=x=>JSON.parse(JSON.stringify(x)),sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x,enc=x=>JSON.stringify(sort(x),null,2)+"\n",eq=(a,b)=>enc(a)===enc(b),p=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});let extra=0;const need=(v,m)=>{if(!v)throw Error(m);extra++;};
 for(const x of [X.initialSource,X.source,X.initialChecker,X.checker])need(eq(H.identity(x.raw),p(x.pin)),"whole final source/checker identity");
 let next=cp(X.initialSource.value);const ops=X.clarification.value.complete_JSON_operations;
 need(ops.length===4,"exact four metadata operations");
 for(const op of ops){let node=next;for(const k of op.path.slice(0,-1))node=node[k];const k=op.path.at(-1);need((k in node)===op.before_present&&(!op.before_present||eq(node[k],op.before)),"exact old metadata value");node[k]=cp(op.after);}
 need(enc(next)===X.source.raw,"complete metadata forward bytes");
 let back=cp(X.source.value);for(const op of ops.slice().reverse()){let node=back;for(const k of op.path.slice(0,-1))node=node[k];const k=op.path.at(-1);need(eq(node[k],op.after),"exact new metadata value");if(op.before_present)node[k]=cp(op.before);else delete node[k];}need(enc(back)===X.initialSource.raw,"complete metadata inverse bytes");
 const before=X.initialChecker.raw.match(/^CONTRACT = .*\n/m),after=X.checker.raw.match(/^CONTRACT = .*\n/m);need(before&&after&&X.initialChecker.raw.replace(before[0],after[0])===X.checker.raw,"only whole source binding changed in checker");
 const decl=JSON.parse(after[0].slice("CONTRACT = ".length));need(decl.bytes===X.source.pin.bytes&&decl.sha256===X.source.pin.sha256,"final exact checker source identity");
 const s=X.source.value,f=s.source_composition.FMA_relocation_provenance,m=X.authored.value.moves.find(m=>m.name==="native_elu_fma64");
 need(s.scope.optional_FMA_relocation_applied===true&&s.source_composition.optional_FMA_relocation_applied===true&&s.scope.historical_single_FMA15_to27_relocation_applied===false,"actual grouped move and separate unadopted historical move");
 need(f.name===m.name&&f.from_unit===m.from_unit&&f.to_unit===m.to_unit&&eq(f.whole_body,m.identity)&&f.historical_single_FMA15_to27_applied===false,"FMA provenance is exact whole authored move");
 need(eq(s.joint_revision,X.oldSource.value.joint_revision),"entire historical joint revision unchanged");
 need(X.files.length===19&&X.roster.value.files.length===19,"complete19 production roster");
 for(const f of X.files){const row=X.roster.value.files.find(p=>p.path===f.pin.path);need(row&&eq(H.identity(f.raw),row.after)&&eq(p(f.pin),row.after),"every exact physical new production file");}
 r.checks+=extra;r.final_source=X.source.pin;r.final_checker=X.checker.pin;r.metadata_clarification=X.clarification.pin;r.complete_metadata_forward_inverse=true;r.historical_joint_revision_unchanged=true;r.source_flag_clarification_pending=false;r.required_authored_dependency=X.authored.pin;r.required_authored_dependency_published=X.dependencyPublication;r.status="PASS_FINITE_COMPLETE_CANONICAL_SOURCE_METADATA_AND_PLAN";
 return r;
}