function buildMain3908PartialSourcePackage(input,U) {
"use strict";
const need=(x,m)=>{if(!x)throw Error(m);},equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const NS="tools/current_runtime/main3908_original35_qualification_v1",TN="tests/main3908_original35_candidate_v1";
const numeric=new Function(input.numeric_program+"\nreturn deriveMain3908NumericAdapters;")()(input.numeric_input,U);
const f64=new Function(input.f64_program+"\nreturn deriveCandidateF64View;")()(input.f64_input,U);
const physical=new Function(input.physical_program+"\nreturn deriveMain3908F64Physical;")()(input.physical_input,U);
need(input.canonical_parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287","fixed canonical parent");
const profile=JSON.parse(input.profile_raw);
need(profile.name==="main3908"&&profile.candidate.units===64&&profile.candidate.functions===3908&&profile.candidate.native.sha256==="29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166","distinct original3908 provider identity");
need(equal(U.identity(input.provider_raw),input.f64_input.provider),"whole current F64 provider pin");
need(input.context_raw.includes(JSON.stringify(U.identity(input.provider_raw))),"context complete provider pin");
const files={};
files[NS+"/profile.json"]=input.profile_raw;
files[NS+"/candidate.py"]=input.provider_raw;
files[TN+"/__init__.py"]=input.init_raw;
files[TN+"/context.py"]=input.context_raw;
files[TN+"/f64_view.py"]=f64.complete_current;
files[physical.path]=physical.complete_after;
for(const [p,raw]of Object.entries(numeric.files))files[p]=raw;
files[NS+"/source-check.py"]=input.checker_raw;
files[NS+"/source-ledger.json"]=input.ledger_raw;
files[NS+"/source-evidence/prior-provider-ABI.py"]=input.prior_provider_raw;
files[NS+"/source-evidence/owners.hepta"]=input.owner_raw;
files[NS+"/source-evidence/Owner-plan.json"]=input.owner_plan_raw;
files[NS+"/source-evidence/public-cli.json"]=input.historical_public_raw;
const owner=JSON.parse(input.owner_plan_raw);
need(owner.name==="owners"&&equal(owner.source,U.identity(input.owner_raw))&&Object.keys(owner.imports).length===21,"actual whole Owner and21 imports");
const hist=profile.original_qualified_native_evidence.report;
need(equal(U.identity(input.historical_public_raw),{bytes:hist.bytes,sha256:hist.sha256}),"unaltered historical public record");
const ledger=JSON.parse(input.ledger_raw);
need(ledger.rows.length===19,"19 full source derivatives");
for(const row of ledger.rows) {
 const before=input.numeric_input.sources[row.path.split("/").at(-2)]?.raw||(row.original_path==="tests/f64_view/run.py"?input.f64_input.original:input.physical_input.original);
 need(equal(U.identity(before),row.before)&&equal(U.identity(files[row.path]),row.after),"ledger exact whole endpoints "+row.path);
 let curr=before;
 for(const e of row.edits){need(equal(U.identity(curr),e.input)&&curr.split(e.before).length-1===e.count,"complete edit source");curr=curr.split(e.before).join(e.after);need(equal(U.identity(curr),e.output),"complete edit output");}
 need(curr===files[row.path],"complete current output from stored ledger");
 let g=curr,c=curr;
 for(const e of [...row.edits].reverse()){need(g.split(e.after).length-1===e.count,"whole inverse count");g=g.split(e.after).join(e.before);for(let i=e.count-1;i>=0;i--){const at=e.character_offsets[i]+i*(e.after.length-e.before.length);need(c.slice(at,at+e.after.length)===e.after,"full coordinate inverse");c=c.slice(0,at)+e.before+c.slice(at+e.after.length);}need(equal(U.identity(g),e.input)&&equal(U.identity(c),e.input),"both inverse whole identities");}
 need(g===before&&c===before,"original whole source recovered");
}
const originalInputs={};
for(const r of input.original_roster){need(!Object.hasOwn(originalInputs,r.path)&&/^[0-9a-f]{40}$/.test(r.blob_sha),"fixed distinct original full Git source");originalInputs[r.path]={bytes:r.bytes,sha256:r.sha256};}
need(Object.keys(originalInputs).length===50,"50 complete original pinned sources");
files[NS+"/README.md"]=input.readme_raw;
const contract={
 schema:"heptatorch.main3908.original35.partial-source-contract.v1",
 canonical_parent:input.canonical_parent,candidate_profile:"main3908",
 candidate_source:profile.candidate.source,candidate_native:profile.candidate.native,
 numeric_adapters:17,represented_original_groups:18,represented_comparisons:15250,
 complete_original35_groups:35,complete_original35_comparisons:16365,
 separate_F64_view_comparisons:1124,separate_F64_view_native_sessions:1175,
 canonical800_source:"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
 original_inputs:originalInputs,
 package_files:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)])),
 parser_fixture:{builder:profile.candidate_source_builder.path,source_plan:input.source_plan_path,
   Owner_source:U.identity(input.owner_raw),whole_original_parser_not_modified:true},
 scope:{CPython_source_only:true,original_numerical_functions_preserved:true,complete35_entry_ready:false,
   current64_plus_probe65_admitted:false,canonical_default_changed:false},
 native_execution_enabled:false,runtime_qualified:false
};
const contractRaw=JSON.stringify(contract,null,2)+"\n";files[NS+"/source-contract.json"]=contractRaw;
const wfPath=".github/workflows/hia-main3908-original35-source-preflight.yml";
let wf=input.workflow_template;
const replacements={
 "@NS@":NS,"@TN@":TN,"@WF@":wfPath,
 "@PARENT@":input.canonical_parent,
 "@SOURCE_FILES@":Object.keys(originalInputs).map(p=>"            /"+p).join("\n"),
 "@CHECKER_SHA@":U.identity(input.checker_raw).sha256,
 "@CONTRACT_SHA@":U.identity(contractRaw).sha256,
 "@GH_SHA@":"$"+"{{ github.sha }}",
 "@GH_RUN@":"$"+"{{ github.run_id }}",
 "@GH_ATTEMPT@":"$"+"{{ github.run_attempt }}",
 "@RUNNER_TEMP@":"$"+"{{ runner.temp }}"
};
for(const [key,value]of Object.entries(replacements)){need(wf.includes(key),"complete workflow placeholder "+key);wf=wf.split(key).join(value);}
need(!/@[A-Z_]+@/.test(wf)&&!/^    env:\s*$/m.test(wf),"no unresolved or invalid workflow context");
need(wf.split("uses:").length-1===3&&wf.split("      - name:").length-1===4,"exact four source-only steps");
files[wfPath]=wf;
return {
 schema:"heptatorch.main3908.original35.partial-package.v1",
 files,production_roster:Object.entries(files).map(([path,raw])=>({path,...U.identity(raw)})),
 full_source_ledger_rows:ledger.rows.length,
 full_source_edits:ledger.rows.reduce((s,r)=>s+r.edits.length,0),
 original_whole_numeric_blocks:numeric.reports.reduce((s,r)=>s+r.complete_unchanged_blocks.length,0),
 source_only:true,CPython_executed:false,native_executed:false,Torch_executed:false,
 runtime_qualified:false,complete35_qualified:false,workflow_steps:4,
 source_contract:U.identity(contractRaw),source_checker:U.identity(input.checker_raw)
};
}