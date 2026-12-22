"use strict";
function createR8PermuteSourceCascade(U,T) {
 const enc=x=>JSON.stringify(x,null,2)+"\n",cp=x=>JSON.parse(JSON.stringify(x));
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function run(I,readWhole,captureRaw) {
  const checks=[],need=(v,m)=>{if(!v)throw Error("R8 permute finite SOURCE cascade: "+m);checks.push(m);};
  need(I.schema==="heptatorch.r8-permute.finite-source-cascade-input.v1"&&I.base_source_snapshot==="5ed9b67544dba89ad9e84d7308ac5750a7c52e80"&&I.no_full_graph_rerun===true&&I.logical_source_GET===false&&I.logical_plan_GET===false,"fixed real R8 finite-only SOURCE");
  const reads=[],captures=[],B={};
  function read(p,role){const raw=readWhole(p);need(typeof raw==="string"&&same(U.identity(raw),p),"whole physical input "+role);reads.push({role,pin:p});return raw;}
  function capture(role,value){const raw=typeof value==="string"?value:enc(value),p=U.identity(raw);captureRaw(role,raw);captures.push({role,...p});return p;}
  for(const row of I.records){
   need(typeof row.role==="string"&&!Object.hasOwn(B,row.role),"unique whole role "+row.role);let raw;
   if(row.storage==="physical")raw=read(row.pin,row.role);
   else {
    need(row.storage==="parts"&&["old_plan","composition"].includes(row.role),"declared logical input "+row.role);
    const m=JSON.parse(read(row.manifest,row.role+"/manifest"));need(m.encoding==="UTF-8"&&m.logical_aggregate_GET_permitted===false&&m.logical_aggregate_blob_created===false&&same(m.whole,row.pin),"complete physical manifest "+row.role);
    let offset=0;const parts=[];for(const p of m.complete_ordered_parts){const part=read(p,row.role+"/part-"+p.ordinal);need(p.ordinal===parts.length&&p.start===offset&&p.end_exclusive===offset+U.identity(part).bytes&&p.bytes<=675000,"physical part order "+row.role+"/"+p.ordinal);parts.push(part);offset=p.end_exclusive;}
    raw=parts.join("");need(same(U.identity(raw),row.pin),"complete reconstructed logical input "+row.role);
   } B[row.role]={pin:row.pin,raw};
  }
  need(Object.keys(B).length===26,"all26 fixed inputs");
  const pg={},old={};for(const [role,p]of Object.entries(I.programs))pg[role]=read(p,"program/"+role);
  for(const [role,p]of Object.entries(I.original_programs))old[role]=read(p,"original-program/"+role);
  const rebase=JSON.parse(read(I.program_rebase_inverse,"program-rebase-inverse"));
  for(const role of ["metadata","consumer","helpers"]){const e=rebase[role];need(same(e.before,I.original_programs[role])&&same(e.after,I.programs[role]),"exact program pair "+role);let raw=old[role];
   for(const p of e.complete_edits){need(raw.slice(p.offset,p.offset+p.before.length)===p.before,"program forward coordinate "+role);raw=raw.slice(0,p.offset)+p.after+raw.slice(p.offset+p.before.length);}need(raw===pg[role],"whole forward program "+role);
   for(const p of e.complete_edits.slice().reverse()){need(raw.slice(p.offset,p.offset+p.after.length)===p.after,"program inverse coordinate "+role);raw=raw.slice(0,p.offset)+p.before+raw.slice(p.offset+p.after.length);}need(raw===old[role]&&e.whole_inverse_equal===true,"whole frozen R6 program inverse "+role);
  }
  const toolsRaw=read(I.support.tools,"strict source parser"),localT=new Function(toolsRaw+";return createStateCopySourceTools")()(U);
  need(typeof T.parse==="function"&&typeof localT.parse==="function","actual unchanged parser interface");
  const M=new Function(pg.metadata+";return createPermuteSourceMetadata")()(U,localT).run(B),C=new Function(pg.consumer+";return createPermuteSourceConsumers")()(U).run(B,M,pg.helpers);
  need(M.checks===6042&&C.checks===133&&M.checks===I.expected.metadata_checks&&C.checks===I.expected.consumer_checks,"exact finite metadata/consumer populations");
  need(eq(C.main,I.expected.main)&&eq(C.probe,I.expected.probe)&&eq(C.cumulative_inverse,{replacements:20,exact_edits:42,additions:0,moves:7}),"whole graph and cumulative inverse populations");
  need(C.files.length===19&&I.expected.production_files.length===19,"all19 production afterimages");
  for(let i=0;i<C.files.length;i++){const f=C.files[i],e=I.expected.production_files[i];need(f.role===e.role&&f.path===e.path&&same(U.identity(f.raw),e.after)&&same(f.pin,e.after)&&eq(f.before,e.before),"entire fixed production before/after "+f.path);
   need(read(e.after,"actual-afterimage/"+f.path)===f.raw,"whole actual production equals replay "+f.path);capture("production/"+f.path,f.raw);}
  need(same(C.source,I.expected.source)&&same(C.checker,I.expected.checker)&&same(C.lineage,I.expected.lineage)&&same(M.plan.pin,I.expected.logical_plan),"exact SOURCE/checker/lineage/plan identities");
  const S0=JSON.parse(B.source.raw),S=JSON.parse(C.files.find(f=>f.role==="source").raw),R=JSON.parse(B.composition.raw);
  need(eq(S.source,{bytes:R.source.bytes,sha256:R.source.sha256})&&same(S.complete_source_identity,R.source)&&eq(S.qualification,S0.qualification)&&S.native_execution_enabled===false&&S.native_image===null,"derived SOURCE without qualification transfer");
  need(eq(S.limits,S0.limits)&&eq(S.packing_strategy.hard_limits,S0.packing_strategy.hard_limits)&&eq(S.packing_strategy.complete_function_moves,S0.packing_strategy.complete_function_moves),"all original limits and seven complete moves");
  for(const k of ["parameter_reply_revision","view_audit_scratch_revision","pure_math_group_revision","forward_parameter_revision"])need(eq(S[k],S0[k]),"whole unchanged ancestor revision "+k);
  const oldUnits=Object.fromEntries(S0.complete_units.map(p=>[p.name,p])),newUnits=Object.fromEntries(S.complete_units.map(p=>[p.name,p]));
  const changed=["main_callforward_3908_v1_41","main_callforward_3908_v1_54","main_callforward_3908_v1_55"],V=JSON.parse(B.unit_inverse.raw),A=JSON.parse(B.authored.raw),unitProof=[];
  need(V.length===64&&S.complete_units.length===64&&V.filter(v=>v.whole_unchanged).length===61,"all64 unit inverse and61 preserved units");
  for(const v of V){need(same(v.before,oldUnits[v.name])&&same(v.after,newUnits[v.name])&&v.complete_inverse_equal===true,"whole graph inverse pins "+v.name);
   if(!changed.includes(v.name)){need(v.whole_unchanged===true&&same(v.before,v.after),"whole unchanged R8 unit "+v.name);continue;}
   const before=B["parent_unit:"+v.name].raw,after=B["unit:"+v.name].raw,p=localT.parse(after,true),bodies=Object.fromEntries(p.rows.filter(r=>!r.external).map(r=>[r.name,after.slice(r.offset,r.end)]));
   for(const a of A.complete_replacements)if(a.placement.blob_sha===oldUnits[v.name].blob_sha){need(bodies[a.name]===a.complete_after,"whole actual after body "+a.name);bodies[a.name]=a.complete_before;}
   const restored=v.old_complete_envelope+v.original_definition_order.map(n=>bodies[n]).join("");need(restored===before&&same(U.identity(restored),v.before),"entire actual R8 unit inverse "+v.name);
   unitProof.push({name:v.name,before:U.identity(before),after:U.identity(after),complete_inverse_equal:true});
  }
  need(same(oldUnits.main_callforward_3908_v1_53,newUnits.main_callforward_3908_v1_53),"whole R8 audit unit53 retained");
  const before54=B["parent_unit:main_callforward_3908_v1_54"].raw,after54=B["unit:main_callforward_3908_v1_54"].raw;
  const leafOld=localT.parse(before54,true).rows.find(r=>r.name==="leaf_requires_grad"),leafNew=localT.parse(after54,true).rows.find(r=>r.name==="leaf_requires_grad");
  need(before54.slice(leafOld.offset,leafOld.end)===after54.slice(leafNew.offset,leafNew.end),"whole R7 Parameter body retained");
  const ranges=M.metadata.componentRevision.complete_current_and_scalar_before_ranges,shift=ranges.find(r=>r.name==="sd_permute_tensor");
  need(ranges.length===6&&ranges.filter(r=>!eq(r.current_source_range,r.scalar_source_range)).length===1&&eq(shift.current_source_range,[176557,182831])&&eq(shift.scalar_source_range,[176467,182741]),"all six current/scalar ranges and actual90-byte Parameter shift");
  const pp=C.files.filter(f=>f.role.startsWith("plan_part_")),joined=pp.map(f=>f.raw).join("");need(pp.length===7&&joined===M.plan.raw&&same(U.identity(joined),C.complete_plan),"entire actual seven-part plan");
  function diff(a,b,path,out,orders){
   if(eq(a,b))return;const aa=Array.isArray(a),bb=Array.isArray(b),ao=a!==null&&typeof a==="object",bo=b!==null&&typeof b==="object";
   if(aa&&bb&&a.length===b.length){for(let i=0;i<a.length;i++)diff(a[i],b[i],path.concat(i),out,orders);return;}
   if(ao&&bo&&!aa&&!bb){const ka=Object.keys(a),kb=Object.keys(b);if(!eq(ka,kb))orders.push({path,before:ka,after:kb});for(const k of [...new Set([...ka,...kb])]){
    const ap=Object.hasOwn(a,k),bp=Object.hasOwn(b,k);if(!ap||!bp)out.push({path:path.concat(k),before_present:ap,after_present:bp,...(ap?{before:a[k]}:{}),...(bp?{after:b[k]}:{})});else diff(a[k],b[k],path.concat(k),out,orders);
   }return;}out.push({path,before_present:true,after_present:true,before:a,after:b});
  }
  function apply(value,patches,orders,forward){
   let result=cp(value);for(const p of forward?patches:patches.slice().reverse()){let parent=result;for(const k of p.path.slice(0,-1))parent=parent[k];const key=p.path[p.path.length-1],from=forward?"before":"after",to=forward?"after":"before";
    const present=p.path.length?Object.hasOwn(parent,key):true,old=p.path.length?parent[key]:result;
    need(present===p[from+"_present"]&&(!present||eq(old,p[from])),"exact JSON "+(forward?"forward":"inverse")+" "+JSON.stringify(p.path));
    if(!p.path.length)result=cp(p[to]);else if(p[to+"_present"])parent[key]=cp(p[to]);else delete parent[key];
   }
   for(const o of orders.slice().sort((a,b)=>b.path.length-a.path.length)){let parent=result;for(const k of o.path.slice(0,-1))parent=parent[k];const key=o.path[o.path.length-1],obj=o.path.length?parent[key]:result,keys=forward?o.after:o.before;
    need(eq(Object.keys(obj).slice().sort(),keys.slice().sort()),"entire JSON key population "+JSON.stringify(o.path));const reordered=Object.fromEntries(keys.map(k=>[k,obj[k]]));if(o.path.length)parent[key]=reordered;else result=reordered;
   }return result;
  }
  const inverses=[],jsonPairs=[["component",B.component.raw,M.component.raw],["interface",B.interface.raw,M.interface.raw],["manifest",B.manifest.raw,M.manifest.raw],["logical_plan",B.old_plan.raw,M.plan.raw],["source",B.source.raw,C.files.find(f=>f.role==="source").raw],["plan_manifest",B.old_plan_manifest.raw,C.files.find(f=>f.role==="plan_manifest").raw],["aggregate_reconstruction",B.old_aggregate_reconstruction.raw,C.files.find(f=>f.role==="aggregate_reconstruction").raw]];
  for(const [role,before,after]of jsonPairs){const a=JSON.parse(before),b=JSON.parse(after),patches=[],orders=[];need(enc(a)===before&&enc(b)===after,"complete JSON formatting "+role);diff(a,b,[],patches,orders);
   need(enc(apply(a,patches,orders,true))===after&&enc(apply(b,patches,orders,false))===before,"whole JSON forward/inverse "+role);
   inverses.push({role,before:U.identity(before),after:U.identity(after),complete_edits:patches,complete_key_orders:orders,whole_forward_equal:true,whole_inverse_equal:true});
  }
  const textInverse=[];
  for(const [role,baseName,fileRole]of [["lineage","lineage","lineage"],["checker","checker","source_checker"],["controls","lineage_controls","lineage_controls"]]){
   const before=B[baseName].raw,after=C.files.find(f=>f.role===fileRole).raw,edits=C.complete_text_edits.filter(e=>e.role===role);let value=before;
   for(const e of edits){need(value.slice(e.offset,e.offset+e.before.length)===e.before,"Python forward coordinate "+role+"/"+e.label);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}need(value===after,"whole Python forward "+role);
   for(const e of edits.slice().reverse()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"Python inverse coordinate "+role+"/"+e.label);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}need(value===before,"whole R8 Python inverse "+role);
   textInverse.push({role,before:U.identity(before),after:U.identity(after),complete_edits:edits,whole_forward_equal:true,whole_inverse_equal:true});
  }
  function functions(raw){const lines=raw.split("\n"),rows=[];let offset=0;for(let i=0;i<lines.length;i++){const line=lines[i],match=/^def ([A-Za-z_]\w*)\(/.exec(line);if(match){let end=offset+line.length+1;for(let j=i+1;j<lines.length;j++){const x=lines[j];if(x.length&&!/^\s/.test(x)&&!/^#/.test(x))break;end+=x.length+1;}rows.push({name:match[1],raw:raw.slice(offset,Math.min(end,raw.length))});}offset+=line.length+1;}need(new Set(rows.map(r=>r.name)).size===rows.length,"unique entire Python function inventory");return rows;}
  const python=[],allowed={lineage:["restore_view_audit_scratch_placement","restore_view_audit_scratch_plan","view_audit_scratch_parent_inverse","describe_component","complete_inverse","validate_inverse_proof"],checker:["validate_contract","read_source_interface","reconstruct_current_aggregate","report_dependencies","validate_complete_source_report","run"],controls:["run"]};
  for(const [role,baseName,fileRole]of [["lineage","lineage","lineage"],["checker","checker","source_checker"],["controls","lineage_controls","lineage_controls"]]){
   const before=functions(B[baseName].raw),after=functions(C.files.find(f=>f.role===fileRole).raw),rows=[];
   for(const a of before){const b=after.find(r=>r.name===a.name);need(!!b,"old Python function retained "+role+"/"+a.name);const unchanged=a.raw===b.raw;need(unchanged||allowed[role].includes(a.name),"only declared strict Python function edits "+role+"/"+a.name);
    rows.push({name:a.name,before:U.identity(a.raw),after:U.identity(b.raw),whole_unchanged:unchanged,...(!unchanged?{complete_before:a.raw,complete_after:b.raw}:{})});}
   const added=after.filter(r=>!before.some(a=>a.name===r.name));need(eq(added.map(r=>r.name),role==="lineage"?["restore_permute_placement","validate_permute_sources","restore_permute_plan","permute_parent_inverse","validate_permute_inverse"]:[]),"exact five strict added inverse functions "+role);
   python.push({role,old_functions:before.length,new_functions:after.length,whole_unchanged:rows.filter(r=>r.whole_unchanged).length,complete_original_function_correspondence:rows,complete_added_functions:added.map(r=>({name:r.name,identity:U.identity(r.raw),complete_body:r.raw}))});
  }
  const jsonPin=capture("complete-JSON-forward-inverse",inverses),textPin=capture("complete-Python-forward-inverse",textInverse),pythonPin=capture("complete-Python-function-correspondence",python),metadataPin=capture("complete-original-metadata-return",M),consumerPin=capture("complete-original-consumer-return",C);
  const result={schema:"heptatorch.r8-permute.complete-finite-source-cascade-return.v1",status:"PASS_COMPLETE_FINITE_SOURCE_CANDIDATE_ONLY",checks:checks.length,complete_checks:checks,metadata_checks:M.checks,consumer_checks:C.checks,
   complete_inputs:reads,complete_captures:captures,production_files:C.files.map(f=>({role:f.role,path:f.path,before:f.before,after:f.pin})),source:C.source,checker:C.checker,lineage:C.lineage,source_interface:C.interface,plan:C.complete_plan,plan_manifest:C.complete_plan_manifest,
   main:C.main,probe:C.probe,cumulative_inverse:C.cumulative_inverse,complete_actual_unit_inverses:unitProof,complete_current_and_scalar_ranges:ranges,
   complete_JSON_inverse:jsonPin,complete_Python_inverse:textPin,complete_Python_function_correspondence:pythonPin,complete_original_metadata_return:metadataPin,complete_original_consumer_return:consumerPin,
   all_original_R8_JSON_and_Python_bytes_restored:true,all_R7_Parameter_and_R8_audit_layers_preserved:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,complete_graph_rerun:false};
  captureRaw("complete-original-finite-return",enc(result));return result;
 }return Object.freeze({run});
}
