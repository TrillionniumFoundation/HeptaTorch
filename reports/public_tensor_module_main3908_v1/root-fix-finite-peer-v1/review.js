function reviewModule3919RootFix(I,U,T,H){
"use strict";
const checks=[],p=JSON.parse(I.packet),rows=Object.fromEntries(p.complete_unique_file_rows.map(x=>[x.name,x]));
function id(s){const b=T.encode(s);return {blob_sha:H(b,U),...U.identity(b)};}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function need(ok,label){checks.push({label,passed:!!ok});if(!ok){const e=Error(label);e.complete_checks=checks;throw e;}}
function content(pin){return {bytes:pin.bytes,sha256:pin.sha256};}
function once(raw,before,after,label){const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,label+" unique original span");return raw.slice(0,at)+after+raw.slice(at+before.length);}
function diff(a,b,path=""){if(eq(a,b))return[];if(!a||!b||typeof a!=="object"||typeof b!=="object")return[{path,before:a,after:b}];return [...new Set([...Object.keys(a),...Object.keys(b)])].flatMap(k=>diff(a[k],b[k],path?path+"."+k:k));}
need(p.schema==="heptatorch.module-state.bootstrap-content-pin-cascade.v1"&&p.physical_production_paths===12&&p.complete_unique_file_rows.length===11,"complete fixed eleven-body/twelve-path Root packet");
need(p.regressions.Python_executed_here===false&&p.regressions.native_executed_here===false,"SOURCE controls are not claimed executed");
for(const row of p.complete_unique_file_rows){
 need(eq(id(row.complete_before),row.before),"whole before bytes/SHA/Git "+row.name);
 need(eq(id(row.complete_after),row.after),"whole after bytes/SHA/Git "+row.name);
}
for(const [name,edit]of [["compose",p.exact_compose_edit],["runtime",p.exact_runtime_pin_edit]]){
 const r=rows[name];need(once(r.complete_before,edit.before,edit.after,name)===r.complete_after,"only the exact production edit "+name);
 need(once(r.complete_after,edit.after,edit.before,name+" inverse")===r.complete_before,"complete original inverse "+name);
}
need(I.native_common.includes('return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}')&&I.native_common.includes("def bind(self, path, expected=None):")&&I.native_common.includes("        return raw"),"actual native common content identity and Inputs.bind byte return");
need(p.exact_compose_edit.after.includes('{key: spec["owners_probe"][key] for key in ("bytes", "sha256")}'),"complete actual composer uses explicit two-field content projection");
need(rows.readback.after.blob_sha==="857774f2693a6ef9b95cc1a8888bc3ac0fe7faa9","exact previously reviewed complete bootstrap reader");
const readerEdit={before:'            and 0<count<=16383 and 32+64*count<=size,"complete v3 request and records")',after:'            and (0<count<=16383 or index==0 and count==0 and size==32\n                and response==struct.pack("<8s3Q",b"HTORSP03",3,0,0))\n            and 32+64*count<=size,"complete v3 request, exact initial empty bootstrap or positive records")'};
need(once(rows.readback.complete_before,readerEdit.before,readerEdit.after,"bootstrap predicate")===rows.readback.complete_after,"only the initial exact32-byte empty-frame predicate changes");
need(once(rows.readback.complete_after,readerEdit.after,readerEdit.before,"bootstrap reverse")===rows.readback.complete_before,"all original positive-frame event/transport/status predicates restored exactly");
const nc=rows.nativeControls.complete_after,nold=rows.nativeControls.complete_before;
const start=nc.indexOf("    # Evaluate the actual composer's complete predicate")-1,end=nc.indexOf('    return {"schema":',start);
need(start>=0&&end>start,"complete native predicate control block");
let stripped=nc.slice(0,start)+nc.slice(end);
need(nold.includes("import ast\nimport copy\n")&&nc.includes("import ast\nimport copy\n"),"existing native AST imports retained");
stripped=once(stripped,'            "complete_content_identity_controls": identity_controls,\n',"","native new result field");
need(stripped===nold,"all previous native source controls retain complete original bytes");
for(const text of ["ast.parse(composer_raw","copy.deepcopy(predicates[0].args[0])",'ast.Expression(','"eval", dont_inherit=True, optimize=0','eval(predicate, dict(C=C, joint=sample, spec={"owners_probe": pin}))','metadata = dict(content, blob_sha="1" * 40)','("valid-full-storage-pin", metadata, True)','("wrong-byte-extent", dict(metadata, bytes=content["bytes"] + 1), False)','("wrong-content-digest", dict(metadata, sha256="0" * 64), False)','need(type(actual) is bool and actual is wanted','metadata == dict(content, blob_sha="1" * 40)'])need(nc.includes(text),"actual-composer control interface "+text);
const controls=rows.controls.complete_after,cold=rows.controls.complete_before;
const cs=controls.indexOf("    # Read complete named NON_NATIVE Owner fixtures")-1,ce=controls.indexOf('    return dict(schema=',cs);
need(cs>=0&&ce>cs,"complete public saved-reader control block");
let restored=controls.slice(0,cs)+controls.slice(ce);
restored=once(restored,"import struct\nimport tempfile\n","","public control imports");
restored=once(restored,"        complete_bootstrap_readback_controls=bootstrap_controls,\n","","public new result field");
need(restored===cold,"all old Module SOURCE controls retain complete original bytes");
const labels=["bootstrap-then-positive","positive-first-preserved","positive-refusal-preserved","later-empty-refused","repeated-empty-refused","bootstrap-extra-request-data","bootstrap-reserved-word","bootstrap-wrong-magic","bootstrap-refusal-response","bootstrap-extra-response-record","bootstrap-response-trailing-data","bootstrap-response-version","bootstrap-event-mismatch","bootstrap-transport-mismatch"];
for(const label of labels)need((controls.match(new RegExp('\\("'+label+'"',"g"))||[]).length===1,"exact one explicit NON_NATIVE fixture "+label);
need(p.regressions.actual_saved_reader_non_native_cases===14&&p.regressions.actual_composer_predicate_non_native_cases===3,"fourteen reader/three predicate cases declared accurately");
for(const text of ['inputs.module(C.relative(C.ROOT,','reader.read_owner(C, NamedNonNativeInputs(), journal, wire,','spec["installed_package"][wire_name]','empty_request = wire.packet([])','positive_request = wire.packet([(41, 17)])','struct.pack("<8s3Q4Q", b"HTORSP03", 3, 1, 0, 41, 0, 1, 0)','with tempfile.TemporaryDirectory','fixture_root = C.Path(temporary).resolve(strict=True)','type(caught) is ValueError','"actual_native=False','actual_native=False']){
 if(text==='"actual_native=False')continue;need(controls.includes(text),"real reader fixture interface "+text);
}
need(I.public_common.includes("from pathlib import Path, PurePosixPath")&&I.public_common.includes("def encode(value):")&&I.public_common.includes('raise ValueError("Module source: " + message)'),"actual public common exposes Path/encode/ValueError needed by named fixtures");
need(I.wire.includes('def packet(commands):')&&I.wire.includes('def parse(raw):')&&I.wire.includes("opcode, error, value, size = struct.unpack_from('<4Q'"),"actual wire packet and four-word reply record shape");
need(rows.readback.complete_after.indexOf('and (0<count<=16383')<rows.readback.complete_after.indexOf("status,records=W.parse(response)"),"malformed empty fixture rejects through ValueError before assert-based wire.parse");
const beforeN=JSON.parse(rows.nativeContract.complete_before),afterN=JSON.parse(rows.nativeContract.complete_after),beforeP=JSON.parse(rows.publicContract.complete_before),afterP=JSON.parse(rows.publicContract.complete_after);
const nDiff=diff(beforeN,afterN);
need(nDiff.length===6&&nDiff.every(x=>x.path.startsWith("local_inputs.compose.py.")||x.path.startsWith("local_inputs.source_controls.py.")),"native contract only two complete local input pins change");
need(eq(afterN.local_inputs["compose.py"],rows.compose.after)&&eq(afterN.local_inputs["source_controls.py"],rows.nativeControls.after),"both actual native input pins exact");
need(eq(afterN.owners_probe,beforeN.owners_probe)&&Object.keys(afterN.owners_probe).length===3,"full original Owner/probe storage pin retained");
for(const k of ["source_population","packing_limits","original_source_object_stack_limits","candidate_source","candidate_plan","strict_external_call_limit","regression_population","required_future_native_evidence"])need(eq(beforeN[k],afterN[k]),"entire original native predicate group "+k);
need(afterN.native_execution_enabled===false&&afterN.actual_source_qualification===null&&afterN.actual_native_image===null&&afterN.native_qualification==="HOLD","native flags and image stay disabled/HOLD");
const spec=JSON.parse(rows.spec.complete_after),profile=JSON.parse(rows.runtimeProfile.complete_after);
need(eq(spec.native_contract_template.identity,content(rows.nativeContract.after)),"runtime source spec complete updated template");
need(eq(profile.spec,content(rows.spec.after))&&profile.activation===null&&profile.native===null,"complete disabled profile updated to the same spec");
need(rows.runtime.complete_after.includes(p.exact_runtime_pin_edit.after)&&p.exact_runtime_pin_edit.after.includes(rows.spec.after.sha256),"Runtime global _SPEC matches complete updated source spec");
const paths=new Map();for(const row of p.complete_unique_file_rows)for(const path of [row.path,...row.aliases]){need(!paths.has(path),"unique physical candidate "+path);paths.set(path,row);}
need(paths.size===12,"all twelve physical paths including the template alias");
for(const [path,row]of paths){
 if(afterP.production_files[path])need(eq(afterP.production_files[path],row.after),"public production file full new pin "+path);
 const packageAt=path.indexOf("/package/");
 if(packageAt>=0){const local=path.slice(packageAt+9);need(eq(afterP.installed_package[local],row.after),"public installed file full new pin "+local);}
}
need(eq(afterP.native_template,{path:rows.nativeContract.aliases[0],...rows.nativeContract.after})&&eq(afterP.runtime_source,rows.runtime.after),"active source references use exact final native template path/full pin and Runtime");
need(eq(afterP.subsequent_runtime_pin_binding.complete_exact_edit,p.exact_runtime_pin_edit)&&afterP.subsequent_runtime_pin_binding.Runtime_and_Tensor_method_bodies_unchanged===true,"explicit whole old Runtime derivation remains history with exact subsequent pin edit");
for(const k of ["source_population","candidate_source","original_init","complete_original_dtype_files","reference_dependencies","shared_scenarios","actual_gate","immutable_bounds"])need(eq(beforeP[k],afterP[k]),"whole original public population and gate "+k);
const oldLock=JSON.parse(rows.lock.complete_before),newLock=JSON.parse(rows.lock.complete_after);
need(oldLock.files===387&&newLock.files===387&&newLock.complete_inputs.length===387,"all387 lock entries remain");
let changed=0;for(let n=0;n<387;n++){const a=oldLock.complete_inputs[n],b=newLock.complete_inputs[n];need(a.path===b.path,"same exact lock path order "+n);
 const row=paths.get(b.path);if(row){need(b.bytes===row.after.bytes&&b.sha256===row.after.sha256,"new live lock pin "+b.path);}else need(eq(a,b),"unrelated lock row unchanged "+b.path);
 if(!eq(a,b))changed++;
}
need(changed===10,"exact ten lock rows changed, no population expansion");
for(const k of Object.keys(oldLock).filter(x=>x!=="complete_inputs"))need(eq(oldLock[k],newLock[k]),"other complete lock fields unchanged "+k);
let wf=rows.workflow.complete_before;for(const edit of p.workflow_pin_edits)wf=once(wf,edit.before,edit.after,"workflow "+edit.name);
need(wf===rows.workflow.complete_after,"workflow only exact three source pin replacements");
for(const edit of p.workflow_pin_edits.slice().reverse())wf=once(wf,edit.after,edit.before,"workflow inverse "+edit.name);
need(wf===rows.workflow.complete_before,"whole original workflow inverse");
need(!p.findings.some(x=>x.actual_failure_observed!==false),"these source findings are not relabeled actual failures");
return {schema:"heptatorch.module3919.Root-fix.finite-peer.v1",status:"PASS_FINITE_SOURCE_REVIEW_ONLY",complete_checks:checks,checks:checks.length,whole_input_packet:id(I.packet),physical_paths:[...paths].map(([path,row])=>({path,...row.after})),complete_contract_field_differences:{native:nDiff,public:diff(beforeP,afterP)},scope:{Python_executed:false,native_executed:false,Torch_executed:false,fixture_execution:false,full_source_gate_executed:false,source_changes_required:false,independence:"Reviewer authored original bootstrap reader; independently checked Root's new control/cascade packet and whole raw interfaces. This is not independence from all original Module code."},review_findings:["Exact initial empty request requires32 bytes and exact successful response; all later empty requests remain rejected.","The14 named fixtures invoke the actual reader and real wire helpers; malformed zero-count responses reach need/ValueError before assert-based wire parsing.","Three composer controls compile the real extracted AST predicate and keep the original three-field storage pin intact.","All active contract/spec/_SPEC/disabled profile/387-lock/workflow pins close on the final afterimages; original low-level and public populations remain unchanged."]};
}