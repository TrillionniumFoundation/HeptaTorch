
async function reviewFloat32SevenNative(H, IO, inputPin, progress=async()=>{}){
 const checks=[],refusals=[],cache=new Map(),loading=new Map();let section="whole immutable inputs";
 function need(ok,msg){if(!ok)throw Error("float32-seven-review: "+msg);}
 function canonical(v){return Array.isArray(v)?"["+v.map(canonical).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}":JSON.stringify(v);}
 const equal=(a,b)=>canonical(a)===canonical(b),clone=v=>JSON.parse(JSON.stringify(v));
 function check(ok,name,details){need(ok,section+"/"+name);checks.push({section,name,...(details===undefined?{}:{details})});}
 function pin(p){need(p&&typeof p==="object"&&!Array.isArray(p)&&equal(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"four-field whole pin");need(typeof p.path==="string"&&!p.path.startsWith("/")&&p.path.split("/").every(s=>s&&s!==".."&&s!=="."),"exact relative path");need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"strict whole identity types");return p;}
 async function read(p){
  pin(p);const key=p.blob_sha,identity={blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
  if(!loading.has(key))loading.set(key,(async()=>{need(p.bytes<=1048576,"use physical parts above1MiB");const raw=await IO.read(p);need(typeof raw==="string"&&equal(H.identity(raw),identity),"complete UTF8 whole three IDs "+p.path);cache.set(key,{identity,paths:[],raw});return raw;})());
  const raw=await loading.get(key),row=cache.get(key);need(equal(row.identity,identity),"same immutable object declaration");if(!row.paths.includes(p.path))row.paths.push(p.path);return raw;
 }
 async function many(list,label){for(let i=0;i<list.length;i+=6){const r=await Promise.allSettled(list.slice(i,i+6).map(read));for(const x of r)if(x.status!=="fulfilled")throw x.reason;await progress({phase:label,completed:Math.min(i+6,list.length),total:list.length});}}
 function utf8(bytes){let out="";for(let i=0;i<bytes.length;){const a=bytes[i++];let x,n,min;if(a<128){x=a;n=0;min=0;}else if(a>=194&&a<=223){x=a&31;n=1;min=128;}else if(a>=224&&a<=239){x=a&15;n=2;min=2048;}else if(a>=240&&a<=244){x=a&7;n=3;min=65536;}else throw Error("UTF8 lead");for(let j=0;j<n;j++){need(i<bytes.length&&(bytes[i]&192)===128,"UTF8 continuation");x=(x<<6)|(bytes[i++]&63);}need(x>=min&&x<=1114111&&!(x>=55296&&x<=57343),"UTF8 scalar");out+=String.fromCodePoint(x);}return out;}
 function replay(before,after,edits){
  let raw=before;for(const e of edits){need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==e.after&&e.before.length>0,"nonempty changed literal");const pos=e.offset_in_current_before_bytes;need(Number.isSafeInteger(pos)&&pos>=0,"literal position");const b=H.utf8(raw),n=H.utf8(e.before).length;need(utf8(b.slice(pos,pos+n))===e.before&&raw.split(e.before).length===2,"whole unique forward literal");raw=utf8(b.slice(0,pos))+e.after+utf8(b.slice(pos+n));}need(raw===after,"entire forward bytes");
  for(const e of edits.slice().reverse()){const pos=e.offset_in_current_after_bytes;need(Number.isSafeInteger(pos)&&pos>=0,"inverse literal position");const b=H.utf8(raw),n=H.utf8(e.after).length;need(utf8(b.slice(pos,pos+n))===e.after,"whole inverse literal");raw=utf8(b.slice(0,pos))+e.before+utf8(b.slice(pos+n));}need(raw===before,"entire inverse bytes");return true;
 }
 function definitions(raw){const m=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b/gm)];need(new Set(m.map(x=>x[1])).size===m.length,"unique original top definitions");return Object.fromEntries(m.map((x,i)=>[x[1],raw.slice(x.index,m[i+1]?.index??raw.length)]));}
 const I=JSON.parse(await read(inputPin)),C=I.current,A=I.ancestral,S=I.shared;
 check(I.schema==="heptatorch.float32-owner.seven-native-exact-hosted-review-inputs.v1","exact fixed input schema");
 await many([...Object.values(C),...Object.values(A),...Object.values(S)],"whole source inputs");
 const raw=p=>{const r=cache.get(p.blob_sha);need(r&&equal(r.identity,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"previously whole body");return r.raw;},j=p=>JSON.parse(raw(p));
 const routes=[],routeResults=[];
 function add(proof,label,r,field="edits"){need(r&&r.before&&r.after&&Array.isArray(r[field]),"full route "+label);pin(r.before);pin(r.after);routes.push({proof,label,before:r.before,after:r.after,edits:r[field]});}
 function addRows(key,field="routes",edit="edits"){j(C[key])[field].forEach((r,i)=>add(C[key],key+"/"+i+"/"+(r.role||""),r,edit));}
 addRows("adapter_routes","rows");addRows("core_program_proof","routes","ordered_literal_edits");addRows("core_collector_proof","routes","ordered_literal_edits");addRows("public_collector_proof","rows");
 add(C.public_collector_proof,"public-collector/numeric",j(C.public_collector_proof).numeric_binding_verifier_route);
 for(const k of ["public_mean_fixture_proof","public_interfaces_fixture_proof","f32_fixture_proof","arg_fixture_proof"])add(C[k],k,j(C[k]));
 const ag=j(C.ancestral_probe_derivation),pg=j(C.public_probe_derivation);
 for(const k of ["program","input"])add(C.ancestral_probe_derivation,"ancestral-probe/"+k,ag[k],"ordered_literal_edits");
 add(C.public_probe_derivation,"current-public-probe/program",pg,"ordered_literal_edits");add(C.public_probe_derivation,"current-public-probe/input",pg.input_route,"ordered_literal_edits");
 addRows("source_layout_derivation");addRows("readback_derivation");
 const cd=j(C.coordinator_derivation);
 for(const k of ["original_route","scheduled_root_route"])add(C.coordinator_derivation,"coordinator/"+k,cd[k]);
 addRows("diagnostics_derivation");addRows("integration_derivation");
 for(const k of ["layout_input_derivation","checkout_derivation","workflow_derivation"])add(C[k],k,j(C[k]).route);
 add(S.scalar_api_proof,"shared-current-scalar-api",j(S.scalar_api_proof),"ordered_literal_edits");
 await many(routes.flatMap(r=>[r.before,r.after]),"complete literal route endpoints");
 section="complete forward and reverse literal derivations";
 for(const r of routes){
  check(r.edits.length>0&&replay(raw(r.before),raw(r.after),r.edits),"whole route "+r.label,{proof:r.proof,before:r.before,after:r.after,groups:r.edits.length});
  for(const [i,e]of r.edits.entries())check(Number.isSafeInteger(e.offset_in_current_before_bytes)&&Number.isSafeInteger(e.offset_in_current_after_bytes),"full literal "+r.label+"/"+i,{role:e.role,before:H.identity(e.before),after:H.identity(e.after),offset_before:e.offset_in_current_before_bytes,offset_after:e.offset_in_current_after_bytes});
  routeResults.push({label:r.label,proof:r.proof,before:r.before,after:r.after,literal_groups:r.edits.length,whole_forward:true,whole_inverse:true});
 }
 await progress({phase:"whole routes replayed",routes:routeResults.length,groups:routeResults.reduce((n,r)=>n+r.literal_groups,0)});
 section="complete registries and ordered ancestry";
 const checkout=j(C.checkout),oldCheckout=j(A.checkout),layout=j(C.layout_input),oldLayout=j(A.layout_input),source=j(C.source_input),registry=new Map();
 for(const [i,p]of checkout.files.entries()){pin(p);check(!registry.has(p.path),"unique checkout input "+i,{path:p.path});registry.set(p.path,p);}
 const py=rows=>rows.filter(p=>p.path.endsWith(".py")).length,sh=rows=>rows.filter(p=>p.path.endsWith(".sh")).length;
 check(checkout.files.length===1247&&checkout.file_count===1247&&checkout.physical_files_including_inventory===1248,"1247 complete files plus one inventory");
 check(py(checkout.files)===441&&sh(checkout.files)===7&&checkout.full_Python_programs_per_checkout===441&&checkout.full_shell_programs_per_checkout===7,"441 Python and7 complete shell programs per checkout");
 check(checkout.declared_file_bytes===checkout.files.reduce((n,p)=>n+p.bytes,0),"complete declared byte sum",{bytes:checkout.declared_file_bytes});
 function prefix(a,b,n,label){check(a.length===n&&b.length>=n,"complete ordered prefix length "+label,{before:a.length,after:b.length});for(let i=0;i<n;i++)check(equal(a[i],b[i]),"whole unchanged prefix "+label+"/"+i,{path:a[i].path,blob_sha:a[i].blob_sha});}
 function included(rows,n,python,label){check(rows.length===n&&py(rows)===python,"complete input population "+label,{files:n,python});const seen=new Set();for(const [i,p]of rows.entries()){pin(p);check(!seen.has(p.path)&&equal(registry.get(p.path),p),"exact registry inclusion "+label+"/"+i,{path:p.path,blob_sha:p.blob_sha});seen.add(p.path);}}
 prefix(oldCheckout.files,checkout.files,1115,"checkout");prefix(oldLayout.files,layout.files,800,"layout");
 included(layout.files,950,379,"layout");included(source.files,782,323,"collector SOURCE");included(j(S.common_pipeline_input).files,525,176,"common pipeline");included(j(S.public_fixture).files,656,260,"public fixture");included(j(C.diagnostics_input).files,117,54,"diagnostic");
 for(const [k,n,p,n0]of [["public_mean_fixture",705,288,651],["public_interfaces_fixture",706,289,652],["f32_fixture",705,288,651],["arg_fixture",704,288,650]]){included(j(C[k]).files,n,p,k);prefix(j(A[k]).files,j(C[k]).files,n0,k);}
 for(const [role,p]of [...Object.entries(C),...Object.entries(S)])if(registry.has(p.path))check(equal(registry.get(p.path),p),"selected exact operational body "+role,{pin:p});
 check(source.complete_input_count===782&&source.complete_python_count===323,"exact collector declared counts");check(layout.complete_physical_files===950&&layout.complete_python_files===379,"exact layout declared counts");
 check(checkout.workflow_path===C.workflow.path&&layout.workflow_path===C.workflow.path&&equal(checkout.native_layout_source_input,C.source_input)&&equal(checkout.current_float32_execution.layout_input,C.layout_input),"actual workflow and layout path binding");
 check(checkout.corrected_probe_fields_are_preserved_predecessor_metadata===true,"old corrected_probe fields are explicitly ancestry");
 section="entire preserved helpers and original controls";
 const dd=j(C.diagnostics_derivation),ig=j(C.integration_derivation),cp=j(C.source_collector_proof);
 function sameDefs(a,b,names,label,identities={},trim=false){const av=definitions(a),bv=definitions(b);for(const name of names){let x=av[name],y=bv[name];if(trim&&name==="controls"){x=x.slice(0,x.indexOf("\nROLES="));y=y.slice(0,y.indexOf("\nROLES="));}check(typeof x==="string"&&x===y,"whole unchanged "+label+"/"+name,{identity:H.identity(x)});if(identities[name])check(equal(H.identity(y),identities[name]),"declared function identity "+label+"/"+name);}}
 for(const k of ["diagnostic_program","diagnostic_source"]){const list=dd.preserved_complete_definitions[k];check(list.length===(k==="diagnostic_program"?19:28),"full diagnostic definition roster "+k);sameDefs(raw(A[k]),raw(C[k]),list.map(x=>x.name),k,Object.fromEntries(list.map(x=>[x.name,x.identity])));}
 check(dd.preserved_complete_definitions.diagnostic_program.some(x=>x.name==="Retained"),"entire original Retained class");
 sameDefs(raw(A.archive),raw(C.archive),ig.complete_original_archive_functions,"archive");check(ig.complete_original_archive_functions.length===7,"all7 original archive helpers");
 sameDefs(raw(A.emitter),raw(C.emitter),Object.keys(ig.complete_original_emitter_function_identities),"emitter",ig.complete_original_emitter_function_identities,true);check(Object.keys(ig.complete_original_emitter_function_identities).length===6,"all6 original emitter functions");
 const sf=ig.complete_original_scheduled_functions;sameDefs(raw(A.scheduled_source),raw(C.scheduled_source),sf.map(x=>x.name),"scheduled",Object.fromEntries(sf.map(x=>[x.name,x.identity])));check(sf.length===14,"all14 original scheduled helpers");
 const preserved=cp.preserved_complete_definitions,names=Array.isArray(preserved)?preserved.map(x=>typeof x==="string"?x:x.name):Object.keys(preserved);
 sameDefs(raw(A.source_collectors),raw(C.source_collectors),names,"collector SOURCE");check(names.length===26,"26 complete original SOURCE definitions");
 check(cp.all_original_23_edit_annotation_controls_unchanged===true&&cp.original_3_by_32_serialization_controls_unchanged===true,"original23 annotation and96 serialization controls");
 check(raw(C.numeric_bindings).startsWith(raw(A.numeric_bindings)),"entire original numeric binding source retained as prefix",{identity:H.identity(raw(A.numeric_bindings))});
 const scalarProof=j(S.scalar_api_proof);await read(scalarProof.before);
 const sa=definitions(raw(scalarProof.before)),sb=definitions(raw(S.scalar_api)),scalarRows=scalarProof.complete_original_definitions;
 check(scalarRows.length===13&&Object.keys(sa).length===13,"13 complete original scalar API definitions");
 for(const row of scalarRows){const body=row.complete_source;check(sa[row.name]===body&&equal(H.identity(body),row.identity),"whole scalar original definition "+row.name,{identity:row.identity});if(row.name==="compare"){const suffix=sb.compare.slice(body.length),boundary=suffix.indexOf("CURRENT_FIXED = json.loads(");check(sb.compare.startsWith(body)&&boundary>=0&&suffix.slice(0,boundary).split("\n").every(line=>line===""||line.startsWith("#")),"complete final compare body followed by blank/comment lines and new top-level CURRENT_FIXED");}else check(sb[row.name]===body,"whole scalar unchanged "+row.name,{identity:row.identity});}
 check((raw(C.arg_driver).match(/scalar_module\.load_current\(/g)||[]).length===2&&!/scalar_module\.load\(/.test(raw(C.arg_driver)),"both actual current scalar loader call sites");
 check(equal(j(C.arg_fixture).programs.scalar_index_api,S.scalar_api)&&equal(j(C.arg_fixture).programs.float32_owner_binding,C.regression_binding)&&equal(j(C.arg_fixture).programs.float32_owner_source_controls,C.regression_source),"arg actual fixture and independent third API bindings");
 check(raw(C.coordinator).endsWith(raw(S.root_bounded_tail))&&S.root_bounded_tail.bytes===3254,"whole fixed root3254-byte bounded2 tail");
 check(cd.max_parallel_collectors===2&&cd.all_seven_attempted_even_after_nonzero===true,"all seven attempted and bounded2 retained");
 check(cd.native_comparisons===1320&&cd.native_controls===180&&cd.empty_Owner_proofs===74&&cd.native_processes===14&&cd.reference_processes===7&&cd.cold_builds===2,"all original numerical populations");
 for(const k of ["core_outer","public_outer","reductions_outer"]){const v=j(C[k]),old=j(A[k]);check(equal(v.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60})&&equal(v.original_process,old.original_process)&&equal(v.wrapper,old.wrapper),"original supervision exact "+k,{limits:v.limits});}
 for(const k of ["public_mean_fixture","public_interfaces_fixture","f32_fixture","arg_fixture"])check(j(C[k]).per_child_timeout_seconds===600,"original600 child bound "+k);
 const additional=checkout.current_float32_additional_native_contract;check(additional.additional_cases===42&&additional.additional_original_checkpoints===134&&additional.additional_original_empty_Owner_checks===8&&additional.original_population_replaced===false,"separate42/134/8 additional regression population",additional);
 check(equal(j(C.diagnostics_input).limits,dd.original_limits)&&dd.original_limits.selected===67108864&&dd.original_limits.console===2097152,"unchanged diagnostic64MiB and2MiB budgets");
 check(dd.complete_six_comparisons_and_four_stopped_primary_stderr_before_suites===true&&dd.cached_originals_are_whole_re_read_before_reuse===true&&dd.cache_re_read_does_not_double_charge64MiB===true,"complete priority and cached full physical rereads");
 check(dd.old_failure_or_original_comparator_reclassified===false&&dd.unread_or_unretained_input_may_not_be_reported_PASS===true,"no false diagnostic PASS");
 section="independent current SOURCE interface replay";
 const peerReadyPin={"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/peer-source-interfaces-v1/READY-source-interface-peer.json","blob_sha":"b3835f2868f3f4f425a2f5cbf637b3e964b69860","bytes":11125,"sha256":"4a433ad5918b4bc9bfac1ee7bb7eb574d9cdb65dc965fb42a98613704f04d9dc"},peerReady=JSON.parse(await read(peerReadyPin));
 check(equal(peerReady.current_workflow,C.workflow)&&equal(peerReady.current_completion,C.source_completion)&&equal(peerReady.current_layout_input,C.layout_input)&&equal(peerReady.current_checkout,C.checkout),"peer exact final four operational identities");
 const peerCode=await read(peerReady.reviewer);
 const peerFn=Function(peerCode+";return reviewScheduledSourceInterfaces")();
 await progress({phase:"independent interface replay",fixed_workflow:C.workflow.blob_sha});
 const peerResult=await peerFn(H,{read},peerReady.review_input);
 const peerSaved=await read(peerReady.complete_finding),peerResultRaw=JSON.stringify(peerResult,null,2)+"\n";
 check(peerResultRaw===peerSaved,"all3482 independent peer predicates reproduce complete495166-byte finding",{identity:H.identity(peerResultRaw)});
 section="hosted targeted rejection controls";
 function refused(name,fn){let error=null;try{fn();}catch(e){error=String(e.message||e);}check(typeof error==="string"&&error.length>0,"hosted rejection "+name);refusals.push({name,status:"REJECTED",complete_error:error,actual_hosted_JavaScript:true,actual_CPython:false});}
 const rr=routes.find(x=>x.label==="coordinator/scheduled_root_route"),rb=raw(rr.before),ra=raw(rr.after);
 const bad=clone(rr.edits);bad[0].offset_in_current_before_bytes++;refused("literal-forward-byte-offset",()=>replay(rb,ra,bad));
 refused("whole-before-byte",()=>replay(rb+" ",ra,rr.edits));refused("whole-after-byte",()=>replay(rb,ra+" ",rr.edits));
 refused("literal-inverse-byte-offset",()=>{const e=clone(rr.edits);e[0].offset_in_current_after_bytes++;replay(rb,ra,e);});
 for(const f of ["path","blob_sha","bytes","sha256"]){const q={...C.arg_driver,[f]:f==="bytes"?C.arg_driver.bytes+1:C.arg_driver[f]+"x"};refused("current-pin-"+f,()=>need(equal(registry.get(q.path),q),"exact whole current pin"));}
 refused("unknown-pin-field",()=>pin({...C.arg_driver,role:"extra"}));refused("bytes-wrong-type",()=>pin({...C.arg_driver,bytes:String(C.arg_driver.bytes)}));
 const guard=v=>need(v&&v.guard_controls&&!Array.isArray(v.guard_controls)&&Array.isArray(v.guard_controls.controls)&&v.guard_controls.controls.length===18,"whole guard dictionary with nested18");
 guard({guard_controls:{controls:Array(18).fill({})}});refused("obsolete-direct18-list",()=>guard({guard_controls:Array(18).fill({})}));refused("nested17-controls",()=>guard({guard_controls:{controls:Array(17).fill({})}}));
 const roles=["original-public-SOURCE","public-probe","bounded-scheduler","seven-source","readback-source","additional-float32-hook"],ordered=v=>need(equal(v.map(x=>x.role),roles),"six exact ordered report facts");
 ordered(roles.map(role=>({role})));refused("obsolete-five-reports",()=>ordered(roles.slice(1).map(role=>({role}))));refused("six-wrong-order",()=>ordered(roles.slice().reverse().map(role=>({role}))));
 const flat={path:"/fixed/owner-controls/predecessor-source/source-report.json",blob_sha:"a".repeat(40),bytes:57,sha256:"b".repeat(64)},flatCheck=v=>need(equal(v,flat),"original whole flat4 report pin");
 flatCheck({...flat});refused("obsolete-nested-identity",()=>flatCheck({path:flat.path,identity:{blob_sha:flat.blob_sha,bytes:flat.bytes,sha256:flat.sha256}}));refused("flat4-wrong-original-path",()=>flatCheck({...flat,path:flat.path+".wrong"}));
 refused("changed-root-tail-byte",()=>need(raw(C.coordinator).endsWith(raw(S.root_bounded_tail)+" "),"fixed whole bounded tail"));
 const readback=[...cache.values()].map(v=>({identity:v.identity,paths:v.paths.slice().sort()})).sort((a,b)=>a.identity.blob_sha.localeCompare(b.identity.blob_sha));
 return {schema:"heptatorch.float32-owner.complete-seven-native-hosted-review.v1",status:"PASS_WHOLE_SOURCE_DERIVATIONS_AND_INTERFACES_ONLY",input:inputPin,current_workflow:C.workflow,current_checkout:C.checkout,fixed_baseline:I.baseline,checks,check_count:checks.length,complete_literal_routes:routeResults,complete_literal_route_count:routeResults.length,complete_literal_groups:routeResults.reduce((n,r)=>n+r.literal_groups,0),complete_independent_interface_peer:{READY:peerReadyPin,reviewer:peerReady.reviewer,input:peerReady.review_input,finding:peerReady.complete_finding,full_recomputed_result:peerResult,all_recomputed_bytes_equal:true},hosted_rejection_controls:refusals,hosted_rejection_count:refusals.length,complete_whole_readbacks:readback,complete_unique_whole_bodies:readback.length,complete_unique_whole_bytes:readback.reduce((n,r)=>n+r.identity.bytes,0),required_actual_SOURCE:checkout.current_float32_source_contract,original_native_population:I.expected.original_numeric,additional_native_population:I.expected.additional_native,whole_read_claim:"Only the listed complete source/proof/peer objects were read. Current1247 and original1115 runtime registry bodies require same-job whole3ID checks and actual441-Python compilation per checkout. No old aggregate/log/archive was read.",actual_hosted_JavaScript:true,actual_CPython:false,actual_Bash:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false,old_failures_reclassified:false,actual_execution_still_required:true};
}
