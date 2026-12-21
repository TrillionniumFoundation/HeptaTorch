async function reviewCumsum224Current64(input,readWholeRaw,U,G){
 const checks=[],reads=[],raws={};let count=0;
 function need(v,label,detail){const row={i:++count,label,pass:!!v};if(detail!==undefined)row.detail=detail;checks.push(row);if(!v){const e=new Error("cumsum224 SOURCE: "+label);e.complete_partial_checks=checks;throw e;}}
 function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
 function id(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
 function pin(raw,p,label){const a=id(raw);need(a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256,label);return a;}
 for(const [role,p] of Object.entries(input.sources)){const raw=await readWholeRaw({...p,role});need(typeof raw==="string","whole source text "+role);pin(raw,p,"whole source identity "+role);raws[role]=raw;reads.push({role,pin:p,whole_identity:id(raw)});}
 const raw=n=>raws["production/"+n],json=n=>JSON.parse(raw(n));
 const c=json("contract.json"),lineage=json("source-lineage.json"),routes=json("source-routes.json"),doc=json("population.json"),inv=json("population-inverse.json");
 need(input.schema==="heptatorch.main3908.public-cumsum224.complete-source-review-input.v1"&&input.source_only===true&&!input.CPython&&!input.Torch&&!input.native&&!input.prior_gzip_decode_requested,"explicit SOURCE execution scope");
 need(c.schema==="heptatorch.main3908.public-cumsum224.current64-contract.v1"&&c.execution_enabled===true&&c.current_native_image===null,"distinct current execution eligibility and no actual image assertion");
 same(c.population_counts,input.expected_population,"exact fixed census in contract");
 same(c.complete_route_names,input.expected_route_names,"all fixed route names");
 same(c.source_control_names,input.expected_future_CPython_control_names,"all fixed future CPython controls");
 need(c.historical_population_identity_recreated===false&&c.historical_reference_result_reused_for_current_values===false&&c.historical_numerical_qualification_inherited===false,"historical evidence is not current qualification");
 need(c.HIA_source_modified===false&&c.tracked_AD_guard_status===7&&!c.cumsum_autograd_qualified&&!c.explicit_dtype_or_out_qualified,"current tracked rejection not removed");
 for(const value of Object.values(c.qualification))need(value===false,"no SOURCE-derived numerical claim");
 const localNames=Object.keys(c.local_inputs);
 need(localNames.length===25&&localNames.filter(n=>n.endsWith(".py")).length===20,"all25 local files including20 Python sources");
 for(const name of localNames){const p=input.sources["production/"+name];need(p&&p.bytes===c.local_inputs[name].bytes&&p.sha256===c.local_inputs[name].sha256,"complete local contract "+name);}
 const parent=JSON.parse(raws["context/original597-contract"]);
 same(c.original_inputs,parent.original_inputs,"all100 original dependency pins retained");
 need(Object.keys(c.original_inputs).length===100&&Object.keys(c.recovered_inputs).length===0,"new population local, no unrelated old recovery path required");
 same(c.source,parent.source,"same current source");same(c.native_contract,parent.native_contract,"same full native contract");same(c.application_contract,parent.application_contract,"same application contract");
 same(c.native_gate_activation.complete_original_activation_record,parent.native_gate_activation.complete_original_activation_record,"whole actual prior activation provenance unchanged");
 need(c.native_gate_activation.same_job_complete_cumsum224_SOURCE_required===true&&c.native_gate_activation.independent_fixed_Torch_provenance_required===true&&c.native_gate_activation.both_complete_cold_images_required===true&&!c.native_gate_activation.per_case_source_or_numerical_sampling,"mandatory fresh SOURCE, fixed Torch and both whole images");
 for(const [name,key] of [["engine.py","original_engine"],["wire.py","original_wire"],["observer.py","original_observer"]])same(U.identity(raw(name)),c[key],"whole original "+name);
 const seenAfter=new Map(),initialBySHA=new Map(Object.values(input.sources).map(p=>[p.blob_sha,p]));
 let editCount=0;
 for(const d of lineage.complete_text_derivations){
   pin(d.complete_before,d.before,"complete before "+d.path);pin(d.complete_after,d.after,"complete after "+d.path);
   need(initialBySHA.has(d.before.blob_sha)||seenAfter.has(d.before.blob_sha),"before has a whole fixed SOURCE or earlier exact derivation "+d.path);
   let f=d.complete_before;for(const e of d.edits){need(Number.isSafeInteger(e.character_offset)&&e.character_offset>=0&&f.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"entire forward fragment "+d.path);f=f.slice(0,e.character_offset)+e.after+f.slice(e.character_offset+e.before.length);editCount++;}
   need(f===d.complete_after,"whole forward output "+d.path);
   for(const e of [...d.edits].reverse()){need(f.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"entire inverse fragment "+d.path);f=f.slice(0,e.character_offset)+e.before+f.slice(e.character_offset+e.after.length);}
   need(f===d.complete_before&&d.forward_exact===true&&d.inverse_exact===true,"whole original before restored "+d.path);seenAfter.set(d.after.blob_sha,d.complete_after);
 }
 for(const [name,p] of Object.entries(lineage.complete_candidate_sources)){pin(raw(name),p,"lineage candidate same final "+name);}
 for(const [name,v] of Object.entries(lineage.complete_new_sources)){need(v.complete_raw===raw(name),"whole new Python source "+name);pin(v.complete_raw,v.pin,"new body exact "+name);}
 const originalNames=["engine.py","wire.py","observer.py","private_reference.py","reference_preparation.py","binding.py"];
 for(const name of originalNames){const d=lineage.complete_text_derivations.find(d=>d.path===input.namespace+"/"+name);need(d&&d.edits.length===0&&d.complete_before===raw(name)&&d.complete_after===raw(name),"unchanged original whole body "+name);}
 for(const [name,definition] of [["sessions.py","def session_classes(original):"],["resources.py","def resources(where, *, initial):"]]){
   const d=lineage.complete_text_derivations.find(d=>d.path===input.namespace+"/"+name),before=d.complete_before,after=raw(name);
   const a=before.indexOf(definition),b=after.indexOf(definition);need(a>=0&&b>=0,"whole original function present "+name);
   const tail=before.slice(a);const end=tail.slice(definition.length).search(/\ndef [A-Za-z_]/);const body=end<0?tail:tail.slice(0,definition.length+end+1);
   const candidate=after.slice(b);need(before.slice(a,a+candidate.length)===candidate&&/^[\r\n]*$/.test(body.slice(candidate.length)),"complete original function bytes retained, excluding module separator "+name);
 }
 need(doc.schema==="heptatorch.main3908.cumsum224.exact-original-specs.v1"&&inv.schema==="heptatorch.main3908.cumsum224.literal-extraction-inverse.v1","new literal population and reversible original provenance");
 same(doc.provenance.original_reference,input.original_reference,"complete historical reference identity");
 same(doc.provenance.original_case_source,input.original_cases_outer_identity,"missing outer document identity");
 need(doc.provenance.original_outer_cases_document_recovered===false&&inv.original_outer_cases_document_recovered===false,"no guessed missing outer document");
 same(inv.original_reference,input.original_reference,"inverse historical identity");
 same(inv.original_case_source,input.original_cases_outer_identity,"inverse missing outer identity");
 pin(raw("population.json"),inv.derived_population,"derived envelope identity");
 const cases=doc.cases,fields=["dim","dtype","expected_error","index","name","requires_grad","shape","storage_elements","storage_hex","storage_offset","strides"].sort();
 need(cases.length===224&&inv.mappings.length===224,"all224 original cases and exact spans");
 const names=new Set(),census={cases:0,cumsum_calls:0,accepted:0,axis_errors:0,input_elements:0,reference_snapshots:0},ranks={},dtypes={},spans=[];
 let end=0;
 for(let i=0;i<224;i++){
  const s=cases[i],m=inv.mappings[i];same(Object.keys(s).sort(),fields,"all exact case fields "+i);
  need(Number.isSafeInteger(s.index)&&s.index===i&&typeof s.name==="string"&&s.name.length>0&&!names.has(s.name),"ordered distinct identity "+i);names.add(s.name);
  need([0,2,4].includes(s.dtype)&&s.requires_grad===false&&Number.isSafeInteger(s.dim)&&typeof s.expected_error==="boolean","untracked exact dtype axis "+i);
  need(Array.isArray(s.shape)&&Array.isArray(s.strides)&&s.shape.length===s.strides.length&&s.shape.length<=8&&[...s.shape,...s.strides].every(v=>Number.isSafeInteger(v)&&v>=0),"complete original geometry "+i);
  const n=s.shape.reduce((a,b)=>a*b,1),rank=s.shape.length,width=s.dtype===0?4:8;
  need(Number.isSafeInteger(n)&&Number.isSafeInteger(s.storage_elements)&&s.storage_elements>=1&&s.storage_elements<=257&&Number.isSafeInteger(s.storage_offset)&&s.storage_offset>=0&&s.storage_offset<=s.storage_elements,"literal bounded storage "+i);
  need(typeof s.storage_hex==="string"&&/^[0-9a-f]*$/.test(s.storage_hex)&&s.storage_hex.length===2*width*s.storage_elements,"all original literal words "+i);
  if(n)need(s.storage_offset+s.shape.reduce((a,v,k)=>a+(v-1)*s.strides[k],0)<s.storage_elements,"every strided address in original storage "+i);
  need(s.expected_error===!(s.dim>=-Math.max(rank,1)&&s.dim<Math.max(rank,1)),"unchanged scalar/rank-N axis outcome "+i);
  const a=m.source,b=m.derived;need(m.index===i&&m.name===s.name&&a.byte_offset===a.character_offset&&b.byte_offset===b.character_offset&&b.byte_offset>=end,"exact ordered ASCII span "+i);
  const text=raw("population.json").slice(b.character_offset,b.character_offset+b.bytes);same(U.identity(text),{bytes:a.bytes,sha256:a.sha256},"entire original span "+i);same(U.identity(text),{bytes:b.bytes,sha256:b.sha256},"entire derived span "+i);same(JSON.parse(text),s,"all parsed original recipe types "+i);
  spans.push(text);end=b.character_offset+b.bytes;
  census.cases++;census.cumsum_calls++;census.input_elements+=n;census.axis_errors+=+s.expected_error;census.accepted+=+!s.expected_error;census.reference_snapshots+=2+ +!s.expected_error;
  ranks[rank]=(ranks[rank]||0)+1;dtypes[s.dtype]=(dtypes[s.dtype]||0)+1;
 }
 same(census,input.expected_population,"full original census independently recomputed");
 same(ranks,{0:30,1:106,2:32,3:26,4:12,5:12,8:6},"all original rank populations");same(dtypes,{0:106,2:12,4:106},"all original dtype populations");
 let original="",seen=0;
 for(const part of inv.inverse_parts){
  if(part.kind==="literal"){need(part.byte_offset===part.character_offset&&part.character_offset===original.length,"complete original inverse literal boundary");original+=part.complete_raw;}
  else{need(part.kind==="derived-spec"&&part.index===seen&&inv.mappings[seen].source.character_offset===original.length,"original ordered spec inverse "+seen);original+=spans[seen++];}
 }
 need(seen===224,"all specifications participate in complete original inverse");pin(original,input.original_reference,"entire original664627-byte reference reconstructed exactly");
 need([...original].every(ch=>ch.charCodeAt(0)<128),"all inverse byte and character coordinates are identical ASCII");
 need(c.member_raw_limit===16777216&&c.window_raw_limit===67108864&&c.original_limits_preserved.frame_body_bytes===1048576&&c.original_limits_preserved.owner_expanded_bytes===67108864&&c.original_limits_preserved.frame_deadline_seconds===120&&c.original_limits_preserved.population_group_deadline_seconds===1200,"all original frame/group/Owner/file limits unchanged");
 need(routes.source_association_only===true&&!routes.autograd_qualified&&routes.tracked_input_status===7&&routes.public_opcode===193,"route association scope and tracked status");
 same(routes.complete_function_names,input.expected_route_names,"24 fixed current route names");same(routes.complete_bodies.map(r=>r.name),input.expected_route_names,"24 complete route bodies");
 let bodyBytes=0;const units=new Set();
 for(const row of routes.complete_bodies){
  const unit=raws["unit/"+row.unit.path.split("/").pop()];pin(unit,row.unit,"whole current source unit "+row.unit.path);
  const body=unit.slice(row.character_offset,row.character_offset+row.body_identity.bytes);
  need(row.character_offset===row.byte_offset&&body===row.complete_body,"complete actual current body at original coordinates "+row.name);
  same(U.identity(body),row.body_identity,"entire current body identity "+row.name);
  need(body.startsWith("fn "+row.name+"(")&&body.endsWith("end\n")&&body.split("\n")[0]===row.ABI_header,"full native ABI and function terminator "+row.name);
  units.add(row.unit.path);bodyBytes+=row.body_identity.bytes;
 }
 need(units.size===15&&bodyBytes===91522,"all selected whole15 units and91522 body bytes");
 const body=name=>routes.complete_bodies.find(r=>r.name===name).complete_body;
 need(body("rankn_half_arithmetic_previous_command").includes("193")&&body("rankn_half_arithmetic_previous_command").includes("u1524_rankn_i64_cumsum_command"),"actual public193 routing rather than legacy155 assumption");
 need(body("publiccumsum3595_float_admit").includes("7")&&body("publiccumsum3595_float_admit").includes("24")&&body("publiccumsum3595_float_admit").includes("32"),"whole actual tracked guard present; no AD qualification");
 function includes(name,items){for(const text of items)need(raw(name).includes(text),"exact real interface "+name+" / "+text);}
 includes("common.py",['config["execution_enabled"] is True','app["execution_enabled"] is True and native["native_execution_enabled"] is True','bound["units_per_cold"]==64','bound["actual_ELF_relocation_rows_bound_per_cold"]==32729','bound["Owner_imports"]==21','bound["strict_global_relocation_limit"]==32768','bound["runtime_compiler_linker_children"]==130','bound["fresh_linker_children"]==8','C.UTF-8','saved["stdout_EOF"] is True and saved["stderr_EOF"] is True','saved["cleanup_errors"]==[]','data==b""']);
 includes("population.py",['C.decode(span)==rows[index]','old["rows"]','old_numerical_results_used_for_current_comparison=False','config["historical_specification_source"]','seen==list(range(224))','type(spec["dtype"]) is int','spec["requires_grad"] is False']);
 includes("reference.py",['torch.frombuffer(bytearray(bytes.fromhex(spec["storage_hex"])),dtype=dtype).clone()','torch.as_strided(backing,spec["shape"],spec["strides"],spec["storage_offset"])','torch.cumsum(source,dim=spec["dim"])','original.observe','private.begin(env,out,__file__)','private.finish(state)','snapshots==660 and accepted==212','warnings.catch_warnings(record=True)','before==after and warning_rows==[]','error["type"]=="IndexError"','result._cdata!=source._cdata','bytes(torch.get_rng_state().tolist())==rng','C.write(out/name,raw)','C.write(out/"report.json",raw)']);
 need(raw("reference.py").split("torch.cumsum(").length===2,"one actual cumsum expression per complete loop");
 includes("observations.py",['importlib.import_module("half_logical.native")','sessions.session_classes(original)','engine.Observer(session)','observer.case(row,spec)','saved["finish"]=session.finish()','len(saved["frame_endpoints"])==saved["finish"]["frames"]','with GroupDeadline() as budget:','signal.setitimer(signal.ITIMER_REAL,1200.0)','0<=report["group_elapsed_seconds"]<1200','C.canonical(observed)==C.canonical(saved)','case_inputs.finish()','all_case_inputs_rechecked_after_complete_population=True','"private-reference-custody/binding.json"','private_reference.read(env','original_exact_word_and_lifecycle_predicates_unchanged=True']);
 includes("source_guard.py",['root=Path(bound["images"][side]["path"]).parent','root/name','data[at:at+len(body)]==body','actual_branch_instrumentation=False']);
 const currentA=raws["context/build_admission"],half=raws["context/tests/half_logical/native.py"];
 need(currentA.includes('output=root/"cold"/side/"native";source=root/"cold"/side/"source"')&&currentA.includes('image=output/"heptatorch"')&&currentA.includes('old.check_native(output,c)')&&currentA.includes('output/"owners.hepta"'),"actual original cold producer image/unit path context completely read");
 need(half.includes("class Live")&&half.includes("class Replay")&&half.includes("def load_wire"),"whole reused actual Owner transport interfaces present");
 includes("run.py",['invoke("fresh-complete-source"','reference_preparation.read(env,private_path)','for side in ("a","b")','invoke("complete-pure-readback"','cases_both_images"]==448','cumsum_calls_both_images"]==448','axis_errors_both_images"]==24','inventory.build(env,out)','numerical_qualified=False','process_entry_status="ENTERED_OUTCOME_PENDING"']);
 includes("read.py",['source_gate.recorded_inputs(env,attempt["complete_inputs"])','C.canonical(attempt["processes"])==C.canonical(expected)','O.read_side(env','original_engine_wire_observer_unchanged=True','not forbidden and "torch" not in sys.modules','sys.addaudithook(audit)']);
 includes("native.py",['source_gate.read(env','O.reference(env','C.binding(env','O.run_side(env','C.canonical(after)==C.canonical(bound)','native_execution_status="ENTERED_OUTCOME_PENDING"']);
 includes("source_gate.py",['report["compiled"]==expected','report["original_engine"]==env["config"]["original_engine"]','report["original_wire"]==env["config"]["original_wire"]','report["original_observer"]==env["config"]["original_observer"]','report["controls"]','recorded_inputs(env,report["complete_inputs"])']);
 includes("invocations.py",['"-I","-S","-B"]','[private["python"],"-I","-B"','new_independent_current64_attempt','historical_numeric_result_reused']);
 includes("inventory.py",['<=675000','env["config"]["member_raw_limit"]','env["config"]["window_raw_limit"]','original_rows_or_failures_omitted=False','observed==files and observed_bytes==total']);
 const ctrl=[...raw("check_source.py").matchAll(/^\s+(?:accept|reject)\("([^"]+)"/gm)].map(m=>m[1]);
 same(ctrl,c.source_control_names,"all24 actual future CPython controls precisely ordered");
 need(ctrl.length===24&&new Set(ctrl).size===24,"no duplicated or omitted future control");
 includes("check_source.py",['engine.Observer(None)','wire.packet([(193,1,1,123,(-1)&((1<<64)-1),0,0,0)])','wire.parse(error+b"\\0")','wire.parse(error[:-1])','population.validate(cases)','1797685553986579978','sys.addaudithook(audit)','compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)','complete_error=C.error(error)']);
 const wg=raws["workflow/workflow-generator.js"],wi=JSON.parse(raws["workflow/workflow-input.json"]),wd=JSON.parse(raws["workflow/workflow-generator-derivation.json"]),expectedEdits=JSON.parse(raws["workflow/workflow-edits.json"]);
 need(wd.complete_before===raws["context/original597-workflow-generator"]&&wd.complete_after===wg,"whole original generator dependency");
 let generated=wd.complete_before;for(const e of wd.edits){need(generated.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"whole generator forward fragment");generated=generated.slice(0,e.character_offset)+e.after+generated.slice(e.character_offset+e.before.length);}need(generated===wg,"entire new generator exact");
 for(const e of [...wd.edits].reverse()){need(generated.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole generator inverse fragment");generated=generated.slice(0,e.character_offset)+e.before+generated.slice(e.character_offset+e.after.length);}need(generated===wd.complete_before,"whole original generator restored");
 const output=new Function(wg+";return deriveCumsum224Workflow;")()(raws["workflow/before"],wi,U);
 need(output.complete_after===raws["workflow/after"],"entire515402-byte workflow independently regenerated");
 same({...output,complete_after:undefined},expectedEdits,"all12 complete workflow edits and scope exact");
 need(output.edits.length===12&&output.whole_reverse_equal&&output.added_source_steps===1&&output.added_native_steps===2,"minimal existing workflow integration");
 const wf=output.complete_after;need(wf.includes('needs: "source_controls"')&&wf.includes("needs.source_controls.result == 'success'"),"automatic native still requires complete SOURCE success");
 for(const name of Object.keys(c.local_inputs).concat("contract.json"))same(wi.new_fixed_inputs[input.namespace+"/"+name],{bytes:input.sources["production/"+name].bytes,sha256:input.sources["production/"+name].sha256},"new whole workflow input "+name);
 function maps(text){return [...text.matchAll(/^\s*pins = \{/gm)].map(m=>{const a=m.index+m[0].lastIndexOf("{");let level=0,s=false,esc=false;for(let i=a;i<text.length;i++){const ch=text[i];if(s){if(esc)esc=false;else if(ch==="\\")esc=true;else if(ch==='"')s=false;}else if(ch==='"')s=true;else if(ch==="{")level++;else if(ch==="}"&&--level===0)return JSON.parse(text.slice(a,i+1));}throw Error("unclosed map");});}
 const bm=maps(raws["workflow/before"]),am=maps(wf);same(bm.map(v=>Object.keys(v).length),[886,898,135,5],"all original workflow maps");same(am.map(v=>Object.keys(v).length),[912,924,135,5],"all new workflow maps");
 for(let i=0;i<4;i++)for(const [path,p] of Object.entries(bm[i]))same(am[i][path],p,"unchanged full prior workflow pin "+i+" "+path);
 for(let i=0;i<2;i++){for(const [path,p] of Object.entries(c.original_inputs))same(am[i][path],p,"complete original dependency closure "+i+" "+path);for(const [path,p] of Object.entries(wi.new_fixed_inputs))same(am[i][path],p,"new dependency closure "+i+" "+path);}
 const sparse=[...wf.matchAll(/^          sparse-checkout: \|\n((?:            .*\n)+)/gm)].slice(0,2);
 need(sparse.length===2,"two exact producer sparse checkouts");
 for(let i=0;i<2;i++){const lines=new Set(sparse[i][1].trim().split("\n").map(s=>s.trim()));for(const path of Object.keys(wi.new_fixed_inputs))need(lines.has(path),"full new sparse-checkout dependency "+i+" "+path);}
 const oldStepNames=[...raws["workflow/before"].matchAll(/^      -(?: name:|\n        name:) "([^"]+)"/gm)].map(m=>m[1]);
 const newStepNames=[...wf.matchAll(/^      -(?: name:|\n        name:) "([^"]+)"/gm)].map(m=>m[1]);
 let at=0;for(const n of oldStepNames){const target=n.replace("Bind all886 ","Bind all912 ");at=newStepNames.indexOf(target,at);need(at>=0,"every original step remains ordered "+target);at++;}
 need(newStepNames.length===oldStepNames.length+3,"exactly three new actual workflow steps");
 need(wf.includes('id: "cumsum224_source"')&&wf.includes('id: "cumsum224"')&&wf.includes('id: "cumsum224_upload"'),"complete SOURCE, numerical and failure-upload steps");
 need(wf.includes('timeout-minutes: 60')&&wf.includes('timeout-minutes: 360')&&!wf.includes('if: false'),"original source/native job deadlines and actual enablement unchanged");
 return {schema:"heptatorch.main3908.public-cumsum224.author-complete-source-review.v1",status:"PASS_COMPLETE_CUMSUM224_CURRENT64_SOURCE_ONLY",
 checks_count:count,complete_checks:checks,complete_reads:reads,production_paths:input.production_paths,production_files:27,Python_files:20,
 exact_population:census,rank_counts:ranks,dtype_counts:dtypes,reconstructed_historical_reference:id(original),
 historical_outer_cases_recreated:false,historical_numerical_result_reused:false,source_derivation_layers:lineage.complete_text_derivations.length,source_text_edits:editCount,
 whole_original_bodies_unchanged:originalNames,selected_source_functions:24,selected_unit_files:15,selected_body_bytes:bodyBytes,
 workflow_before:id(raws["workflow/before"]),workflow_after:id(wf),workflow_edits:12,workflow_generator_edits:wd.edits.length,
 original_workflow_steps:oldStepNames.length,current_workflow_steps:newStepNames.length,old_pin_counts:[886,898,135,5],new_pin_counts:[912,924,135,5],
 planned_actual_CPython_controls:ctrl,independent_fixed_Torch_required:true,all_original224_on_both_current64_images_required:true,
 exact_word_Owner_EOF_resource_and_failure_predicates_preserved:true,
 CPython_executed:false,Torch_executed:false,native_executed:false,HIA_source_modified:false,current_numerical_qualified:false,full_PyTorch_complete:false};
}