function reviewCumsum224FiniteSource(I,R,U,G){
"use strict";
const checks=[],body_bindings=[],function_findings=[];let n=0;
function need(v,label,detail){const r={i:++n,label,pass:!!v};if(detail!==undefined)r.detail=detail;checks.push(r);if(!v){const e=new Error("cumsum224 independent SOURCE: "+label);e.complete_checks=checks;e.complete_function_findings=function_findings;throw e;}}
function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function bind(raw,p,label){const q=id(raw);need(q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256,label);return q;}
const Q=JSON.parse(R[I.ready.blob_sha]),roster=JSON.parse(R[I.roster.blob_sha]),A=JSON.parse(R[Q.author_review.input.blob_sha]);
function src(role){const p=A.sources[role];need(p&&typeof R[p.blob_sha]==="string","whole declared role "+role);return R[p.blob_sha];}
function py(name){return src("production/"+name);}
function J(name){return JSON.parse(py(name));}
need(I.schema==="heptatorch.cumsum224.finite-peer-input.v1"&&I.scope==="SOURCE_ONLY","exact independent finite SOURCE scope");
for(const p of I.physical_sources)bind(R[p.blob_sha],p,"complete physical source "+p.blob_sha);
need(roster.files.length===52&&Q.publication.body_paths===52&&Q.publication.total_paths_including_ready_and_roster===54,"complete fixed publication population");
need(new Set(roster.files.map(x=>x.path)).size===52,"unique complete body paths");
for(const row of roster.files){const actual=bind(R[row.blob_sha],row,"complete publication body "+row.path);body_bindings.push({path:row.path,role:row.role,identity:actual});}
const production=roster.files.filter(x=>x.role==="production");
need(production.length===27&&production.filter(x=>x.path.startsWith(Q.namespace+"/")).length===26,"26 new namespace bodies and exactly one existing workflow");
need(production.filter(x=>!x.path.startsWith(Q.namespace+"/")).length===1&&production.find(x=>!x.path.startsWith(Q.namespace+"/")).path===".github/workflows/hia-main3908-exp-native.yml","only existing production path is fixed workflow");
const C=J("contract.json"),L=J("source-lineage.json"),D=J("population.json"),V=J("population-inverse.json"),routes=J("source-routes.json");
need(C.execution_enabled===true&&C.current_native_image===null&&Object.values(C.qualification).every(x=>x===false),"execution eligibility carries no actual qualification");
need(C.HIA_source_modified===false&&C.tracked_AD_guard_status===7&&C.cumsum_autograd_qualified===false&&C.explicit_dtype_or_out_qualified===false,"no HIA/AD/type/out boundary expansion");
need(eq(C.population_counts,{cases:224,cumsum_calls:224,accepted:212,axis_errors:12,input_elements:2364,reference_snapshots:660}),"exact complete census");
need(eq(C.comparison,{exact_logical_words:true,all_public_metadata:true,input_and_RNG_unchanged:true,fresh_Tensor_Storage_Version:true,result_survives_input_release:true,axis_errors:12}),"all original numerical identity and lifecycle predicates retained");
need(C.member_raw_limit===16777216&&C.window_raw_limit===67108864&&C.original_limits_preserved.owner_expanded_bytes===67108864&&C.original_limits_preserved.frame_body_bytes===1048576,"original byte and Owner limits unchanged");
need(C.original_limits_preserved.frame_deadline_seconds===120&&C.original_limits_preserved.population_group_deadline_seconds===1200&&C.pure_readback_timeout_seconds===3600,"original frame and population timing plus complete paired reader outer deadline");
const parent=JSON.parse(src("context/original597-contract"));
need(eq(C.original_inputs,parent.original_inputs)&&Object.keys(C.original_inputs).length===100,"complete100 dependency pins exact from fixed original597 contract");
need(eq(C.native_contract,parent.native_contract)&&eq(C.application_contract,parent.application_contract)&&eq(C.source,parent.source),"same complete current64 source and native/application contracts");
need(eq(C.native_gate_activation.complete_original_activation_record,parent.native_gate_activation.complete_original_activation_record),"entire activation source receipt provenance preserved");
let edits=0;const last=new Map;
for(const row of L.complete_text_derivations){
 bind(row.complete_before,row.before,"whole lineage before "+row.path);bind(row.complete_after,row.after,"whole lineage after "+row.path);
 if(last.has(row.path))need(last.get(row.path)===row.complete_before,"same-path intermediate before exactly previous after");
 let out=row.complete_before;
 for(const e of row.edits){need(Number.isSafeInteger(e.character_offset)&&e.character_offset>=0&&out.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"exact ordered forward edit "+row.path);out=out.slice(0,e.character_offset)+e.after+out.slice(e.character_offset+e.before.length);edits++;}
 need(out===row.complete_after,"entire forward exact "+row.path);
 for(const e of [...row.edits].reverse()){need(out.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact inverse span "+row.path);out=out.slice(0,e.character_offset)+e.before+out.slice(e.character_offset+e.after.length);}
 need(out===row.complete_before,"entire reverse exact "+row.path);last.set(row.path,row.complete_after);
}
need(L.complete_text_derivations.length===17&&edits===65,"complete17 source layers and65 edits");
for(const [path,raw] of last)need(raw===py(path.slice(Q.namespace.length+1)),"final lineage after equals installed body "+path);
const unchanged=["engine.py","wire.py","observer.py","private_reference.py","reference_preparation.py","binding.py"];
for(const name of unchanged){const d=L.complete_text_derivations.find(x=>x.path===Q.namespace+"/"+name);need(d.edits.length===0&&d.complete_before===py(name)&&d.complete_after===py(name),"whole original unchanged "+name);}
for(const [name,item] of Object.entries(L.complete_new_sources))need(item.complete_raw===py(name),"whole declared new body "+name);
function def(raw,name){
 const start=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!start,"whole function found "+name);
 const rest=raw.slice(start.index),next=/\n(?:def |class |if __name__)/.exec(rest.slice(1));
 return next?rest.slice(0,next.index+2):rest;
}
for(const [file,name] of [["sessions.py","session_classes"],["resources.py","resources"]]){
 const d=L.complete_text_derivations.find(x=>x.path===Q.namespace+"/"+file);
 need(def(d.complete_before,name).trimEnd()===def(d.complete_after,name).trimEnd(),"complete original function retained "+file+"/"+name);
}
const pop=D.cases;need(pop.length===224&&V.mappings.length===224,"whole224 specifications and source spans");
const ranks={},dtypes={},census={cases:0,cumsum_calls:0,accepted:0,axis_errors:0,input_elements:0,reference_snapshots:0},spans=[];
for(let i=0;i<224;i++){
 const s=pop[i],m=V.mappings[i],raw=py("population.json").slice(m.derived.character_offset,m.derived.character_offset+m.derived.bytes);
 const h=U.identity(raw),rank=s.shape.length,num=s.shape.reduce((a,b)=>a*b,1);
 need(m.index===i&&s.index===i&&m.name===s.name&&h.bytes===m.source.bytes&&h.sha256===m.source.sha256&&h.bytes===m.derived.bytes&&h.sha256===m.derived.sha256&&eq(JSON.parse(raw),s),"entire original case bytes and types "+i);
 need(s.requires_grad===false&&Number.isInteger(s.dtype)&&[0,2,4].includes(s.dtype)&&Number.isInteger(s.dim)&&s.expected_error===!(s.dim>=-Math.max(rank,1)&&s.dim<Math.max(rank,1)),"original dtype rank and axis outcome "+i);
 spans.push(raw);ranks[rank]=(ranks[rank]||0)+1;dtypes[s.dtype]=(dtypes[s.dtype]||0)+1;
 census.cases++;census.cumsum_calls++;census.input_elements+=num;census.accepted+=+!s.expected_error;census.axis_errors+=+s.expected_error;census.reference_snapshots+=2+ +!s.expected_error;
}
need(eq(census,C.population_counts)&&eq(ranks,{0:30,1:106,2:32,3:26,4:12,5:12,8:6})&&eq(dtypes,{0:106,2:12,4:106}),"whole population/ranks/dtypes recomputed");
let original="",used=0;
for(const p of V.inverse_parts){
 if(p.kind==="literal"){need(p.character_offset===original.length&&p.byte_offset===original.length,"exact historical literal offset");original+=p.complete_raw;}
 else{need(p.kind==="derived-spec"&&p.index===used&&V.mappings[used].source.character_offset===original.length,"exact historical spec offset");original+=spans[used++];}
}
need(used===224,"all224 inverse operands");bind(original,A.original_reference,"complete historical reference inverse without reading old payload");
need(D.provenance.original_outer_cases_document_recovered===false&&C.historical_population_identity_recreated===false&&C.historical_reference_result_reused_for_current_values===false,"missing outer envelope not fabricated; old numeric results not current expected values");
const engine=py("engine.py"),wire=py("wire.py"),observe=py("observations.py"),ref=py("reference.py"),run=py("run.py"),read=py("read.py"),common=py("common.py"),check=py("check_source.py"),guard=py("source_guard.py");
const semantic=[
["whole original engine",engine,["self.expected(reference[\"result\"])","self.tensor(source),(before,identity)","[True,True,True]","self.release(source)","self.tensor(result),(actual,result_identity)","self.release(result)","self.one(63,generator)[\"payload\"],rng","status,expected_status","rows,[]"]],
["strict original wire",wire,["assert len(body) <= MIB","if status:","assert count == 0 and len(raw) == 32","assert at == len(raw)"]],
["fresh exact Torch",def(ref,"observe"),["torch.frombuffer(bytearray(bytes.fromhex(spec[\"storage_hex\"])),dtype=dtype).clone()","torch.as_strided(backing,spec[\"shape\"],spec[\"strides\"],spec[\"storage_offset\"])","torch.cumsum(source,dim=spec[\"dim\"])","warnings.simplefilter(\"always\")","before==after and warning_rows==[]","error[\"type\"]==\"IndexError\"","bytes(torch.get_rng_state().tolist())==rng"]],
["fresh reference per-case durable EOF",def(ref,"main"),["private.begin(env,out,__file__)","original.observe","identity=C.write(out/name,raw)","result[\"rows\"].append","private.finish(state)","snapshots==660 and accepted==212"]],
["current64 complete admission",def(common,"binding"),["A.admit(env[\"producer\"],gate,base,upstream,context,env[\"app_config\"])","bound[\"units_per_cold\"]==64","bound[\"Owner_imports\"]==21","bound[\"actual_ELF_relocation_rows_bound_per_cold\"]==32729","bound[\"strict_global_relocation_limit\"]==32768","bound[\"runtime_compiler_linker_children\"]==130","bound[\"fresh_linker_children\"]==8"]],
["strict original process custody",def(common,"check_process"),["saved[\"exit_code\"]==0","saved[\"stdout_EOF\"] is True and saved[\"stderr_EOF\"] is True","saved[\"cleanup_errors\"]==[]","saved[\"running_descendants_after_cleanup\"]==[]","data==b\"\""]],
["complete actual224 loop",def(observe,"run_side"),["for index,spec in enumerate(fixed[\"cases\"]):","execute_case(loaded,current,where,row,spec,False,env[\"inputs\"].bind)","pin=save_bounded(env,where/\"observation.json\",saved)","report[\"rows\"].append","report[\"completed_census\"]==population.EXPECTED","report[\"failures\"]==[]"]],
["complete same Owner replay",def(observe,"read_side"),["execute_case(loaded,current,where,fixed[\"case\"](index),fixed[\"cases\"][index],True,case_inputs.bind)","C.canonical(observed)==C.canonical(saved)","case_inputs.finish()","totals==report[\"counts\"]","C.canonical(actual)==C.canonical(wanted)","all_case_inputs_rechecked_after_complete_population=True"]],
["all actual stage prerequisites",def(run,"main"),["invoke(\"fresh-complete-source\"","reference_preparation.read(env,private_path)","invoke(reference_record[\"name\"]","for side in (\"a\",\"b\"):","invoke(\"complete-pure-readback\"","cases_both_images\"]==448","axis_errors_both_images\"]==24","inventory.build(env,out)"]],
["entire independent saved reader",def(read,"main"),["sys.addaudithook(audit)","source_gate.recorded_inputs(env,attempt[\"complete_inputs\"])","[row[\"side\"] for row in attempt[\"native_phases\"]]==[\"a\",\"b\"]","O.read_side(env","C.canonical(attempt[\"processes\"])==C.canonical(expected)","not forbidden and \"torch\" not in sys.modules"]],
["cold actual source binding",def(guard,"check"),["root=Path(bound[\"images\"][side][\"path\"]).parent","env[\"inputs\"].bind(root/name","data[at:at+len(body)]==body","actual_branch_instrumentation=False"]],
["future pure source checks",def(check,"main"),["sys.addaudithook(audit)","compile(raw,str(HERE/name),\"exec\",dont_inherit=True,optimize=0)","controls(fixed,routes","not forbidden and \"torch\" not in sys.modules","complete_inputs","C.save(output/\"report.json\",result)"]]
];
for(const [label,body,terms] of semantic){for(const term of terms)need(body.includes(term),label+" exact interface "+term);function_findings.push({label,complete_source_identity:id(body),required_interfaces:terms,conclusion:"SOURCE interface verified only; no Python/native execution."});}
const e=def(observe,"execute_case");need(e.indexOf("session.finish()")>e.indexOf("finally:")&&e.includes("saved[\"complete_error\"]=C.error(error)")&&e.includes("saved[\"complete_finish_error\"]=C.error(error)"),"primary and cleanup errors retained with original session finish");
const mainRun=def(run,"main");need(mainRun.indexOf('C.save(out/"attempt.json",attempt)')<mainRun.indexOf('invoke("complete-pure-readback"'),"complete pre-readback attempt persisted before mutable process list appends reader");
need(mainRun.includes('final["status"]="FAIL";final["numerical_qualified"]=False'),"inventory failure cannot preserve numerical PASS");
const controls=[...check.matchAll(/^\s+(?:accept|reject)\("([^"]+)"/gm)].map(x=>x[1]);
need(eq(controls,C.source_control_names)&&controls.length===24&&new Set(controls).size===24,"all24 future actual CPython models with exact names");
need(check.includes('engine.Observer(None)')&&check.includes('wire.parse(error+b"\\0")')&&check.includes('wire.parse(error[:-1])')&&check.includes("1797685553986579978"),"actual model functions include signed zero, wire EOF and unsafe-integer JSON fields");
const routeNames=routes.complete_bodies.map(x=>x.name);need(eq(routeNames,C.complete_route_names)&&routeNames.length===24,"full24 selected route census");
for(const row of routes.complete_bodies){const unit=src("unit/"+row.unit.path.split("/").pop());need(unit.slice(row.character_offset,row.character_offset+row.body_identity.bytes)===row.complete_body&&row.complete_body.split("\n")[0]===row.ABI_header,"complete current function and ABI "+row.name);}
const before=src("workflow/before"),after=src("workflow/after"),ed=JSON.parse(src("workflow/workflow-edits.json"));let w=before;
for(const x of ed.edits){need(w.slice(x.character_offset,x.character_offset+x.before.length)===x.before,"complete workflow edit before");w=w.slice(0,x.character_offset)+x.after+w.slice(x.character_offset+x.before.length);}
need(w===after&&ed.edits.length===12,"entire workflow after and12 exact edits");
for(const x of [...ed.edits].reverse()){need(w.slice(x.character_offset,x.character_offset+x.after.length)===x.after,"complete workflow edit inverse");w=w.slice(0,x.character_offset)+x.before+w.slice(x.character_offset+x.after.length);}
need(w===before,"entire497836-byte workflow before restored");
function maps(text){return [...text.matchAll(/^\s*pins = \{/gm)].map(m=>{let a=m.index+m[0].lastIndexOf("{"),level=0,quote=false,esc=false;for(let j=a;j<text.length;j++){const c=text[j];if(quote){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')quote=false;}else if(c==='"')quote=true;else if(c==="{")level++;else if(c==="}"&&!--level)return JSON.parse(text.slice(a,j+1));}throw Error("whole map closure");});}
const bm=maps(before),am=maps(after);need(eq(bm.map(x=>Object.keys(x).length),[886,898,135,5])&&eq(am.map(x=>Object.keys(x).length),[912,924,135,5]),"four complete workflow map populations");
for(let i=0;i<4;i++){const preserved=Object.fromEntries(Object.keys(bm[i]).map(k=>[k,am[i][k]]));need(eq(preserved,bm[i]),"every old complete pin preserved in map "+i);}
const WI=JSON.parse(src("workflow/workflow-input.json"));
for(let i=0;i<2;i++)for(const [path,pin] of Object.entries(WI.new_fixed_inputs))need(eq(am[i][path],pin),"new whole input present in both jobs "+i+" "+path);
function steps(text){return [...text.matchAll(/^      -(?: name:|\n        name:) "([^"]+)"/gm)].map(x=>x[1]);}
const bs=steps(before),as=steps(after);need(bs.length===33&&as.length===36,"all inline and split YAML step layouts counted");
const inserted=["Compile all cumsum224 sources and verify every exact original specification","Run all224 original cumsum cases with fresh fixed Torch on both admitted current64 images","Preserve all224 cumsum reference native Owner readback and failure files"];
need(eq(as.filter(x=>!inserted.includes(x)),bs.map(x=>x.replace("Bind all886 ","Bind all912 "))),"complete old step order unchanged except explicit pin-count title");
need(after.includes('needs: "source_controls"')&&after.includes("needs.source_controls.result == 'success'")&&after.includes("steps.cold.outcome == 'success'")&&after.includes("steps.source.outcome == 'success'")&&after.includes("steps.remaining13.outcome == 'success'"),"full existing source/cold/remaining13 dependency gates");
need(after.includes('if: "always() && steps.cumsum224.outcome != \'skipped\'"')&&after.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"complete attempted success/failure artifact persists with fixed upload");
need(after.includes("timeout-minutes: 60")&&after.includes("timeout-minutes: 360")&&after.includes('tools/current_runtime/main3908_public_cumsum224_v1/**'),"original outer deadlines plus new exact source trigger");
return {schema:"heptatorch.cumsum224.independent-finite-source-review.v1",status:"PASS_FINITE_SOURCE_NO_CONFIRMED_PRODUCTION_BLOCKER",checks_count:checks.length,complete_checks:checks,complete_publication_body_bindings:body_bindings,complete_function_interface_findings:function_findings,source_derivation_layers:17,source_edits:65,whole_original_functions_and_sources_preserved:true,all224_specifications_preserved:true,exact_population:census,rank_counts:ranks,dtype_counts:dtypes,historical_original_reference_inverse:id(original),workflow:{before:id(before),after:id(after),edits:12,old_steps:33,new_steps:36,complete_step_order:as,all_original_pin_values_unchanged:true},author6173_replay_required_separately:true,scope:{CPython_executed:false,native_executed:false,Torch_executed:false,old_gzip_or_actual_payload_read:false,current_numerical_qualified:false,autograd_qualified:false,explicit_dtype_or_out_qualified:false,refs_written:false},limitation:"Static complete-source/contract/interface review; actual compile, all224 fresh fixed-Torch observations and both current64 native populations remain pending."};
}