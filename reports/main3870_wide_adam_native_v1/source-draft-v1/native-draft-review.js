function reviewWide3870NativeDraft(packet, U) {
"use strict";const id=typeof U==="function"?U:U.identity,checks=[];
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,name){checks.push({name,ok:!!ok});if(!ok)throw Error(name);}
function body(raw,name){const marker="def "+name+"(",p=raw.startsWith(marker)?0:raw.indexOf("\n"+marker)+1;need(p>0||raw.startsWith(marker),"full function "+name);const tail=raw.slice(p),m=/\n(?=def [A-Za-z_]|class [A-Za-z_]|if __name__)/.exec(tail);return tail.slice(0,m?m.index:tail.length);}
const result=new Function("return ("+packet.generator+");")()(packet.input,U);
need(eq(result,packet.expected),"complete generated output exactly equal");
const F=result.files,O=packet.input.parent_files,C=result.contract,P=JSON.parse(O["contract.json"]);
need(Object.keys(F).length===16,"entire16-file native draft");
for(const[name,raw]of Object.entries(F)){need(raw===packet.expected.files[name],"entire output "+name);if(name!=="contract.json")need(eq(C.local_inputs[name],id(raw)),"complete local pin "+name);}
for(const row of packet.roster)need(eq(id(F[row.path.slice(C.namespace.length+1)]),{bytes:row.bytes,sha256:row.sha256}),"actual frozen file "+row.path);
for(const key of ["limits","source_partition_limits","source_packing_limits","compiler","linker","Owner_source","RNG_source","original_Owner_source","base_inputs","recorded_builder","qualified_streamed_linker"])need(eq(C[key],P[key]),"entire original contract "+key);
for(const key of ["native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes","units","cold_builds","expected_application_compiler_linker_children","Owner_imports"])need(C[key]===P[key],"unchanged original budget/count "+key);
need(C.candidate.bytes===12638503&&C.candidate.sha256==="a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d","exact a7f0 source");
need(C.functions===3870&&C.total_native_defined_functions===3898&&C.global_exports===3881&&C.import_declarations===5842,"exact3870 scoped populations");
need(C.native_execution_enabled===false&&C.source_preflight_actual_receipt===null&&C.current_runtime_image===null&&C.current_runtime_ELF===null&&C.current_runtime_stack===null,"inactive with actual receipt/image/ELF/stack unknown");
need(C.source_publication_commit===C.source_preparation_publication_commit&&C.source_publication_commit==="9dcf7638f34aed44f97ab37365f894eec74dbba0","actual fixed source publication only");
need(eq(C.original_global_source_prediction,{threshold:32768,predicate:"external_calls < 32768",external_calls:39504,accepted:false}),"strict old source global refusal");
need(F["qualified-linker.json"]===O["qualified-linker.json"]&&F["native-build-edits.json"]===O["native-build-edits.json"],"complete actual finite linker and eight-edit builder untouched");
for(const name of ["linker.py","native_build.py"])need(F[name].split(id(F["common.py"]).sha256).join(id(O["common.py"]).sha256)===O[name],"entire original native module except common pin "+name);
for(const name of ["read","identity","decode","relative","state","save","write_new","environment","apply_edits"])need(body(F["common.py"],name)===body(O["common.py"],name),"entire original helper "+name);
function translate(raw){for(const[a,b]of [["3777","3870"],["3805","3898"],["3788","3881"],["5513","5842"],["42250","43366"],["38026","39504"]])raw=raw.replace(new RegExp("\\b"+a+"\\b","g"),b);return raw.split("main3777").join("main3870").split("MAIN3777").join("MAIN3870").split(id(O["common.py"]).sha256).join(id(F["common.py"]).sha256);}
for(const name of ["cold.py","run.py","stage.py","custody.py"])need(F[name]===translate(O[name]),"entire original native controller except target identities "+name);
need(body(F["cold.py"],"check_native_arguments")===body(O["cold.py"],"check_native_arguments"),"complete actual argv/cwd/PATH/120s checks");
need(F["source.py"].includes(O["source.py"].match(/SOURCE_FIELDS = \([\s\S]*?\)\n/)[0]),"all original source fields unchanged");
for(const name of ["files_below","bounded_read","ranges","encode","chunks"])need(body(F["archive.py"],name)===body(O["archive.py"],name),"entire original archive helper "+name);
need(body(F["archive.py"],"main")===translate(body(O["archive.py"],"main")),"complete original archive/mode/full payload readback");
for(const text of ["RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","CHUNK = 16384","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20"])need(F["archive.py"].includes(text),"unaltered original transport bound "+text);
const D=JSON.parse(F["source-preflight-context-edits.json"]);need(D.complete_original===packet.input.spec.preflight_verifier&&D.complete_current===F["source_preflight.py"],"complete verifier source endpoints");
let inverse=D.complete_current;for(const edit of [...D.edits].reverse()){need(inverse.split(edit.after).length===2,"unique verifier inverse");inverse=inverse.replace(edit.after,edit.before);}need(inverse===D.complete_original,"whole verifier inverse");
for(const name of ["read","identity","decode","verify_inputs","before","export"])need(body(D.complete_original,name)===body(D.complete_current,name),"original verifier helper "+name);
need(body(D.complete_current,"after").replace('source_publication=os.environ.get("GITHUB_SHA")','source_publication=os.environ["GITHUB_SHA"]')===body(D.complete_original,"after"),"every original after source predicate unchanged");
need(packet.input.spec.fixed_original_supervisor.raw.includes("env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}"),"complete actual original clean environment source");
need(F["compose.py"].includes("status = preparer.main()")&&F["compose.py"].includes("finally:\n        sys.argv = original_argv")&&!F["compose.py"].includes("preparer.prepare("),"real original CLI and argv finally");
need(F["compose.py"].includes("verifier.before(common.ROOT, output, manifest)")&&F["compose.py"].includes("verifier.after(common.ROOT, output, manifest)"),"whole before/after verifier called");
need(F["source.py"].includes("old.check_receipt(receipt, directory)")&&F["source.py"].includes('receipt["timeout_seconds"] == 1800'),"original supervisor EOF and timeout predicates");
for(const phrase of ['len(expected_rows) == 3898','highest_ssa_slot"] <= 2047','plan["total_call_sites"] == 43366','len(support["imports"]) == 21','report["unchanged_parent_functions"] == component["unchanged_parent_functions"] == 3757','len(report["added_functions"]) == 93','len(set(report["changed_parent_functions"])) == 20'])need(F["source.py"].includes(phrase),"precise whole source boundary "+phrase);
for(const[path,pin]of Object.entries(packet.input.spec.preflight_manifest.inputs))need(eq(C.repository_inputs[path],pin),"unchanged source input "+path);
need(Object.keys(packet.input.spec.preflight_manifest.inputs).length===107,"all107 original inputs");
for(const[name,row]of Object.entries(result.ledgers)){need(eq(id(row.complete_original),row.original)&&eq(id(row.complete_current),row.current),"whole ledger endpoints "+name);let raw=row.complete_original;for(const e of row.edits){need(eq(id(raw),e.before_source)&&raw.split(e.before).length-1===e.count,"whole edit before "+name);raw=raw.split(e.before).join(e.after);need(eq(id(raw),e.after_source),"whole edit after "+name);}need(raw===row.complete_current,"whole forward "+name);for(const e of [...row.edits].reverse()){need(raw.split(e.after).length-1===e.count,"inverse multiplicity "+name);raw=raw.split(e.after).join(e.before);}need(raw===row.complete_original,"whole inverse "+name);}
return{schema:"heptatorch.wide3870.native-draft.complete-source-review.v1",status:"PASS_COMPLETE_SOURCE_DRAFT_ONLY",checks:checks.length,complete_checks:checks,files:Object.fromEntries(Object.entries(F).map(([n,r])=>[n,id(r)])),source:C.candidate,functions:3870,units:63,planned_runtime_children:128,separate_fresh_linker_children:8,actual_CPython_receipt:null,actual_runtime_image:null,actual_ELF:null,actual_stack:null,native_executed:false,Python_executed:false,Torch_executed:false,workflow_created:false,qualification:"HOLD"};
}