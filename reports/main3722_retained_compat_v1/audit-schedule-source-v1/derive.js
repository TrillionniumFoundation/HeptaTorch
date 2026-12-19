function deriveMain3722RetainedAuditSchedule(inputRaw,identity,P) {
 const checks=[];
 const need=(ok,label,details)=>{checks.push({label,pass:!!ok,...(details===undefined?{}:{details})});if(!ok)throw Error("retained audit schedule: "+label);};
 const equal=P.eq;
 need(equal(identity(inputRaw),{bytes:70178,sha256:"a08457043573512b7f569270377a83f849b9046a87903fce55f911b826ac9e0e"}),"entire fixed source input");
 const input=JSON.parse(inputRaw),name="ua2019_dtype_original_gradient_audit";
 need(input.current_publication==="c1b79e14c6f7d4e82250e6ac0016d10f116294fb","fixed published ordinary3722");
 need(equal(input.current_source,{bytes:11977298,sha256:"ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be"}),"exact current whole source identity");
 for(const [n,row]of Object.entries(input.complete_current_functions)){need(equal(identity(row.complete_body),row.identity),"complete current body "+n);P.originalFunctionChecks(n,row.complete_body);}
 const before=input.complete_current_functions[name].complete_body,donor=input.complete_donor_audit;
 need(equal(identity(before),{bytes:11491,sha256:"d80ce3a409035fc4749464e906b95f1387d790846f52200fc347d8a27c899a99"}),"main exact original audit");
 need(equal(identity(donor),{bytes:17473,sha256:"239eaf63296a34c457b4e12e185a2ae080a092c61017d549cd53d14fedfb02bf"}),"complete fixed retained donor audit");
 function section(body,first,next){
  const a=body.indexOf("block "+first+"("),b=body.indexOf("block "+next+"(",a+1);
  need(a>=0&&b>a&&body.indexOf("block "+first+"(",a+1)===-1,"unique complete block interval "+first+"/"+next);
  return body.slice(a,b);
 }
 const specifications=[
  {label:"all binding validation and stable shared census precede any scratch accumulation",before:section(before,"b31","b32"),after:section(donor,"b31","b32")},
  {label:"remove per-node scratch write during validation",before:section(before,"b47","b50"),after:section(donor,"b47","b50")},
  {label:"consume the completed counted scratch value without another graph-dependent census",before:'  v392:u64 = call(v379,v391) {"function":"ranknshared3230_audit_load"}\n',after:'  v392:u64 = call(v379,v391) {"function":"getw"}\n'}
 ];
 let candidate=before;const stages=[];
 for(const s of specifications){
  need(s.before!==s.after&&P.count(candidate,s.before)===1,"one exact edit "+s.label);
  const next=candidate.replace(s.before,s.after),row={before:s.before,after:s.after,occurrences:1,positions:[candidate.indexOf(s.before)],original:identity(candidate),derived:identity(next)};
  const replay=P.stage(candidate,row);need(replay===next,"original primitive full positive and two inverses "+s.label);
  stages.push({...row});candidate=next;
 }
 need(candidate===donor,"three complete current-source edits equal the fixed donor audit exactly");
 let inverse=candidate;
 for(const s of [...stages].reverse()){need(P.count(inverse,s.after)===1,"unique inverse text");inverse=inverse.replace(s.after,s.before);}
 need(inverse===before,"all stages return exact current original");
 const parsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 main3722_retained_audit_fragment\n"+candidate);
 need(parsed.functions===1&&parsed.order[0]===name,"one complete function only");
 const originalParsed=P.strictSource("hia-asm.v1 hepta.hia.program.v8 main3722_retained_audit_fragment\n"+before);
 need(equal(parsed.signatures[name],originalParsed.signatures[name]),"entire public ABI unchanged");
 const structure=P.originalFunctionChecks(name,candidate);
 const oldCalls=new Set(originalParsed.calls[name]),newCalls=new Set(parsed.calls[name]);
 for(const target of newCalls)need(oldCalls.has(target),"no new external or global callee "+target);
 const blockRows=[...candidate.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n/gm)],blocks={};
 for(let i=0;i<blockRows.length;i++){const m=blockRows[i],end=i+1<blockRows.length?blockRows[i+1].index:candidate.lastIndexOf("end\n");blocks[m[1]]=candidate.slice(m.index,end);}
 const edges={};for(const [label,body]of Object.entries(blocks)){
  const jumps=[...body.matchAll(/^  jump ([A-Za-z_][A-Za-z0-9_]*)\(/gm)].map(m=>m[1]);
  for(const m of body.matchAll(/^  branch \S+ ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*?\) ([A-Za-z_][A-Za-z0-9_]*)\(/gm))jumps.push(m[1],m[2]);
  edges[label]=jumps;for(const target of jumps)need(Object.hasOwn(blocks,target),"complete CFG destination "+label+" -> "+target);
 }
 const bodyWrites=Object.entries(blocks).filter(([,b])=>/\{"function":"(?:putw|ranknshared3230_audit_store)"\}/.test(b)).map(([n])=>n);
 need(equal(bodyWrites,["retained_count_write","b58"]),"only deferred accumulation and original cleanup write descriptor scratch");
 need(!candidate.includes('{"function":"ranknshared3230_audit_store"}'),"old validation-phase scratch store removed");
 need(P.count(candidate,'{"function":"ranknshared3230_audit_load"}')===1&&blocks.retained_shared_verify.includes('{"function":"ranknshared3230_audit_load"}'),"shared census occurs once at stable preflight site");
 need(blocks.b31.includes("branch retained_all_valid retained_shared_scan(")&&blocks.b31.includes(" b51("),"binding-validation refusal routes to original cleanup");
 need(blocks.retained_shared_finish.includes("branch shared_finish_valid retained_count_scan(")&&blocks.retained_shared_finish.includes(" b51("),"stable census refusal routes to original cleanup");
 need(blocks.retained_count_finish.includes("jump b51("),"completed counting routes to original final scan");
 need(blocks.b54.includes('{"function":"getw"}')&&!blocks.b54.includes('{"function":"ranknshared3230_audit_load"}'),"final scan cannot invoke graph-dependent census after scratch writes");
 const cleanStart=before.indexOf("block b58(");
 need(cleanStart>=0&&candidate.slice(candidate.indexOf("block b58("))===before.slice(cleanStart),"entire original final scratch cleanup and return tail unchanged");
 const newPre=blocks.retained_shared_verify,newWrite=blocks.retained_count_write;
 need(newPre.includes('{"value":416}')&&newWrite.includes('{"value":416}'),"identical scratch field416");
 need(blocks.b58.includes('{"value":416}')&&blocks.b58.includes('{"value":0}'),"original cleanup clears416");
 const oldBlocks=[...before.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\)\n/gm)];
 const unchanged=[];
 for(let i=0;i<oldBlocks.length;i++){
  const m=oldBlocks[i],end=i+1<oldBlocks.length?oldBlocks[i+1].index:before.lastIndexOf("end\n"),body=before.slice(m.index,end);
  if(["b31","b47","b54"].includes(m[1]))continue;
  need(blocks[m[1]]===body,"entire old block preserved "+m[1]);unchanged.push(m[1]);
 }
 for(const n of ["state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid","runtime_default_scalar_dtype_set","runtime_default_scalar_dtype_command","clone_state","gradient_direct","private_tensor","rankn_descriptor_valid","ranknmmad3128_leaf","ranknmmad3128_any"]){
  need(n!==name&&input.complete_current_functions[n].complete_body!==candidate,"protected main body excluded from replacement "+n);
 }
 need(input.complete_current_functions.runtime_default_scalar_dtype_set.complete_body.includes('{"value":4072}')&&input.complete_current_functions.runtime_default_scalar_dtype_command.complete_body.includes('{"value":60080}'),"actual public scalar setter contract retained in complete source evidence");
 need(input.complete_current_functions.clone_state.complete_body.includes('{"value":139264}')&&input.complete_current_functions.clone_state.complete_body.includes("buffer.copy_range"),"original growth clone copies the header-containing fixed prefix before migration");
 const report={
  schema:"heptatorch.main3722.retained-audit-schedule-review.v1",
  status:"PASS_SOURCE_DERIVATION_RUNTIME_PENDING",current_source:input.current_source,
  original:identity(before),derived:identity(candidate),function:name,complete_stages:stages,
  whole_function_global_and_coordinate_inverses:true,ABI:parsed.signatures[name],structure,
  old_blocks_unchanged:unchanged,complete_CFG:edges,scratch_write_blocks:bodyWrites,
  protected_current_bodies:Object.fromEntries(Object.entries(input.complete_current_functions).filter(([n])=>n!==name).map(([n,r])=>[n,r.identity])),
  reasoning:[
   "Binding shape and generation validation completes before the new counter pass. No descriptor416 accumulation occurs while these predicates run.",
   "The existing shared-binding census is evaluated with zero audit scratch. After the counter pass begins, the final compare reads completed416 values directly.",
   "Initial scratch-zero gates, original error9 results, and the complete final zeroing loop remain exact. This is a bounded source argument, not a fresh Owner execution proof.",
   "The patch remains a prerequisite for a later retained-target predicate extension. That extension, public setter/getter routes, active ordinary57 gate, four error-commit helpers, and newer Owner are not installed by this component."
  ],
  required_public_regression:{
   construction:"start from the actual empty Owner and original public initialization",
   default_dtype:"use public60080 to set default4, then create explicit F32 tensors; query default4 before and after normal/decline/retry/refusal paths",
   retained:"use original public93/94/91/92 and ordinary57 only through later completed compatibility routes; no injected Owner",
   checks:"complete responses and committed Owner bytes; scratch416 cleared on every normal return; real capacity growth counted, not assumed",
   current_execution:false
  },
  checks:checks.length,complete_checks:checks,
  whole_aggregate_composed:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
 };
 return {complete_candidate_body:candidate,complete_original_body:before,report};
}
