function reviewAdam16FinalApplicationInterfaces(input,U){
"use strict";
const checks=[],evidence=[];
const id=s=>U.identity(s);
function canon(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";}
function need(ok,label,detail){if(!ok)throw Error("Adam16 application interface peer: "+label);checks.push({label,pass:true,...(detail===undefined?{}:{detail})});}
const eq=(a,b)=>canon(a)===canon(b),identity=p=>({bytes:p.bytes,sha256:p.sha256});
const APP="tests/main3777_adam_order_public16_v1/",NATIVE="tools/current_runtime/main3777_adam_order_native_v1/",WF=".github/workflows/hia-main3777-adam-order-native16.yml";
need(input.schema==="heptatorch.adam16-final-application-interface-peer-input.v1","exact finite peer input");
need(eq(id(input.original_ready),{bytes:42130,sha256:"fd0c6207abad3129ea444a71fd16b63ec3b97f545e76c60c4e2bfb859e3c3a6d"}),"complete original disabled ready");
need(eq(id(input.final_delta),{bytes:558850,sha256:"5f35ecf2f5cf77bc9edb17a7e97030e22e8fa36c7d2b259d92d40322e6dc5d1a"}),"complete final four-file source shape correction");
const old=JSON.parse(input.original_ready),D=JSON.parse(input.final_delta),files=input.current_sources;
const roster=new Map(old.production_files.map(p=>[p.path,p]));
for(const p of D.complete_production_roster)roster.set(p.path,p);
need(roster.size===42&&D.complete_production_roster.length===4,"complete42 declared production population and only four final changes");
need(Object.keys(files).length===31,"exact31 complete finite interface source files received");
for(const[path,raw]of Object.entries(files)){need(typeof raw==="string"&&roster.has(path)&&eq(id(raw),identity(roster.get(path))),"whole fixed interface source "+path);}
const raw=p=>{if(!Object.hasOwn(files,p))throw Error("required complete input "+p);return files[p];};
const A=JSON.parse(raw(APP+"contract.json")),NC=JSON.parse(raw(NATIVE+"contract.json")),cases=JSON.parse(raw(APP+"cases.json")),referenceContract=JSON.parse(raw(APP+"reference-source/contract.json"));
const originalIndex=JSON.parse(raw(APP+"reference-source/source-index.json"));
const source={bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"};
const owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
need(A.namespace===APP.slice(0,-1)&&A.native_namespace===NATIVE.slice(0,-1)&&NC.namespace===NATIVE.slice(0,-1),"exact independent source and application namespaces");
need(eq(A.source,source)&&eq(NC.candidate,source)&&eq(A.Owner_source,owner)&&eq(NC.Owner_source,owner),"entire current source and unchanged21-import Owner identities");
need(A.execution_enabled===false&&NC.native_execution_enabled===false&&A.actual_source_preflight===null&&NC.actual_source_preflight===null&&A.actual_runtime_image===null&&NC.actual_runtime_native_identity===null,"final candidate remains disabled with no invented current image");
need(NC.functions===3777&&NC.units===63&&NC.cold_builds===2&&NC.expected_application_compiler_linker_children===128&&NC.current_fresh_linker_native_children===8&&NC.Owner_imports===21,"current complete counts separate source runtime and linker processes");
need(A.baseline_commit===NC.baseline_commit&&A.upstream_commit===NC.upstream_commit&&A.workflow_path===NC.workflow_path&&A.workflow_path===WF,"same fixed baseline upstream and workflow");
need(eq(A.native_contract,id(raw(NATIVE+"contract.json"))),"application whole native contract pin");
for(const[path,pin]of Object.entries(A.native_producer_files)){need(roster.has(path)&&eq(pin,identity(roster.get(path))),"every declared current native producer pin "+path);}
for(const[name,pin]of Object.entries(A.files)){need(roster.has(APP+name)&&eq(pin,identity(roster.get(APP+name))),"every declared application input pin "+name);}
need(Object.keys(A.files).length===23&&Object.keys(A.native_producer_files).length===17,"all original23 application and17 native files pinned");
for(const[stage,original]of Object.entries(A.staged_source_map)){need(!stage.startsWith("/")&&!stage.split("/").includes("..")&&Object.hasOwn(A.files,original),"contained complete stage source "+stage);}
need(eq(id(raw(APP+"cases.json")),A.fixed_case_source)&&eq(A.fixed_case_source,referenceContract.case_source)&&eq(A.fixed_case_source,originalIndex.files["cases.json"]),"whole original16 case object bytes retained across source and reference");
need(cases.cases.length===16&&cases.expected_case_count===16&&cases.expected_cycle_count===128&&cases.expected_snapshot_count===3104,"complete original case cycle and snapshot populations");
need(new Set(cases.cases.map(c=>c.name)).size===16&&cases.cases.every(c=>c.cycles.length===8)&&cases.cases.reduce((n,c)=>n+c.expected_snapshot_count,0)===3104,"all16 unique complete cases retained");
const policy={f32_tolerance:0,f64_tolerance:0,policy:"exact_complete_finite_words_and_all_public_metadata",signed_zero_exact:true};
need(eq(cases.comparison,policy)&&eq(A.comparison,policy)&&eq(referenceContract.comparison,policy),"original F32 F64 zero tolerance and signed-zero policy");
need(eq(A.planned_per_image,{cases:16,cycles:128,snapshots:3104,public_frames:12512,public_tensor_fields:12,reference_tensor_fields:14,field_comparisons:37248})&&A.planned_images===2&&A.planned_native_case_processes===32&&A.planned_actual_reference_processes===0,"declared populations remain planned until complete actual observations");
need(A.actual_native_case_processes===null&&A.actual_comparison_reports===null&&A.qualification==="HOLD","no planned process counts substituted for actual result");
need(A.historical_reference_only===true&&A.original_private_environment_reopened===false&&A.actual_Torch_reexecuted===false&&eq(A.fixed_reference,{bytes:2234928,sha256:"afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"}),"exact complete historical reference and explicit no fresh Torch");
need(eq(A.fixed_reference,A.reference_observed_files["actual-provenance/adam-default-step-report.json"])&&Object.keys(A.reference_observed_files).length===7,"all seven whole historical observed artifacts remain fixed");
need(A.original_public_command_timeout_seconds===120&&A.original_public_EOF_timeout_seconds===15&&A.original_observer_outer_timeout_seconds===1200&&A.current_controller_outer_phase_timeout_seconds===1800,"all original public command EOF observer and wrapper budgets");
const resources={schema:"heptatorch.f32-triple3410.paired-resource.v1",startup_disk_bytes:8589934592,disk_reserve_bytes:2147483648,startup_memory_bytes:3221225472,memory_reserve_bytes:2147483648,group_output_cap_bytes:4294967296,stop_before_group_bytes:3758096384,sample_interval_seconds:2,timeout_seconds:3600};
need(eq(A.original_resource_limits,resources),"complete original resource limits unchanged");
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
need(eq(NC.limits,limits)&&eq(NC.source_packing_limits,{functions:65,instructions:3600,blocks:1000}),"complete already-qualified image16 native and source packing boundaries");
function has(path,fragment,label){need(raw(path).includes(fragment),label);}
function segment(text,start,end,label){const at=text.indexOf(start),to=text.indexOf(end,at+start.length);need(at>=0&&to>at,label+" complete delimiters");return text.slice(at,to);}
function definition(text,name){const start=new RegExp("^def "+name+"\\(","m").exec(text);need(!!start,"whole Python definition "+name);const end=text.indexOf("\ndef ",start.index+1);return text.slice(start.index,end<0?text.length:end+1);}
const oldNative=input.original_native,oldCompare=input.original_compare,newNative=raw(APP+"native.py"),compare=raw(APP+"compare.py");
need(eq(id(oldNative),A.original_observer)&&eq(id(oldCompare),A.original_strict_reader),"complete independent original observer and strict reader bodies");
for(const name of ["need","pin","read","save","wire","options_words","observe"]){const previous=definition(oldNative,name),current=definition(newNative,name);need(previous===current,"complete original native definition retained "+name);evidence.push({kind:"whole original native definition",name,identity:id(current)});}
const prefixOld=oldCompare.slice(0,oldCompare.indexOf("def main():")),prefixNew=compare.slice(0,compare.indexOf("def main():"));
need(prefixOld===prefixNew&&prefixOld.length===29009,"entire original saved-wire reader and all helpers before main unchanged");
evidence.push({kind:"entire strict decoder and SavedAdamDefaultReader prefix",identity:id(prefixNew)});
const numericOld=segment(oldCompare,"    differences=[];counts=","    result=dict(","original numeric join"),numericNew=segment(compare,"    differences=[];counts=","    result=dict(","current numeric join");
need(numericOld===numericNew&&numericNew.length===6862,"entire original numeric and frame comparison region unchanged");
evidence.push({kind:"complete original numeric and frame join region",identity:id(numericNew)});
for(const[name,pin]of Object.entries({"public_wire.py":A.original_wire,"run_native.py":A.original_resource_runner,"basis-resource.py":{bytes:7709,sha256:"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"},"basis-supervisor.py":{bytes:9586,sha256:"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}}))need(eq(id(raw(APP+name)),pin),"whole original transmission supervision or resource file "+name);

const controller=raw(APP+"controller.py"),binding=raw(APP+"build_admission.py"),nativeArchive=raw(NATIVE+"archive.py"),appArchive=raw(APP+"archive.py"),runner=raw(APP+"run_native.py"),wire=raw(APP+"public_wire.py"),cold=raw(NATIVE+"cold.py"),run=raw(NATIVE+"run.py"),sourceCode=raw(NATIVE+"source.py");
const bindingLiteral=/^BINDING=(\{.*\})$/m;
for(const[path,text]of [[APP+"controller.py",controller],[APP+"archive.py",appArchive]]){
const m=bindingLiteral.exec(text);need(m&&eq(JSON.parse(m[1]),id(binding)),"embedded complete current build reader pin "+path);
}
const cm=/^COMMON = (\{.*\})$/m.exec(binding);need(cm&&eq(JSON.parse(cm[1]),id(raw(NATIVE+"common.py"))),"embedded complete current common pin");
for(const[path,fragment,label]of [
[APP+"controller.py",'for name in ("producer-root","gate-root","base","upstream","output")',"complete application CLI"],
[APP+"controller.py",'contract["execution_enabled"] is True',"execution requires explicit activation"],
[APP+"controller.py",'for side in ("a","b"):',"both image sides independently iterated"],
[APP+"controller.py",'binding=B.verify(gate,producer,config)',"complete actual cold verification before staging"],
[APP+"controller.py",'native=None,native_binding_pending=True',"no guessed runtime identity before actual admission"],
[APP+"controller.py",'config.update(native=binding["native"],native_binding_pending=False',"actual image identity assigned only from cold"],
[APP+"controller.py",'report["application_attempted"]=True',"actual application attempt recorded"],
[APP+"controller.py",'command(side+"/native16",argv,output/"processes"/side/"native")',"actual native observer process path"],
[APP+"controller.py",'command(side+"/pure16",argv,output/"processes"/side/"pure")',"actual pure comparison process path"],
[APP+"controller.py",'need(B.verify(gate,producer,config)==binding',"all complete cold evidence rechecked after observations"],
[APP+"controller.py",'result.update(status="FAIL_RETAINED"',"each side failure retained"],
[APP+"controller.py",'C.write_new(side_root/"failure.txt",traceback.format_exc().encode())',"complete side traceback saved"],
[APP+"controller.py",'C.save(side_root/"result.json",result);C.save(output/"run.json",report)',"complete attempted side and registry saved"],
[APP+"controller.py",'report["complete_source_inputs"]=inputs.finish()',"all fixed inputs checked after both attempts"],
[APP+"controller.py",'return int(report["status"]!="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES")',"non-PASS application returns nonzero"],
[APP+"native.py",'NATIVE=None',"native observer has no inherited image constant"],
[APP+"native.py","NATIVE=config['native']","native image from current admitted config"],
[APP+"native.py","production,production_pin=A.admit(a.build_output,Path(config['production_root']),a.output,config)","current actual build admission before every image population"],
[APP+"native.py","binary=Path(production['images'][config['image_side']]['path'])","actual selected side executable used"],
[APP+"native.py","for index,spec in enumerate(plan['cases']):","entire unchanged case population attempted"],
[APP+"native.py","return int(bool(failures))","native case failures propagate"],
[APP+"run_native.py","terminal=P.execute(argv,a.output/'control',1200","original bounded native observer supervision"],
[APP+"run_native.py","terminal['stdout_EOF'] and terminal['stderr_EOF']","both native wrapper EOF requirements"],
[APP+"run_native.py","terminal['stderr_bytes']==0","original empty stderr requirement"],
[APP+"run_native.py","not any(terminal.get(k) for k in BAD)","all original terminal refusal predicates"],
[APP+"run_native.py","resources['profile']==LIMITS","complete original resource profile used"],
[APP+"public_wire.py","env={'PATH':''}","native child keeps empty PATH"],
[APP+"public_wire.py","deadline=time.monotonic()+120","original public command deadline"],
[APP+"public_wire.py","extra,error=self.p.communicate(timeout=15)","original complete EOF timeout"],
[APP+"public_wire.py","need(self.p.returncode==0 and not error and not extra","full normal terminal and clean streams"],
[APP+"public_wire.py","need(pin(self.binary.read_bytes())==self.identity","entire executed native image remains unchanged"],
[APP+"compare.py","current_build=admission_module.verify(Path(config['gate_root']),Path(config['producer_root']),config)","pure comparison rebinds same complete current cold evidence"],
[APP+"compare.py","need(current_build==saved_admission","complete saved and current admission equal"],
[APP+"compare.py","legacy_14_field_Owner_gate_completed=False","public12 scope not relabeled as Owner14"],
[APP+"compare.py","actual_Torch_reexecuted=False","historical Torch scope retained"],
[APP+"compare.py","original_private_environment_reopened=False","historical private files not claimed reopened"],
[APP+"compare.py","original_process_paths_relocated=False","historical process paths retained"],
[APP+"compare.py","complete_original_private_before=outer['before'],complete_original_private_after=outer['after']","both full original physical rows retained"],
[APP+"archive.py",'for name in ("producer-root","root","output")',"complete application archive CLI"],
[APP+"archive.py",'attempted=C.decode(read(root/"run.json")[0])',"archive reads actual attempted application status"],
[APP+"archive.py",'original_application_status=attempted["status"]',"archive preserves original application status"],
[APP+"archive.py",'original_application_qualification=attempted["qualification"]',"archive preserves original scope"],
[APP+"archive.py",'earlier_failure_conclusions_changed=False',"archival success cannot relabel earlier failure"],
[APP+"archive.py",'actual_Torch_reexecuted=False,qualification="TRANSPORT_ONLY"',"archive qualification is transport only"]
])has(path,fragment,label);
const sideLoop=segment(controller,'        for side in ("a","b"):','        complete=all(',"complete two-side loop");
const caught=segment(sideLoop,'            except BaseException as error:','            finally:',"complete per-side failure handler");
need(!/\braise\b/.test(caught),"failed side is saved before continuing the other side");
const commandFunction=segment(controller,'        def command(','        for side in ("a","b"):',"complete inner process wrapper");
need(/\n                raise\n/.test(commandFunction),"inner command failure propagates to the enclosing retained per-side handler");
const completion=segment(controller,'        if complete:','    except BaseException as error:',"successful whole-population accounting");
need(completion.includes("native_case_processes_actual=32")&&completion.includes("frames_actual=25024")&&controller.includes('complete=all(x["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_IMAGE"'),"actual totals assigned only after both full sides pass");
const metadataOnly="need({k:outer['before'][k] for k in ('bytes','sha256')}=={k:outer['after'][k] for k in ('bytes','sha256')}==";
need(compare.includes(metadataOnly)&&!compare.includes("outer['before']==outer['after']")&&!compare.includes("before=get(a.reference/'complete-private-before.json'"),"historical full-row physical differences not confused with identity");
const outer=JSON.parse(raw(APP+"reference-observed/report.json"));
need(eq(identity(outer.before),identity(outer.after))&&outer.before.path!==outer.after.path&&eq(identity(outer.before),{bytes:12793915,sha256:"8b2bd029ee375d5f916a118fed2ee74b9b013433216cc327682c9bd086ba64fd"}),"actual original small outer report supports exact metadata-only historical identity");
evidence.push({kind:"historical-reference boundary",outer:id(raw(APP+"reference-observed/report.json")),original_before_path:outer.before.path,original_after_path:outer.after.path,original_shared_identity:identity(outer.before),physical_rows_preserved_in_original_raw:true,private_contents_received_by_this_peer:false});
for(const[path,fragment,label]of [
[APP+"build_admission.py",'tuple(row["phase"] for row in registry["phases"])==run.NORMAL',"all seven actual phases required"],
[APP+"build_admission.py",'registry["failed_phases"]==[]',"no failed actual source/native phase"],
[APP+"build_admission.py",'registry["qualification"]=="HOLD" and registry["runtime_qualified"] is False',"build-only original qualification accepted without promotion"],
[APP+"build_admission.py",'row["argv"]==run.command(row["phase"],build_root,base,upstream,contract)',"complete seven actual argv matched to producer"],
[APP+"build_admission.py",'original.check_receipt(row["process_receipt"],build_root/"processes"/row["phase"])',"complete original receipt gate for all seven phases"],
[APP+"build_admission.py",'proof,source_binding=source.bind(build_root/"admission",base,contract)',"full actual source proof rebound"],
[APP+"build_admission.py",'actual["application_compiler_linker_children"]==128',"all128 runtime native children required"],
[APP+"build_admission.py",'actual["separately_recorded_fresh_linker_children"]==8',"eight fresh linker children kept separate"],
[APP+"build_admission.py",'actual["complete_source_phase"]==dict(report=pin(admitted_raw),binding=source_binding)',"whole actual source report and physical binding joined"],
[APP+"build_admission.py",'reports[side],snapshots[side]=original.check_native(native_dir,contract)',"complete original native acceptance retained on both sides"],
[APP+"build_admission.py",'cold.check_native_arguments(native_dir,reports[side],contract)',"original exact native argv/cwd/environment validation"],
[APP+"build_admission.py",'len(actual["supervised_processes"])==4',"all four actual partition/native wrapper receipts"],
[APP+"build_admission.py",'snapshots==actual["physical_build_files"]',"entire actual build physical roster compared"],
[APP+"build_admission.py",'partitions==actual["complete_partition_files"]',"entire actual partition physical roster compared"],
[APP+"build_admission.py",'images["a"]["identity"]==images["b"]["identity"]==actual["native"]',"same actual independently produced A/B image"],
[APP+"build_admission.py",'len(comparisons)==130 and comparisons==actual["complete_compared_files"]',"all130 full paired files compared"],
[APP+"build_admission.py",'left==right and (lf["stat"]["st_dev"],lf["stat"]["st_ino"])!=(rf["stat"]["st_dev"],rf["stat"]["st_ino"])',"byte-equal images/files with distinct real inodes"],
[APP+"build_admission.py",'facts=inputs.finish()',"all physical fixed inputs reread"],
[NATIVE+"cold.py",'proof["complete_partition"]["current"]["complete_original_source_check"].items()', "exact source proof keys exported by producer and consumed by cold"],
[NATIVE+"cold.py",'need(len(report["processes"]) == 64',"63 actual compiler receipts plus one actual linker per image"],
[NATIVE+"cold.py",'row["environment"] == {"PATH": ""} and row["timeout_seconds"] == 120',"all native children retain original environment and timeout"],
[NATIVE+"source.py",'complete_partition=dict(current=dict(complete_original_source_check=source_fields))',"full source proof interface matches cold and application"],
[NATIVE+"source.py",'literal["actual_original_patch_controls"] == 4',"actual original four patch controls remain required"],
[NATIVE+"source.py",'literal["original_ssa_slot_limit"] == 2047',"original SSA limit retained"],
[NATIVE+"source.py",'len(literal["complete_support_import_ABIs"]["owners"]) == 21',"complete actual21 Owner imports bound"],
[NATIVE+"source.py",'literal["old_global_prediction_accepted"] is False',"old global threshold remains refused"],
[NATIVE+"source.py",'independent["processes"] == [] and independent["units"] == []',"source-only check has no invented native children"]
])has(path,fragment,label);
for(const path of [APP+"archive.py",NATIVE+"archive.py"]){
for(const frag of ['names = files_below(root)','member.mode = fact["mode"]','archive.addfile(member, io.BytesIO(raw))','files_below(root) == names','raw == original and identity(raw) == row["identity"]','fact["stat"] == row["physical"]'])
has(path,frag,"complete mode-preserving archive and readback "+path+" "+frag);
}
need(nativeArchive.includes("RAW_PART = 900000")&&nativeArchive.includes("MAX_STREAM = 1 << 20")&&nativeArchive.includes("MAX_ENCODED = 4 << 20")&&nativeArchive.includes("MAX_FILE = 16 << 20")&&nativeArchive.includes("MAX_SELECTED = 64 << 20"),"native inline transport original capacities retained separately from full archive");

const oldPaths={source:NATIVE+"source.py",native_contract:NATIVE+"contract.json",application_contract:APP+"contract.json",workflow:WF};
need(D.original_complete_draft_retained===true&&D.no_Python_native_or_Torch_executed===true&&D.activation_enabled===false,"known source-shape mistake retained and correction is still source-only");
const textGroups=new Map();
for(const edit of D.complete_source_result.complete_text_edits){if(!textGroups.has(edit.path))textGroups.set(edit.path,[]);textGroups.get(edit.path).push(edit);}
need(textGroups.size===2&&textGroups.get(NATIVE+"source.py").length===2&&textGroups.get(WF).length===5,"only two full source edits and five complete workflow text edits");
for(const[path,edits]of textGroups){
const key=Object.keys(oldPaths).find(k=>oldPaths[k]===path);let text=D.complete_old_changed_files[key];const original=text;
need(typeof text==="string"&&/^[\x00-\x7f]*$/.test(text)&&/^[\x00-\x7f]*$/.test(raw(path)),"complete ASCII text coordinates "+path);
for(const e of edits){
need(eq(id(text),e.before_source),"complete correction source before "+e.label);
const positions=[];let at=0;for(;;){const x=text.indexOf(e.before,at);if(x<0)break;positions.push(x);at=x+e.before.length;}
need(e.before.length>0&&eq(positions,e.positions),"every exact complete edit position "+e.label);
text=text.split(e.before).join(e.after);
need(eq(id(text),e.after_source),"complete correction source after "+e.label);
}
need(text===raw(path)&&text===D.complete_new_files[path],"complete final source text equals frozen new file "+path);
let global=text,coordinate=text;
for(const e of [...edits].reverse()){
const spots=[];let at=0;for(;;){const x=global.indexOf(e.after,at);if(x<0)break;spots.push(x);at=x+e.after.length;}
need(spots.length===e.positions.length,"complete inverse global occurrence count "+e.label);
global=global.split(e.after).join(e.before);
for(let i=e.positions.length-1;i>=0;i--){
const p=e.positions[i]+i*(e.after.length-e.before.length);
need(coordinate.slice(p,p+e.after.length)===e.after,"complete inverse coordinate "+e.label+"/"+i);
coordinate=coordinate.slice(0,p)+e.before+coordinate.slice(p+e.after.length);
}
need(eq(id(global),e.before_source)&&eq(id(coordinate),e.before_source),"both entire inverse identities "+e.label);
}
need(global===original&&coordinate===original,"both entire old text inverses "+path);
evidence.push({kind:"complete source correction inverse",path,before:id(original),after:id(text),edits:edits.length});
}
for(const[key,path]of [["native_contract",NATIVE+"contract.json"],["application_contract",APP+"contract.json"]]){
const original=D.complete_old_changed_files[key],obj=JSON.parse(original),edits=D.complete_source_result.complete_contract_edits.filter(e=>e.path===path);
need(edits.length===(key==="native_contract"?1:3),"minimal complete contract edit population "+path);
for(const e of edits){let parent=obj;for(const k of e.field.slice(0,-1))parent=parent[k];const field=e.field.at(-1);need(eq(parent[field],e.before),"complete prior contract field "+e.field.join("/"));parent[field]=e.after;}
need(JSON.stringify(obj,null,2)+"\n"===raw(path),"entire new contract generated exactly "+path);
for(const e of [...edits].reverse()){let parent=obj;for(const k of e.field.slice(0,-1))parent=parent[k];need(eq(parent[e.field.at(-1)],e.after),"inverse contract field "+e.field.join("/"));parent[e.field.at(-1)]=e.before;}
need(JSON.stringify(obj,null,2)+"\n"===original,"entire original contract inverse "+path);
}
const oldApp=JSON.parse(D.complete_old_changed_files.application_contract);
const unchangedKeys=Object.keys(A).filter(k=>!["native_contract","native_producer_files"].includes(k));
for(const key of unchangedKeys)need(eq(A[key],oldApp[key]),"complete original application contract policy preserved "+key);
const unchangedCodePaths=[...roster.keys()].filter(p=>p.startsWith(APP)&&p!==APP+"contract.json");
for(const p of unchangedCodePaths){const prev=old.production_files.find(x=>x.path===p);need(prev&&eq(identity(prev),identity(roster.get(p))),"final correction leaves complete application artifact pin unchanged "+p);}
need(D.complete_source_result.old_shape_rejection_observed_in_native===false,"static shape blocker not mislabeled as actual native failure");
has(NATIVE+"source.py",'and cfg["original_unit_group38"] == parent_plan["unit_roster"][39]',"projection repair retains complete parent ABI row");
has(NATIVE+"source.py",'expected_units = [dict(name=row["name"], path=row["path"], source=row["source"], changed=ordinal == 39)',"projection repair explicitly adapts only four producer fields");
has(NATIVE+"source.py",'report["complete_unit_roster"] == hosted["complete_unit_roster"] == expected_units',"complete original and actual composition summaries bind the same projection");
const workflow=raw(WF),steps=workflow.split(/^      -\s*$/m).slice(1);
need(steps.length===20&&/^    if: "false"$/m.test(workflow),"complete20-step workflow remains disabled");
need(/^    timeout-minutes: 360$/m.test(workflow)&&!/^    env:/m.test(workflow),"original job time bound and no job-level runner context");
const match=(text,key)=>{const r=new RegExp("^        "+key+": (.*)$","m").exec(text);return r?JSON.parse(r[1]):null;};
need(match(steps[0],"uses")==="actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"&&steps[0].includes('ref: "$'+'{{ github.sha }}"'),"complete current producer checkout");
need(steps[1].includes('ref: "'+A.baseline_commit+'"')&&steps[1].includes('path: ".toolchain/object-stream-baseline"'),"fixed original baseline checkout");
need(steps[2].includes('repository: "TrillionniumFoundation/Hepta"')&&steps[2].includes('ref: "'+A.upstream_commit+'"')&&steps[2].includes('path: ".toolchain/hepta"'),"fixed original upstream checkout");
const start=workflow.indexOf("          pins = {"),end=workflow.indexOf("\n          for name, pin in pins.items():",start);
need(start>=0&&end>start,"whole workflow source pin dictionary boundaries");
const pins=JSON.parse(workflow.slice(start+"          pins = ".length,end).trim()),expected={};
function addPins(prefix,map){for(const[k,p]of Object.entries(map)){const path=prefix+k;if(Object.hasOwn(expected,path))need(eq(expected[path],p),"duplicate inherited source pin agrees "+path);expected[path]=p;}}
addPins("",NC.repository_inputs);addPins(NATIVE,NC.local_inputs);addPins("",{[NATIVE+"contract.json"]:id(raw(NATIVE+"contract.json"))});addPins(APP,A.files);addPins("",{[APP+"contract.json"]:id(raw(APP+"contract.json"))});
need(Object.keys(pins).length===270&&eq(Object.keys(pins).sort(),Object.keys(expected).sort()),"whole270 declared source pins with no omitted or substituted key");
const sparseAt=steps[0].indexOf("          sparse-checkout: |\n");need(sparseAt>=0,"complete sparse input population present");
const sparse=steps[0].slice(sparseAt+"          sparse-checkout: |\n".length).split("\n").map(s=>s.trim()).filter(Boolean);
for(const[path,pin]of Object.entries(pins))need(eq(pin,expected[path])&&sparse.some(root=>path===root||path.startsWith(root+"/")),"whole workflow pin and checkout coverage "+path);
const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"],ids=["source","linker_source","toolchain","streamed_a","streamed_b","linker_bind","cold"];
const baseFlags=' --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3777-adam-order"';
for(let i=0;i<7;i++)need(match(steps[i+3],"id")===ids[i]&&steps[i+3].includes("python3.12 -I -S -B "+NATIVE+"run.py --phase "+phases[i]+baseFlags)&&!steps[i+3].includes("continue-on-error"),"original exact source/native phase CLI "+phases[i]);
need(match(steps[10],"id")==="adam"&&match(steps[10],"if")==="success() && steps.cold.outcome == 'success'"&&!steps[10].includes("continue-on-error"),"application starts only after complete cold and keeps failure outcome");
const appCommand='python3.12 -I -S -B '+APP+'controller.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3777-adam-order" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --output "$RUNNER_TEMP/hia-main3777-adam16-application" --contract-sha256 '+id(raw(APP+"contract.json")).sha256;
need(steps[10].includes(appCommand),"all real application CLI arguments and whole final contract pin");
need(match(steps[11],"id")==="custody"&&match(steps[11],"if")==="always()"&&steps[11].includes("run.py --phase custody"+baseFlags),"original custody follows both application attempts");
need(match(steps[12],"id")==="archive"&&match(steps[12],"if")==="always()"&&steps[12].includes('--contract-sha256 '+id(raw(NATIVE+"contract.json")).sha256),"always whole native archive uses exact final contract");
need(match(steps[13],"id")==="application_archive"&&match(steps[13],"if")==="always() && steps.adam.outcome != 'skipped'"&&steps[13].includes('--contract-sha256 '+id(raw(APP+"contract.json")).sha256),"whole application archive runs for every attempted outcome");
const uploads=[14,15,17,18];
need(steps.filter(s=>s.includes("continue-on-error: true")).length===4,"only four original upload attempts can continue on error");
for(const i of uploads)need(steps[i].includes('uses: "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"')&&steps[i].includes('if-no-files-found: "error"')&&steps[i].includes("include-hidden-files: true")&&steps[i].includes("continue-on-error: true"),"original complete archive upload policy "+i);
need(match(steps[15],"if")==="always() && steps.upload.outcome == 'failure'"&&match(steps[18],"if")==="always() && steps.application_upload.outcome == 'failure'"&&steps[15].includes("overwrite: true")&&steps[18].includes("overwrite: true"),"each archive permits only its original one failed-upload retry");
for(const i of [16,19])need(!steps[i].includes("continue-on-error")&&steps[i].includes('assert os.environ[selected + "_OUTCOME"] == "success"')&&steps[i].includes('"earlier_failure_conclusions_changed":False')&&/^        env:$/m.test(steps[i]),"strict finalized artifact identity and original prior outcome "+i);
need(match(steps[19],"if")==="always() && steps.adam.outcome != 'skipped'","application finalizer distinguishes not attempted from success");
const result={schema:"heptatorch.main3777-adam-order.final-application-interface-peer.v1",status:"PASS_LIMITED_COMPLETE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
scope:"Finite full-source interface and original-region preservation review. No Python/native/Torch/HIA process, source producer, planner, reference observation or original generic control was executed.",
current_source:source,Owner_source:owner,complete_reviewed_source_pins:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,id(r)])),
original_observer:id(oldNative),original_strict_reader:id(oldCompare),original_unchanged_regions:evidence,
final_four_file_correction:id(input.final_delta),complete_workflow:id(workflow),complete_app_contract:id(raw(APP+"contract.json")),complete_native_contract:id(raw(NATIVE+"contract.json")),
whole_source_files_received:31,declared_workflow_input_pins_checked:270,workflow_steps:20,
all_original_cases:16,cycles_per_image:128,snapshots_per_image:3104,frames_per_image:12512,
public_fields_compared:12,original_reference_fields_archived:14,original_numeric_policy:policy,
original_whole_reference_pin:A.fixed_reference,historical_reference_reexecuted:false,private_reference_package_received_by_this_peer:false,
original_observe_unchanged:true,original_strict_reader_prefix_unchanged:true,original_numeric_and_wire_join_unchanged:true,
separate_runtime_native_children_planned:128,separate_fresh_linker_children_planned:8,native_application_processes_planned:32,
actual_new_runtime_image:null,actual_new_Adam16_result:null,execution_enabled:false,
known_old_source_shape_failure_retained:true,source_preflight_actual_receipt_is_separate:true,
confirmed_new_production_blockers:[],requires_original_runtime_gates:true,qualification:"HOLD_ACTUAL_SUCCESSOR_NATIVE_AND_ADAM16",
no_source_or_report_writes_to_producer:true,refs_written:false};
return result;
}
