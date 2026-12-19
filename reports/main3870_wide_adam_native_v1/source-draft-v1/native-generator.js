function deriveWideAdam3870NativeDraft(input, U) {
"use strict";
const id=typeof U==="function"?U:U.identity;
function need(v,m){if(!v)throw Error(m);}
const files={},ledgers={};
const old=input.parent_files;
const oldCommon=id(old["common.py"]).sha256;
function put(name,raw){need(typeof raw==="string","complete source "+name);files[name]=raw;}
function editSet(name,changes){
 let raw=old[name],rows=[];
 for(const c of changes){const before=c[0],after=c[1],count=raw.split(before).length-1;need(count>0&&before!==after,name+" edit found");
 const start=raw,positions=[];let i=-1;while((i=raw.indexOf(before,i+1))>=0)positions.push(i);
 raw=raw.split(before).join(after);rows.push({before,after,count,before_source:id(start),after_source:id(raw),positions});}
 let back=raw;
 for(const row of [...rows].reverse()){need(back.split(row.after).length-1===row.count,name+" unique global inverse");back=back.split(row.after).join(row.before);}
 need(back===old[name],name+" complete inverse");
 ledgers[name]={complete_original:old[name],complete_current:raw,original:id(old[name]),current:id(raw),edits:rows,complete_inverse_equal:true};put(name,raw);
}
const spec=input.spec,NS=spec.namespace,SN=spec.source_namespace;
const sourceLine='SOURCE = dict(bytes=12194906, sha256="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42")';
editSet("common.py",[
 [sourceLine,'SOURCE = dict(bytes=12638503, sha256="'+spec.source.sha256+'")'],
 ['"heptatorch.main3777.streamed-linker.complete-native-build-contract.v1"','"heptatorch.main3870.wide-adam.complete-native-build-contract.v1"'],
 ['contract["functions"] == 3777','contract["functions"] == 3870'],
 ['fixed main3777 streamed-linker build candidate','fixed wide Adam3870 streamed-linker build candidate']
]);
const commonPin=id(files["common.py"]);
function finish(name,raw,reason){
 ledgers[name]={complete_original:old[name],complete_current:raw,original:id(old[name]),current:id(raw),
   edits:[{before:old[name],after:raw,count:1,before_source:id(old[name]),after_source:id(raw),positions:[0],reason}],
   complete_inverse_equal:raw.replace(raw,old[name])===old[name]};
 put(name,raw);
}
function commonBound(raw){need(raw.includes(oldCommon),"old common source pin");return raw.split(oldCommon).join(commonPin.sha256);}
function numeric(raw){
 for(const [a,b]of [["3777","3870"],["3805","3898"],["3788","3881"],["5513","5842"],["42250","43366"],["38026","39504"]])
   raw=raw.replace(new RegExp("\\b"+a+"\\b","g"),b);
 return raw.split("main3777").join("main3870").split("MAIN3777").join("MAIN3870");
}
let compose=old["compose.py"];
const first=compose.indexOf("def compose("),last=compose.indexOf("\n\ndef main():",first);
need(first>=0&&last>first,"full original compose definition");
compose=compose.slice(0,first)+spec.compose_body+compose.slice(last);
compose=commonBound(numeric(compose));
finish("compose.py",compose,"original prepare.main CLI plus unchanged before/after source verification; restore argv in finally");
let source=old["source.py"].slice(0,old["source.py"].indexOf("def complete_report("));
source=commonBound(numeric(source))+spec.source_tail;
finish("source.py",source,"original API and SOURCE_FIELDS, exact six-stage source/report/facts binding, one supervised prepare chain");
for(const name of ["cold.py","run.py","stage.py","custody.py"]){
 const raw=commonBound(numeric(old[name]));
 finish(name,raw,"only target namespace/count/status/common pin; original native/tool/receipt predicates retained");
}
for(const name of ["linker.py","native_build.py"])editSet(name,[[oldCommon,commonPin.sha256]]);
let archive=commonBound(numeric(old["archive.py"]));
const before='"admission/literal/source-admission.json", "admission/literal/composition.json", "admission/frozen63/partition.json",\n                "admission/frozen63/manifest.json", "admission/independent-source/build.json",';
const after='"admission/wide-source/result.json", "admission/wide-source/input-custody-before.json",\n                "admission/wide-source/input-custody-after.json", "admission/wide-source/prepared/report.json",\n                "admission/wide-source/prepared/source/source-admission.json",\n                "admission/wide-source/prepared/source/composition.json",\n                "admission/wide-source/prepared/partition/partition.json",\n                "admission/wide-source/prepared/partition/manifest.json",\n                "admission/wide-source/prepared/independent-check-only/build.json",\n                "admission/wide-source/prepared/source/source.failure.json",\n                "admission/wide-source/prepared/failure.json",';
need(archive.split(before).length===2,"exact old source archive selection");
archive=archive.replace(before,after);
finish("archive.py",archive,"actual source paths; archive bytes/readback/900k/1MiB/4MiB/16MiB/64MiB unchanged");
const verifierBefore=spec.preflight_verifier;
let verifier=verifierBefore;
const contextOld='return {key: os.environ[key] for key in names}';
const contextNew='return {key: os.environ[key] for key in names if key in os.environ}';
need(verifier.split(contextOld).length===2,"one complete source context");
verifier=verifier.replace(contextOld,contextNew);
need(verifier.split('source_publication=os.environ["GITHUB_SHA"]').length===2,"one source publication");
verifier=verifier.replace('source_publication=os.environ["GITHUB_SHA"]','source_publication=os.environ.get("GITHUB_SHA")');
need(verifier.replace(contextNew,contextOld).replace('source_publication=os.environ.get("GITHUB_SHA")','source_publication=os.environ["GITHUB_SHA"]')===verifierBefore,"complete context inverse");
put("source_preflight.py",verifier);
put("source-preflight-context-edits.json",JSON.stringify({
 schema:"heptatorch.wide3870.source-preflight-supervised-context.v1",
 original:id(verifierBefore),current:id(verifier),complete_original:verifierBefore,complete_current:verifier,
 edits:[{before:contextOld,after:contextNew},{before:'source_publication=os.environ["GITHUB_SHA"]',after:'source_publication=os.environ.get("GITHUB_SHA")'}],
 original_supervisor:input.spec.fixed_original_supervisor.pin,
 reason:"The unchanged supervisor passes only PATH/LANG/LC_ALL; missing GITHUB fields stay absent and publication stays null. Outer run.json records actual official context. No environment or source predicate is widened.",
 complete_inverse_equal:true
},null,2)+"\n");
put("native-build-edits.json",old["native-build-edits.json"]);
put("qualified-linker.json",old["qualified-linker.json"]);
const C=JSON.parse(old["contract.json"]);
C.schema="heptatorch.main3870.wide-adam.complete-native-build-contract.v1";
C.qualification="HOLD_WIDE3870_ACTUAL_CPYTHON_SOURCE_RECEIPT_AND_INDEPENDENT_NATIVE_BUILDS";
C.namespace=NS;C.source_namespace=SN;C.source_publication_commit=spec.source_publication;C.source_preparation_publication_commit=spec.source_publication;
C.candidate=spec.source;C.functions=3870;C.units=63;C.total_native_defined_functions=3898;C.global_exports=3881;C.import_declarations=5842;
C.partition_name="main-wide-adam3870-complete-v1";C.partition_prefix="main_wide_adam3870_v1";
for(const [k,p]of Object.entries({source_plan_path:"complete-plan.json",partitioner_path:"partition.py",affinity_builder_path:"build_portable.py",rng_path:"units/rng03.hepta",owners_path:"units/owners.hepta",source_index_path:"source-index.json",facts_path:"facts.json",source_preparer_path:"prepare.py",source_composer_path:"compose.py",source_preparation_lock_path:"source-lock.json",core_composition_lock_path:"composition.json"}))C[k]=SN+"/"+p;
C.source_parts=input.source_index.parts.map(row=>({...row,path:SN+"/"+row.path}));
C.composition_parent=spec.composition_parent;delete C.composition_parents;
C.original_global_source_prediction.external_calls=39504;
C.source_preflight_manifest_path="tools/current_runtime/main3870_wide_adam_preflight_v1/input-pins.json";
C.source_preflight_original_verifier_path="tools/current_runtime/main3870_wide_adam_preflight_v1/verify.py";
C.source_preflight_actual_receipt=null;C.source_preflight_qualification_required=true;
C.current_runtime_image=null;C.current_runtime_ELF=null;C.current_runtime_stack=null;
C.native_execution_enabled=false;
C.workflow_path=".github/workflows/hia-main3870-wide-adam-native.yml";
C.scope="Exact wide-option Adam3870 a7f0b9 source with unchanged26483-byte21-import Owner; real six-stage source composition,63 frozen units and original check-only precede two independent fresh streamed-linker runtime builds. Actual source preflight receipt remains required. Historical linker finite qualification is preserved; no c55d/8492 runtime or numerical qualification transfers.";
C.source_supervised_processes=1;C.source_same_process_original_calls=["prepare.main","partition.main","build.main(--check-only)"];
C.original_Adam16_gate_unchanged=true;C.wide_application_entry_pending=true;
C.wide_fixtures={public48:{cases:48,cycles:384,snapshots:9312,protocol:"HTOPT066",native_public_fields:12,reference_archived_fields:14},public8:{cases:8,cycles:64,snapshots:1552,protocol:"HTOPT065",native_public_fields:12,reference_archived_fields:14},option_domain:{records:426,option:280,defaults:146,standalone_defaults_not_runtime_export:true},four_prior_pow_differences_preserved:true,actual_results:null};
C.basis_checker_paths={structure:SN+"/checkers/basis-source-checker.py",dense:SN+"/checkers/basis-dense-builder.py",ssa:SN+"/checkers/basis-ssa-slot-checker.py"};
const retained=Object.fromEntries(Object.entries(C.repository_inputs).filter(([path])=>
 path.startsWith("tools/current_runtime/linker_image16_object_stream_")||
 path===".github/workflows/hia-linker-image16-object-stream-native.yml"||
 path.startsWith("tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/")));
C.repository_inputs={...retained,...spec.preflight_manifest.inputs};
for(const p of [C.source_preflight_manifest_path,C.source_preflight_original_verifier_path]){
 const row=input.production_roster.find(x=>x.path===p);need(row,"original full preflight input "+p);
 C.repository_inputs[p]={bytes:row.bytes,sha256:row.sha256};
}
put("README.md",input.readme);
C.local_inputs=Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,id(raw)]));
put("contract.json",JSON.stringify(C,null,2)+"\n");
need(JSON.stringify(C.limits)===JSON.stringify(JSON.parse(old["contract.json"]).limits),"original native limits");
need(JSON.stringify(C.base_inputs)===JSON.stringify(JSON.parse(old["contract.json"]).base_inputs),"original baseline inputs");
need(C.Owner_source.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","exact Owner");
need(C.qualified_streamed_linker.native.sha256==="410f1890d5108d41ea212162fcee29b29ec084d38c348ed8bcf32e8f6f397196","actual linker retained");
need(C.recorded_builder.sha256==="2ada46c48f90ebf8363b05f08287dc8f5137a0bcf2f9cb4d705e1aa211652b9c","exact8-edit builder");
return {schema:"heptatorch.wide3870.complete-native-inactive-source-draft.v1",files,ledgers,contract:C,
 native_execution_enabled:false,source_preflight_received:false,actual_runtime_image:null,
 actual_ELF:null,actual_stack:null,source_generation_only:true};
}