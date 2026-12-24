async function review(H,IO,G,inputPin){
 let checks=0;const cache=new Map(),p4=p=>Object.fromEntries(["path","blob_sha","bytes","sha256"].map(k=>[k,p[k]]));
 function need(ok,label){checks++;if(!ok)throw Error("replay boundary review: "+label);}
 const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
 const eq=(a,b)=>stable(a)===stable(b),clone=v=>JSON.parse(JSON.stringify(v)),enc=v=>JSON.stringify(v,null,2)+"\n";
 function identity(raw,p){const id=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(id[k]===p[k],"whole "+k+" "+(p.path||"region"));return id;}
 async function get(p){if(!cache.has(p.blob_sha)){const raw=await IO.read(p);identity(raw,p);cache.set(p.blob_sha,{pin:p4(p),raw});}const x=cache.get(p.blob_sha);identity(x.raw,p);return x.raw;}
 function regions(raw){const out={},m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)\b/gm)];for(let i=0;i<m.length;i++)out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);return out;}
 const I=JSON.parse(await get(inputPin)),oldMap=new Map(I.before_operational.map(p=>[p.role,p])),newMap=new Map(I.after_operational.map(p=>[p.role,p]));
 need(oldMap.size===53&&newMap.size===53&&eq([...oldMap.keys()],[...newMap.keys()]),"all53 roles");
 const dependencies=[...I.before_operational,...I.after_operational,I.derivation,I.causal,I.shared_adapter,I.original_SOURCE,I.original_driver,...I.original_numeric_fixtures];
 for(let at=0;at<dependencies.length;at+=24){for(const r of await Promise.allSettled(dependencies.slice(at,at+24).map(get)))need(r.status==="fulfilled","whole required input");}
 const raw=(role,old=false)=>cache.get((old?oldMap:newMap).get(role).blob_sha).raw,obj=(role,old=false)=>JSON.parse(raw(role,old));
 const D=JSON.parse(await get(I.derivation));need(D.records.length===27&&D.unchanged_operational.length===26,"27 changes26 unchanged");
 function locate(o,path){for(const k of path.slice(0,-1))o=o[k];return[o,path[path.length-1]];}
 const routes=[];
 for(const r of D.records){
  need(eq(p4(oldMap.get(r.role)),p4(r.before))&&eq(p4(newMap.get(r.role)),p4(r.after)),"route publication endpoint");
  const before=await get(r.before),after=await get(r.after);let current=before,trace=[];
  if(r.method==="json_leaf"){
   let v=JSON.parse(before);need(enc(v)===before,"whole original JSON");
   for(const e of r.operations){const[o,k]=locate(v,e.path);need(Object.prototype.hasOwnProperty.call(o,k)===e.before_present&&(!e.before_present||eq(o[k],e.before)),"before JSON leaf");o[k]=clone(e.after);}
   need(enc(v)===after,"complete JSON forward");
   for(const e of [...r.operations].reverse()){const[o,k]=locate(v,e.path);need(eq(o[k],e.after),"after JSON leaf");if(e.before_present)o[k]=clone(e.before);else delete o[k];}
   need(enc(v)===before,"complete JSON inverse");
  }else if(r.method==="literal_edits"){
   for(const e of r.edits){const at=current.indexOf(e.before);need(at>=0&&current.indexOf(e.before,at+1)<0&&H.identity(current.slice(0,at)).bytes===e.offset_bytes,"unique literal byte offset");trace.push({at,old:e.before,new:e.after});current=current.slice(0,at)+e.after+current.slice(at+e.before.length);}
   need(current===after,"entire code forward");for(const e of trace.reverse()){need(current.slice(e.at,e.at+e.new.length)===e.new,"inverse code span");current=current.slice(0,e.at)+e.old+current.slice(e.at+e.new.length);}need(current===before,"entire code inverse");
  }else{
   need(r.method==="literal_groups","known route kind");
   for(const e of r.edits){need(eq(H.identity(current),e.state_before),"group whole before");const pos=[];let at=0,p;while((p=current.indexOf(e.old,at))>=0){pos.push(p);at=p+e.old.length;}need(pos.length===e.count&&eq(pos.map(p=>H.identity(current.slice(0,p)).bytes),e.offsets_bytes),"every exact byte occurrence");trace.push({positions:pos,old:e.old,new:e.new,delta:e.new.length-e.old.length});current=current.split(e.old).join(e.new);need(eq(H.identity(current),e.state_after),"group whole after");}
   need(current===after,"whole group forward");for(const e of trace.reverse()){for(let i=e.positions.length-1;i>=0;i--){const at=e.positions[i]+i*e.delta;need(current.slice(at,at+e.new.length)===e.new,"inverse exact occurrence");current=current.slice(0,at)+e.old+current.slice(at+e.new.length);}}need(current===before,"whole group inverse");
  }
  routes.push({role:r.role,before:p4(r.before),after:p4(r.after),method:r.method,edits:(r.edits||r.operations).length,whole_forward:true,whole_inverse:true});
 }
 const changed=new Set(D.records.map(x=>x.role));for(const[role,p]of oldMap)need(changed.has(role)||eq(p4(p),p4(newMap.get(role))),"unchanged operational "+role);
 const source=regions(raw("finite_source_controls")),oldSource=regions(raw("finite_source_controls",true)),original=regions(await get(I.original_SOURCE)),shared=await get(I.shared_adapter);
 need(source.replay===original.replay&&oldSource.replay===original.replay,"entire original replay unchanged");
 need(source.replay_literal_groups.trimEnd()===shared.trimEnd(),"entire root shared adapter");
 const unchangedSource=[];for(const name of Object.keys(oldSource))if(name!=="verify_current_driver"){need(oldSource[name]===source[name],"complete prior SOURCE function "+name);unchangedSource.push({name,identity:H.identity(source[name])});}
 need(unchangedSource.length===14,"all14 prior SOURCE definitions");
 need(source.verify_current_driver.includes('type(proof["complete_literal_group_count"]) is int')&&source.verify_current_driver.includes('replay_literal_groups(original, before, after, proof["edits"], 11)'),"actual strict11 call");
 const proof=obj("finite_driver_derivation"),oldProof=obj("finite_driver_derivation",true),reduced=clone(proof);delete reduced.complete_literal_group_count;
 need(!("complete_literal_group_count"in oldProof)&&proof.complete_literal_group_count===11&&eq(reduced,oldProof),"only added explicit11 metadata");
 const before=await get(I.original_driver),after=raw("finite_driver");need(eq(p4(proof.before),p4(I.original_driver))&&eq(p4(proof.after),p4(newMap.get("finite_driver"))),"actual driver original endpoints");

 const count=(s,n)=>s.split(n).length-1;
 function originalReplay(b,a,edits,n){
  if(!Array.isArray(edits)||edits.length!==n)throw Error("original edit population");let c=b;
  for(const e of edits){if(typeof e.before!=="string"||typeof e.after!=="string"||!Number.isInteger(e.offset_bytes)||e.offset_bytes<0||e.before===e.after||count(c,e.before)!==1||c.slice(e.offset_bytes,e.offset_bytes+e.before.length)!==e.before)throw Error("original literal schema/forward");c=c.slice(0,e.offset_bytes)+e.after+c.slice(e.offset_bytes+e.before.length);}
  if(c!==a)throw Error("original endpoint");for(const e of [...edits].reverse()){if(count(c,e.after)!==1||c.slice(e.offset_bytes,e.offset_bytes+e.after.length)!==e.after)throw Error("original inverse");c=c.slice(0,e.offset_bytes)+e.before+c.slice(e.offset_bytes+e.after.length);}if(c!==b)throw Error("original inverse endpoint");
 }
 function grouped(b,a,edits,n){
  if(typeof b!=="string"||typeof a!=="string"||!b||!a||typeof n!=="number"||!Number.isInteger(n)||n<=0||!Array.isArray(edits)||edits.length!==n)throw Error("endpoints/count");let c=b,translated=[],facts=[];
  for(const e of edits){
   if(!e||typeof e!=="object"||Array.isArray(e)||Object.keys(e).sort().join(",")!=="count,new,old"||typeof e.old!=="string"||typeof e.new!=="string"||!e.old||!e.new||e.old===e.new||typeof e.count!=="number"||!Number.isInteger(e.count)||e.count<=0)throw Error("strict group schema/type");
   if(count(c,e.old)!==e.count)throw Error("forward occurrences");const f=c.split(e.old).join(e.new);if(count(f,e.new)!==e.count)throw Error("inverse occurrences");
   translated.push({before:c,after:f,offset_bytes:0});facts.push({ordinal:facts.length,occurrences:e.count,before:H.identity(c),after:H.identity(f),old:H.identity(e.old),new:H.identity(e.new)});c=f;
  }
  if(c!==a)throw Error("grouped forward endpoint");let inv=a;for(const e of [...edits].reverse()){if(count(inv,e.new)!==e.count)throw Error("grouped inverse count");inv=inv.split(e.new).join(e.old);}if(inv!==b)throw Error("grouped inverse endpoint");originalReplay(b,a,translated,n);return facts;
 }
 let unadapted=false;try{originalReplay(before,after,proof.edits,11);}catch(e){unadapted=true;}need(unadapted,"unadapted group schema refused by original interface");
 const groupFacts=grouped(before,after,proof.edits,11);
 need(eq(groupFacts.map(x=>x.occurrences),[1,1,1,1,3,1,1,2,1,1,1])&&groupFacts.reduce((n,x)=>n+x.occurrences,0)===14,"all11 groups14 occurrences");
 const refusals=[];function refusal(name,mutate){const v={before,after,edits:clone(proof.edits),n:11};mutate(v);let failed=false;try{grouped(v.before,v.after,v.edits,v.n);}catch(e){failed=true;refusals.push({name,rejected:true,reason:e.message});}need(failed,"hosted strict refusal "+name);}
 for(const[name,value]of [["boolean",true],["string","1"],["fraction",1.5],["zero",0],["negative",-1]])refusal("count-"+name,v=>v.edits[0].count=value);
 refusal("extra-field",v=>v.edits[0].extra=true);refusal("missing-field",v=>delete v.edits[0].old);refusal("empty-literal",v=>v.edits[0].old="");refusal("identical-literals",v=>v.edits[0].new=v.edits[0].old);refusal("wrong-multiple-count",v=>v.edits[4].count=1);refusal("missing-group",v=>v.edits.pop());refusal("wrong-final-byte",v=>v.after+="\n");refusal("ambiguous-inverse",v=>{v.before="abc xyz";v.after="xyz xyz";v.edits=[{old:"abc",new:"xyz",count:1}];v.n=1;});
 const bdefs=regions(before),adefs=regions(after);
 need(proof.protected_complete_definitions.length===18&&proof.protected_complete_regions.length===2,"18 original defs2 full tails");
 for(const p of proof.protected_complete_definitions){identity(p.complete_body,p);need(p.occurrence===0&&bdefs[p.name]===p.complete_body&&adefs[p.name]===p.complete_body,"full original protected declaration "+p.name);}
 for(const p of proof.protected_complete_regions){identity(p.complete_body,p);need(count(before,p.complete_body)===1&&count(after,p.complete_body)===1,"full original exceptional tail "+p.name);}
 const numeric=[];
 for(const[role,p]of newMap){if(!role.startsWith("numeric_fixture_derivation:"))continue;
  const r=JSON.parse(await get(p)),originalRaw=await get(r.before),targetRaw=await get(r.after),o=JSON.parse(originalRaw);let v=clone(o);
  need(eq(Object.keys(v),r.before_key_order),"original numeric keys");
  for(const e of r.changes){need(Object.prototype.hasOwnProperty.call(v,e.field)===e.before_present&&(!e.before_present||eq(v[e.field],e.before)),"numeric before field");if(e.after_present)v[e.field]=clone(e.after);else delete v[e.field];}
  need(eq(v.files,o.files),"entire original numeric ordered prefix");v.files.push(...clone(r.appended_files));v=Object.fromEntries(r.after_key_order.map(k=>[k,v[k]]));need(enc(v)===targetRaw,"whole numeric forward");
  v.files=clone(o.files);for(const e of [...r.changes].reverse()){need(Object.prototype.hasOwnProperty.call(v,e.field)===e.after_present&&(!e.after_present||eq(v[e.field],e.after)),"numeric inverse field");if(e.before_present)v[e.field]=clone(e.before);else delete v[e.field];}v=Object.fromEntries(r.before_key_order.map(k=>[k,v[k]]));need(enc(v)===originalRaw,"whole numeric inverse");
  const fixed=JSON.parse(targetRaw),prev=obj(role.replace("numeric_fixture_derivation:","numeric_fixture:"),true);
  need(fixed.files.length===fixed.complete_file_count&&fixed.files.filter(x=>x.path.endsWith(".py")).length===fixed.complete_python_count,"entire current numeric input population");
  for(const key of Object.keys(prev))if(!["programs","program_derivation","files"].includes(key))need(eq(fixed[key],prev[key]),"numeric behavior unchanged "+key);
  need(eq(fixed.programs.source_controls,p4(newMap.get("finite_source_controls")))&&eq(fixed.program_derivation,p4(newMap.get("finite_driver_derivation"))),"numeric new exact source/proof");
  numeric.push({key:r.key,before:p4(r.before),after:p4(r.after),complete_original_files:o.files.length,complete_current_files:fixed.files.length,whole_forward_inverse:true});
 }
 need(numeric.length===8,"all8 full numeric routes");

 const F=obj("finite_source_input"),W=obj("wrapper_input"),E=obj("native_execution_input"),R=obj("native_workflow_input");
 const pathPins=new Map(I.after_operational.map(p=>[p.path,p4(p)])),populations=[];
 for(const[label,o,n,py,byteKey]of [["finite",F,1059,390,"full_file_bytes"],["wrapper",W,1064,393,"complete_wrapper_declared_bytes"],["native",R,1492,515,"complete_declared_bytes"]]){
  need(new Set(o.files.map(p=>p.path)).size===n&&o.files.length===n&&o.files.filter(p=>p.path.endsWith(".py")).length===py,"exact input population "+label);
  need(o[byteKey]===o.files.reduce((s,p)=>s+p.bytes,0),"whole current byte sum "+label);
  for(const p of o.files)if(pathPins.has(p.path))need(eq(p,pathPins.get(p.path)),"current exact file pin "+label+" "+p.path);
  populations.push({role:label,files:n,python:py,bytes:o[byteKey]});
 }
 need(!F.files.some(p=>p.path===newMap.get("finite_source_input").path)&&new Set([...F.files.map(p=>p.path),newMap.get("finite_source_input").path]).size===1060,"1059 plus own distinct input is1060");
 need(F.control_count===91&&F.control_names.length===91&&eq(F.control_names,obj("finite_source_input",true).control_names),"original91 controls and exact order");
 need(eq(F.numeric_fixtures,E.numeric_fixtures)&&eq(E.numeric_source_input,p4(newMap.get("finite_source_input")))&&eq(W.finite_source_input,p4(newMap.get("finite_source_input")))&&eq(E.canonical_wrapper_input,p4(newMap.get("wrapper_input")))&&eq(R.native_execution_input,p4(newMap.get("native_execution_input")))&&eq(R.finite_source_input,p4(newMap.get("finite_source_input")))&&eq(R.canonical_wrapper_input,p4(newMap.get("wrapper_input"))),"complete actual interpackage joins");
 need(eq(Object.keys(E.numeric_fixtures),R.keys)&&R.keys.length===8,"all8 exact ordered family keys");
 const gate=regions(raw("finite_source_gate")),oldGate=regions(raw("finite_source_gate",true));
 need(gate.validate_reports.includes("len(expected) == 1060")&&!gate.validate_reports.includes("len(expected) == 1026")&&oldGate.validate_reports.includes("len(expected) == 1026"),"actual fixed physical receipt count");
 for(const name of Object.keys(oldGate))if(!["validate_reports","rejection_controls"].includes(name))need(gate[name]===oldGate[name],"complete finite gate function unchanged "+name);
 need(gate.rejection_controls.includes("need(len(rows) == 8")&&gate.validate_reports.includes('I["control_count"] == 91')&&gate.rejection_controls.includes('"all1059"')&&gate.rejection_controls.includes('"all1060"'),"all8 original rejection consumers point to corrected guard text");
 need(eq(regions(raw("source_gate")),regions(raw("source_gate",true))),"all entire canonical gate functions unchanged");
 for(const[role,p]of newMap){const body=await get(p);for(const route of D.records)need(!body.includes(route.before.blob_sha)&&!body.includes(route.before.sha256),"no stale repaired pin "+role+" "+route.role);}
 const workflow=raw("workflow"),priorWorkflow=raw("workflow",true),stepNames=s=>[...s.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);
 need(eq(stepNames(workflow),stepNames(priorWorkflow)),"all workflow step names and order preserved");
 const blocks=s=>[...s.matchAll(/^        run: \|\n([\s\S]*?)(?=^      - |^    [A-Za-z_]|$(?![\s\S]))/gm)].map(m=>m[1]);
 const newBlocks=blocks(workflow),oldBlocks=blocks(priorWorkflow);need(newBlocks.length===oldBlocks.length&&newBlocks.length>0,"all original complete run blocks retained");
 const maximumRun=Math.max(...newBlocks.map(x=>x.split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n").length));need(maximumRun<=21000,"all complete run blocks within21000");
 need(workflow.includes("name: Unified4005 F64 MSE scalar view44 native")&&workflow.includes("  native:"),"exact original workflow name/job");
 for(const r of D.records)if(priorWorkflow.includes(r.before.sha256))need(!workflow.includes(r.before.sha256)&&workflow.includes(r.after.sha256),"complete workflow actual SHA join "+r.role);
 need(R.family_parallelism===2&&R.family_SOURCE_seconds===600&&R.collector_outer_seconds===2040&&R.kill_after_seconds===30&&R.console_limit_bytes===2097152,"original 2/600/2040/30/2MiB limits");
 need(eq(R.complete_stopped_console_roles,obj("native_workflow_input",true).complete_stopped_console_roles),"entire original console role roster");
 const candidate=[...R.files,p4(newMap.get("native_workflow_input")),p4(newMap.get("workflow"))],priorR=obj("native_workflow_input",true);
 const originalPins=new Map([...priorR.files,p4(oldMap.get("native_workflow_input")),p4(oldMap.get("workflow"))].map(p=>[p.path,p]));
 need(new Set(candidate.map(p=>p.path)).size===candidate.length&&candidate.length===1494,"complete1494 exact paths");
 const closure=[];
 for(let at=0;at<candidate.length;at+=48){
  const entries=await Promise.allSettled(candidate.slice(at,at+48).map(async p=>({p,e:await G.readPath(I.base_tree,p.path)})));
  for(const r of entries){need(r.status==="fulfilled","actual fixed tree lookup");const{p,e}=r.value,old=originalPins.get(p.path);need(old&&e&&e.type==="blob"&&e.sha===old.blob_sha,"full base tree identity "+p.path);closure.push({path:p.path,existing_blob_sha:e.sha,candidate_blob_sha:p.blob_sha,changed:e.sha!==p.blob_sha});}
 }
 need(closure.filter(p=>p.changed).length===27,"exact27 base tree replacements");
 return {schema:"heptatorch.logical-native-replay-boundary-repair.complete-review.v1",status:"PASS_COMPLETE_HOSTED_REPLAY_PENDING_ACTUAL_CPYTHON",input:p4(inputPin),checks,complete_blob_reads:cache.size,complete_blob_bytes:[...cache.values()].reduce((n,x)=>n+H.identity(x.raw).bytes,0),complete_input_sources:[...cache.values()].map(x=>x.pin).sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha)||a.path.localeCompare(b.path)),complete27_routes:routes,all26_remaining_operational_pins_unchanged:true,complete14_source_functions_retained:unchangedSource,shared_adapter:p4(I.shared_adapter),unchanged_original_replay:H.identity(original.replay),old_unadapted_schema_rejected:true,complete11_actual_group_readbacks:groupFacts,actual_literal_occurrences:14,complete_hosted_refusal_models:refusals,hosted_models_do_not_claim_CPython_execution:true,original18_function_occurrences_retained:proof.protected_complete_definitions.map(x=>({name:x.name,occurrence:x.occurrence,identity:H.identity(x.complete_body)})),original2_full_exceptional_tails:proof.protected_complete_regions.map(x=>({name:x.name,identity:H.identity(x.complete_body)})),complete8_numeric_routes:numeric,complete_input_populations:populations,original91_controls_unchanged:true,original8_postgate_rejections_retained:true,complete_physical_input_receipts:1060,all_actual_current_pin_references_rebound:true,workflow:{step_names:stepNames(workflow),run_blocks:newBlocks.length,maximum_run_characters:maximumRun,original_order_preserved:true,original_limits_preserved:true},base:{commit:I.base_commit,tree:I.base_tree},complete1494_path_closure:closure,actual_CPython:false,actual_native:false,actual_Torch:false,native_qualification_granted:false,numerical_qualification_granted:false};
}
