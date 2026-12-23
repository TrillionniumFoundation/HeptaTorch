"use strict";
// Reproduce the complete immutable-source review; read(pin) must return whole UTF-8.
// This checker executes JavaScript only. It neither compiles nor executes Python.
async function verifyCommon126Repair(H, read, M) {
 const checks=Object.create(null), cache=new Map(), known=new Map(), bodies=new Map(), FIELDS=["path","blob_sha","bytes","sha256"];
 const count=(label)=>{checks[label]=(checks[label]||0)+1;};
 function need(ok,label){if(!ok)throw Error("common126 review: "+label);count(label);}
 const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 function canon(x){if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";if(object(x))return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";return JSON.stringify(x);}
 const equal=(a,b)=>canon(a)===canon(b);
 const pin=x=>Object.fromEntries(FIELDS.map(k=>[k,x[k]]));
 const identity=x=>Object.fromEntries(FIELDS.slice(1).map(k=>[k,x[k]]));
 function checkPin(p){need(object(p)&&Object.keys(p).sort().join(",")===FIELDS.slice().sort().join(",")&&typeof p.path==="string"&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=3145728,"four-field bounded physical blob");}
 async function raw(p){checkPin(p);need(p.bytes<=1048576,"review reads only bounded physical blobs");let v=cache.get(p.blob_sha);if(v===undefined){v=await read(p);const got=typeof v==="string"?H.identity(v):null;need(got!==null&&equal(got,identity(p)),"whole body three identities");cache.set(p.blob_sha,v);known.set(p.blob_sha,got);}else need(equal(known.get(p.blob_sha),identity(p)),"repeated complete body identity");bodies.set(p.path+"@"+p.blob_sha,p);return v;}
 async function json(p){return JSON.parse(await raw(p));}
 function allPins(x,visit){if(Array.isArray(x)){for(const v of x)allPins(v,visit);}else if(object(x)){if(FIELDS.every(k=>Object.hasOwn(x,k)))visit(x);for(const v of Object.values(x))allPins(v,visit);}}
 function funcs(source){const lines=source.split("\n"), out={};for(let i=0;i<lines.length;i++){const m=lines[i].match(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/);if(!m)continue;let end=i+1;while(end<lines.length&&(!lines[end].trim()||/^[ \t]/.test(lines[end])))end++;while(end>i+1&&!lines[end-1].trim())end--;need(!Object.hasOwn(out,m[1]),"one complete top-level function per name");out[m[1]]=lines.slice(i,end).join("\n")+"\n";}return out;}
 function pyJSON(source,name){const prefix=name+" = json.loads(";const lines=source.split("\n").map(x=>x.trim()).filter(x=>x.startsWith(prefix));need(lines.length===1&&lines[0].endsWith(")"),"one complete pinned Python JSON constant");return JSON.parse(JSON.parse(lines[0].slice(prefix.length,-1)));}
 function embedded(wf){const lines=wf.split("\n"), out=[];for(let i=0;i<lines.length;i++)if(lines[i]==="          python3.12 -I -S -B - <<'PY'"){let j=i+1;while(j<lines.length&&lines[j]!=="          PY")j++;need(j<lines.length&&lines.slice(i+1,j).every(x=>x.startsWith("          ")),"whole workflow Python heredoc");out.push(lines.slice(i+1,j).map(x=>x.slice(10)).join("\n")+"\n");i=j;}return out;}
 function roleList(wf){const start=wf.indexOf("receipt=emit_complete_or_index(directory,("),end=wf.indexOf(")),sys.stdout.buffer)",start);need(start>=0&&end>start,"whole original emitter role declaration");const rows=[...wf.slice(start,end+1).matchAll(/\("([^"]+)","([^"]+)"\)/g)].map(m=>({role:m[1],path:m[2]}));need(rows.length===new Set(rows.map(x=>x.role)).size,"unique complete emitter roles");return rows;}
 function replay(before,after,edits){need(/^[\x00-\x7f]*$/.test(before)&&/^[\x00-\x7f]*$/.test(after),"literal byte offsets are exact ASCII");let value=before;for(const e of edits){const at=e.offset_in_current_before_bytes;need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&Number.isSafeInteger(at)&&at>=0&&e.offset_in_current_after_bytes===at&&value.slice(at,at+e.before.length)===e.before&&value.split(e.before).length===2,"complete unique forward literal");value=value.slice(0,at)+e.after+value.slice(at+e.before.length);}need(value===after,"whole forward endpoint");for(const e of edits.slice().reverse()){const at=e.offset_in_current_after_bytes;need(value.slice(at,at+e.after.length)===e.after,"complete reverse literal");value=value.slice(0,at)+e.before+value.slice(at+e.after.length);}need(value===before,"whole inverse endpoint");}
 need(M.schema==="heptatorch.logical-tracked.common126.hosted-review-inputs.v1","fixed review schema");
 need(M.original_files.length===24&&M.changed_files.length===12&&M.route_proofs.length===12,"complete original changed and route populations");
 const R=await json(M.original_READY), original={}, current={};
 for(const p of M.original_files){need(!original[p.path],"one original publication path");original[p.path]=p;current[p.path]=p;await raw(p);}
 need(equal(R.publication.files.map(x=>x.after),M.original_files),"all original READY payload pins");
 for(const row of M.changed_files){need(equal(original[row.before.path],row.before)&&row.before.path===row.after.path,"exact current-path replacement before pin");current[row.after.path]=row.after;await raw(row.after);}
 const P=M.prefix,W=".github/workflows/hia-public-logical-tracked-common-source.yml";
 const I=await json(current[P+"pipeline-source-input.json"]), I0=await json(original[P+"pipeline-source-input.json"]);
 const F=await json(current[P+"fixture-input.json"]), F0=await json(original[P+"fixture-input.json"]);
 const registry=new Map(I.files.map(x=>[x.path,x])), oldRegistry=new Map(I0.files.map(x=>[x.path,x]));
 need(registry.size===767&&I.complete_fixed_file_count===767&&I.complete_fixed_Python_file_count===300&&I.files.filter(x=>x.path.endsWith(".py")).length===300,"complete pipeline 767 and Python300");
 need(F.files.length===761&&F.complete_fixed_file_count===761&&F.complete_fixed_Python_file_count===298&&F.files.filter(x=>x.path.endsWith(".py")).length===298,"complete fixture761 and Python298");
 need(equal(I.files.map(x=>x.path),I0.files.map(x=>x.path))&&equal(F.files.map(x=>x.path),F0.files.map(x=>x.path)),"original physical path populations unchanged");
 for(const p of I.files)checkPin(p);
 for(const p of F.files)need(equal(registry.get(p.path),p),"complete fixture in exact pipeline registry");
 for(const row of M.changed_files)if(registry.has(row.after.path))need(equal(registry.get(row.after.path),row.after),"new operational pin in current registry");
 for(const tree of [I,F])allPins(tree,p=>{for(const row of M.changed_files)need(!(p.path===row.before.path&&p.blob_sha===row.before.blob_sha),"no stale changed operational identity in current input");});
 const pipeline=await raw(current[P+"pipeline_source_controls.py"]),admission=await raw(current[P+"source_admission.py"]);
 const input=await json(current[P+"source-admission-input.json"]);
 need(equal(pyJSON(pipeline,"FIXED"),I.fixed)&&equal(pyJSON(admission,"FIXED"),input.fixed),"all current Python FIXED objects match exact inputs");
 need(equal(I.program,current[P+"pipeline_source_controls.py"])&&equal(I.program_derivation,current[P+"pipeline-source-derivation.json"]),"current coordinator and its complete derivation");
 need(F.status==="HELD_SOURCE_ONLY_NO_REVIEWED_CURRENT_BUILD_ACTIVATION"&&F.source_only===true&&F.native_execution_enabled===false&&input.source_only===true&&input.native_execution_enabled===false,"common native HELD remains explicit");
 for(const k of ["actual_logical_composition_SOURCE_gate","actual_tracked_common_SOURCE_gate","actual_tracked_common_build","actual_native_admission","actual_current_native_suite_binding","numerical_bundle"])need(F[k]===null,"absent common activation evidence remains absent");
 const routes=[];let literals=0,appended=0;
 for(const p of M.route_proofs){const proof=await json(p),before=await raw(proof.before),after=await raw(proof.after);replay(before,after,proof.ordered_literal_edits);let oldCount=proof.ordered_literal_edits.length;
   if(original[p.path]){const old=await json(original[p.path]);need(equal(proof.before,old.before)&&equal(proof.ordered_literal_edits.slice(0,old.ordered_literal_edits.length),old.ordered_literal_edits),"every original ordered literal is retained");need(equal(current[proof.after.path],proof.after),"complete current derived endpoint");oldCount=old.ordered_literal_edits.length;}
   literals+=proof.ordered_literal_edits.length;appended+=proof.ordered_literal_edits.length-oldCount;
   routes.push({proof:p,before:proof.before,after:proof.after,literals:proof.ordered_literal_edits.length,original_literals:oldCount,complete_forward:true,complete_reverse:true});
 }
 need(routes.length===12&&literals===193&&appended===48,"all twelve complete routes and193 literals with48 appended");
 const fp=await json(current[P+"fixture-derivation.json"]),oldF64=await json(fp.before);
 need(oldF64.files.length===483&&equal(F.files.slice(0,483),oldF64.files),"whole original F64 fixture483 prefix preserved");
 const codeRouteOrder=["prepare_proof","build_proof","gate_proof","fixture_proof","portable_proof","probe_composer_proof","source_admission_proof","construction_proof","source_admission_input_proof"];
 const codeCounts=[];for(const k of codeRouteOrder)codeCounts.push((await json(I.fixed[k])).ordered_literal_edits.length);
 need(equal(codeCounts,[5,10,8,20,1,1,9,6,3])&&codeCounts.reduce((a,b)=>a+b,0)===63,"same nine complete code and fixture routes now63 literals");
 need(I.scope.complete_code_fixture_literal_routes===63&&I.scope.complete_code_fixture_routes===9,"current input scope equals the actual code and fixture route totals");
 const census=await json(M.descriptor_census), source={};
 need(equal(pyJSON(admission,"ANCESTOR_DESCRIPTOR_SOURCES"),M.source_containers),"all five immutable allowlist sources exactly fixed in code");
 for(const [role,p] of Object.entries(M.source_containers)){need(equal(registry.get(p.path),p)&&equal(oldRegistry.get(p.path),p),"unchanged exact descriptor-container registry pin");source[role]=await json(p);}
 const aliases=[],counts={};let positions=0;
 function selected(role,pointer,d,extra){positions++;need(object(d)&&equal(Object.keys(d).sort(),FIELDS.concat(extra).sort()),"exact source descriptor field set");checkPin(pin(d));if(extra.length){aliases.push({source_role:role,json_pointer:pointer,descriptor:d});counts[role]=(counts[role]||0)+1;}}
 selected("numerical_bundle","/original_function_provider_unit58",source.numerical_bundle.original_function_provider_unit58,["role"]);
 selected("numerical_bundle","/proposed_new_provider_unit57",source.numerical_bundle.proposed_new_provider_unit57,["name"]);
 const units=source.export_units.complete_units,prior=source.portable_parent_units.complete_units;
 need(units.length===64&&prior.length===64&&new Set(units.map(x=>x.name)).size===64&&equal(units.map(x=>x.name),prior.map(x=>x.name)),"whole export and portable-parent64 populations");
 for(let i=0;i<64;i++){for(const population of ["base","typed_parent","mean_parent","parent_union","candidate"]){const d=units[i][population],extra=Object.keys(d).length===4?[]:["name"];if(extra.length)need(d.name===units[i].name,"complete export unit metadata names");selected("export_units","/complete_units/"+i+"/"+population,d,extra);}const d=prior[i].candidate,extra=Object.keys(d).length===4?[]:["name"];if(extra.length)need(d.name===prior[i].name,"complete portable-parent metadata names");selected("portable_parent_units","/complete_units/"+i+"/candidate",d,extra);}
 need(source.base_contract.probe.before===null,"original probe before-null metadata");
 selected("base_contract","/probe",source.base_contract.probe,["before"]);
 const pm=source.aggregate_parts;need(pm.complete_ordered_parts.length===7&&equal(pm.whole,source.base_contract.complete_plan_identity)&&pm.complete_original_bytes_verified===true&&pm.logical_aggregate_GET_permitted===false,"original seven-part aggregate contract");
 let offset=0,aggregate="";for(let i=0;i<7;i++){const d=pm.complete_ordered_parts[i];need(Number.isSafeInteger(d.ordinal)&&Number.isSafeInteger(d.start)&&Number.isSafeInteger(d.end_exclusive)&&d.ordinal===i&&d.start===offset&&d.end_exclusive-d.start===d.bytes,"whole original part offsets and ordinals");selected("aggregate_parts","/complete_ordered_parts/"+i,d,["ordinal","start","end_exclusive"]);aggregate+=await raw(pin(d));offset=d.end_exclusive;}
 need(offset===4555762&&equal(H.identity(aggregate),identity(pm.whole)),"complete original aggregate from physical parts only");
 need(positions===394&&aliases.length===358&&equal(counts,{numerical_bundle:2,export_units:293,portable_parent_units:55,base_contract:1,aggregate_parts:7}),"complete closed descriptor position census");
 const groups=new Map();for(const a of aliases){const key=a.descriptor.path;if(!groups.has(key))groups.set(key,{descriptor:a.descriptor,canonical_pin:pin(a.descriptor),provenance:[]});const g=groups.get(key);need(equal(g.descriptor,a.descriptor),"all duplicate aliases retain one exact complete object");g.provenance.push({source_role:a.source_role,json_pointer:a.json_pointer});}
 const ordered=[...groups.values()].sort((a,b)=>a.descriptor.path<b.descriptor.path?-1:1);
 need(groups.size===73&&equal(census.bindings,ordered)&&equal(M.descriptor_body_inputs,ordered.map(x=>x.canonical_pin)),"all73 full objects and358 explicit JSON paths equal published census");
 let totalBodyBytes=0,metadataFields=0,integerMetadataFields=0;
 for(const row of ordered){const p=row.canonical_pin;need(equal(registry.get(p.path),p)&&equal(oldRegistry.get(p.path),p),"exact unchanged original descriptor physical input");await raw(p);totalBodyBytes+=p.bytes;for(const k of Object.keys(row.descriptor).filter(k=>!FIELDS.includes(k))){metadataFields++;if(Number.isSafeInteger(row.descriptor[k]))integerMetadataFields++;}}
 need(totalBodyBytes===18847124&&metadataFields===87&&integerMetadataFields===21,"all73 complete bodies and87 metadata fields");
 need(census.selected_consumer_positions===394&&census.decorated_descriptor_occurrences===358&&census.canonical_descriptor_occurrences===36&&census.duplicate_aliases===285&&census.source_body_bytes===totalBodyBytes,"census totals and explicit scope");
 const ancestorRegions=[];for(const p of M.ancestor_programs){need(equal(registry.get(p.path),p)&&equal(oldRegistry.get(p.path),p)&&!M.changed_files.some(r=>r.after.path===p.path),"complete original ancestor program unchanged");const src=await raw(p);for(const [name,body] of Object.entries(funcs(src)))ancestorRegions.push({source:p,name,identity:H.identity(body)});}
 const preserved=[];
 for(const [file,except] of [["source_admission.py",new Set(["verify_union"])],["pipeline_source_controls.py",new Set(["run","main"])]]){const before=funcs(await raw(original[P+file])),after=funcs(await raw(current[P+file]));for(const [name,body] of Object.entries(before))if(!except.has(name)){need(after[name]===body,"unchanged complete common helper function");preserved.push({path:P+file,name,identity:H.identity(body)});}}
 const failure=await json(M.failure_analysis);
 for(const [file,key] of [["source_admission.py","source_admission_read"],["pipeline_source_controls.py","pipeline_read"]]){const a=await raw(original[P+file]),b=await raw(current[P+file]),id=failure.strict_read_regions_unchanged[key],s=a.indexOf("    def read(pin):\n"),t=b.indexOf("    def read(pin):\n");need(s>=0&&t>=0&&a.slice(s,s+id.bytes)===b.slice(t,t+id.bytes)&&equal(H.identity(a.slice(s,s+id.bytes)),id),"whole strict nested source reader byte identity preserved");preserved.push({path:P+file,name:"nested read",identity:id});}
 for(const name of ["prepare.py","build.py","gate.py","owners_probe.hepta","construction.json"]){need(equal(current[P+name],original[P+name]),"complete native-entry or HIA-construction file unchanged");await raw(current[P+name]);}
 const wf0=await raw(original[W]),wf=await raw(current[W]),py0=embedded(wf0),py=embedded(wf);
 need(py0.length===3&&py.length===3,"all three complete original workflow Python programs");
 for(let i=0;i<3;i++){const oldFuncs=funcs(py0[i]),newFuncs=funcs(py[i]);for(const [name,body] of Object.entries(oldFuncs)){need(newFuncs[name]===body,"unchanged whole workflow helper or emitter function");preserved.push({path:W,heredoc:i,name,identity:H.identity(body)});}}
 const oldRoles=roleList(wf0),newRoles=roleList(wf);
 need(oldRoles.length===29&&newRoles.length===30&&equal(newRoles.filter(r=>r.role!=="complete-ancestor-descriptor-controls"),oldRoles),"thirty roles add only the complete descriptor control report");
 need(newRoles.find(r=>r.role==="complete-ancestor-descriptor-controls").path==="controls/complete-ancestor-descriptor-controls.json","exact new diagnostic report path");
 need(wf.includes("LIMIT=2*1024*1024")||wf.includes("LIMIT = 2 * 1024 * 1024")||wf.includes("LIMIT=2097152")||wf.includes("LIMIT = 2097152"),"original bounded console budget retained");
 const closure=await json(M.physical_closure);need(equal(closure.base,M.immutable_base)&&closure.rows.length===769,"complete current-tree closure declaration");
 const checkout=new Map([...I.files.map(p=>[p.path,p]),[current[P+"pipeline-source-input.json"].path,current[P+"pipeline-source-input.json"]],[W,current[W]]]);
 const seen=new Set();let replaced=0;
 for(const row of closure.rows){need(!seen.has(row.pin.path)&&equal(checkout.get(row.pin.path),row.pin),"every current checkout binding exactly once");seen.add(row.pin.path);const priorPin=oldRegistry.get(row.pin.path)||original[row.pin.path];need(equal(row.before,priorPin)&&row.current_tree_entry.type==="blob"&&row.current_tree_entry.mode==="100644"&&row.current_tree_entry.sha===priorPin.blob_sha,"whole-tree entry matches exact before binding");need(row.candidate_replacement===!equal(row.before,row.pin),"explicit current-tree replacement classification");if(row.candidate_replacement)replaced++;}
 need(checkout.size===769&&seen.size===769&&replaced===10&&closure.candidate_replacements===10&&closure.unchanged_paths===759,"all769 current-tree paths and10 replacements");
 const cap=await json(M.actual126_capture);need(cap.run===51453006364&&cap.job===158998921645&&cap.head==="c161296827cdd66a452552b4f0469f70c38dc585"&&cap.original_run_conclusion==="failure"&&cap.original_job_conclusion==="failure","original actual126 failure remains failed");
 const reconstructed={};for(const kind of ["terminal","wrapper"]){let value="",offset=0;for(let i=0;i<cap[kind].parts.length;i++){const part=cap[kind].parts[i];need(part.ordinal===i&&part.byte_offset===offset,"complete original diagnostic part ordering");value+=await raw(part.pin);offset+=part.pin.bytes;}need(equal(H.identity(value),cap[kind].identity),"whole original diagnostic aggregate identity");reconstructed[kind]=value;}
 const decoderOriginal=await raw(M.actual126_decoder),marker=M.decoder_marker_only_derivation;
 need(decoderOriginal.split(marker.before).length===2,"single fixed marker-only decoder derivation");
 const decoderRaw=decoderOriginal.replace(marker.before,marker.after);
 const decoder=Function(decoderRaw+";return createStoppedDiagnosticSourceDecoder")()(H);
 const decoded=decoder.decode(reconstructed.terminal,cap.terminal.identity,oldRoles.map(x=>x.role));
 need(decoded.complete_count===16&&decoded.index_only_count===2&&decoded.missing_count===11&&decoded.console_limit===2097152&&decoded.protocol_bytes===460678,"strict original126 complete INDEX and missing scope");
 for(const [role,key] of [["common-stderr","complete_original_stderr"],["common-report","complete_original_common_report"]]){const row=decoded.rows.find(x=>x.role===role);need(row.mode==="complete"&&row.raw===failure[key].raw&&equal(row.identity,failure[key].identity),"complete original failure bytes retained in new analysis");}
 const failReport=decoder.parseBody(failure.complete_original_common_report.raw).value;
 need(failReport.status==="FAIL"&&failReport.actual_native===false&&failReport.complete_failure.endsWith("ValueError: exact bound source input\n"),"actual126 error and native scope unchanged");
 need(failure.complete_original_stderr.raw.includes("read(N[key])")&&equal(failure.first_request.descriptor,source.numerical_bundle.original_function_provider_unit58),"observed failure links to exact immutable descriptor");
 const report={
   schema:"heptatorch.logical-tracked.common126.hosted-review.v1",
   status:"PASS_COMPLETE_HOSTED_SOURCE_REVIEW_PENDING_ACTUAL_CPYTHON_SOURCE",
   check_instances:Object.values(checks).reduce((a,b)=>a+b,0),check_labels:Object.keys(checks).length,checks,
   exact_routes:routes,complete_route_count:12,complete_literal_edits:193,appended_literal_edits:48,
   code_fixture_route_count:9,code_fixture_literal_edits:63,code_fixture_literal_vector:codeCounts,
   original_ancestor_function_regions:ancestorRegions,unchanged_common_and_workflow_regions:preserved,
   complete_descriptor_census:M.descriptor_census,descriptor_containers:5,selected_consumer_positions:394,
   decorated_descriptor_occurrences:358,unique_full_descriptors:73,duplicate_aliases:285,
   complete_descriptor_body_bytes:totalBodyBytes,metadata_fields:87,integer_metadata_fields:21,
   required_future_CPython_controls:{groups:12,positive_full_descriptors:73,total_refusal_cases:646,strict_original_refusals:73,mutated_before_delegation:569,canonical_unknown_refusals:4,actual_execution_performed_by_this_checker:false},
   current_tree_closure:M.physical_closure,checkout_paths:769,replacement_checkout_paths:10,pipeline_inputs:767,pipeline_Python:300,fixture_inputs:761,fixture_Python:298,
   original_fixture_prefix:483,original_parent_routes:256,original_export_population_routes:320,
   workflow_heredocs:3,emitter_roles:30,console_limit:2097152,
   actual126:{capture:M.actual126_capture,complete_count:16,index_only_count:2,missing_count:11,failure_status:"FAIL",index_body_reads:0,strict_decoder_marker_only:true,strict_decoder_derived_identity:H.identity(decoderRaw)},
   complete_unique_blob_bodies:cache.size,complete_distinct_path_identity_pairs:bodies.size,
   complete_read_pins:[...bodies.values()].sort((a,b)=>(a.path+"@"+a.blob_sha)<(b.path+"@"+b.blob_sha)?-1:1),
   scope:{hosted_JavaScript:true,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,Python_compilation_claimed:false,numerical_qualification:false,full_PyTorch_qualification:false,native_HELD:true,ref_changes:false,logs_or_artifact_GETs:false}
 };
 return report;
}
