function reviewMain3908PartialSourcePackage(input,U) {
"use strict";const checks=[];const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}
const result=new Function(input.program+"\nreturn buildMain3908PartialSourcePackage;")()(input.input,U);
const NS="tools/current_runtime/main3908_original35_qualification_v1",TN="tests/main3908_original35_candidate_v1";
need(Object.keys(result.files).length===32,"exact32 partial-source files");
need(result.source_only&&!result.CPython_executed&&!result.native_executed&&!result.Torch_executed&&!result.runtime_qualified&&!result.complete35_qualified,"only source generation");
need(result.full_source_ledger_rows===19&&result.full_source_edits===157&&result.original_whole_numeric_blocks===95,"full source derivation counts");
need(eq(Object.keys(result.files),Object.keys(input.production)),"complete ordered production population");
for(const [p,r]of Object.entries(result.files))need(r===input.production[p],"whole deterministic output "+p);
const c=JSON.parse(result.files[NS+"/source-contract.json"]),profile=JSON.parse(result.files[NS+"/profile.json"]);
need(c.canonical_parent===input.input.canonical_parent&&profile.source_publication===c.canonical_parent,"fixed complete parent");
need(Object.keys(c.original_inputs).length===50&&Object.keys(input.originals).length===50,"all50 fixed original inputs");
for(const[p,v]of Object.entries(c.original_inputs))need(typeof input.originals[p]==="string"&&eq(U.identity(input.originals[p]),v),"full original "+p);
const oldPlan=JSON.parse(input.originals["validation/current-runtime800/qualification-plan.json"]);
need(oldPlan.required_functions===800&&oldPlan.required_units===15&&oldPlan.required_groups===35&&oldPlan.required_cases===16365,"all original800 plan counts unchanged");
need(oldPlan.required_f64_view_gate.cases===1124&&oldPlan.required_f64_view_gate.native_sessions===1175,"separate original F64 count");
const names=Object.keys(input.input.numeric_input.sources),groups=names.flatMap(n=>n==="half_logical"?["half_logical264","half_transactions12"]:[n]);
need(groups.length===18&&groups.reduce((n,k)=>n+oldPlan.required_suites[k],0)===15250,"18 represented original groups and15250 comparisons");
need(Object.keys(c.package_files).length===30,"complete source payload population");
for(const[p,v]of Object.entries(c.package_files))need(eq(U.identity(result.files[p]),v),"source contract closure "+p);
for(const row of JSON.parse(input.input.ledger_raw).rows){
need(eq(U.identity(input.originals[row.original_path]),row.before),"full ledger parent "+row.original_path);
need(eq(U.identity(result.files[row.path]),row.after),"full ledger output "+row.path);
}
const catalog=JSON.parse(input.originals[profile.public_catalog.path]);
need(eq(catalog.profiles.main3908,profile.candidate)&&catalog.default_profile===null,"complete public profile and unchanged default");
need(profile.candidate.source.sha256==="b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"&&profile.candidate.native.sha256==="29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"&&profile.candidate.units===64,"original main3908 not dptr");
for(const[p,v]of Object.entries(profile.candidate.fixed_controller_inputs))need(eq(U.identity(input.originals[p]),v),"complete original controller "+p);
const nc=JSON.parse(input.originals[profile.candidate_contract.path]);
need(eq(nc.candidate,profile.candidate.source)&&nc.units===64&&nc.expected_application_compiler_linker_children===130&&nc.current_fresh_linker_native_children===8,"original current native count interfaces");
const provider=result.files[NS+"/candidate.py"],old=input.input.prior_provider_raw,d=input.provider_delta;
need(d.complete_before===old&&d.complete_after===provider&&eq(d.old,U.identity(old))&&eq(d.current,U.identity(provider)),"complete provider boundary endpoints");
let forward=old;
for(const e of d.edits){need(forward.split(e.before).length===2&&eq(U.identity(forward),e.input),"full unique ABI edit "+e.label);forward=forward.replace(e.before,e.after);need(eq(U.identity(forward),e.output),"full ABI edit output");}
need(forward===provider,"only explicit ABI provider edits");
let g=provider,z=provider;
for(const e of [...d.edits].reverse()){need(g.split(e.after).length===2,"ABI global inverse");g=g.replace(e.after,e.before);need(z.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"ABI coordinate inverse");z=z.slice(0,e.character_offset)+e.before+z.slice(e.character_offset+e.after.length);}
need(g===old&&z===old,"both whole provider inverses");
for(const text of [
'canonical(json_import_abi(parsed["imports"])) == canonical(planned["imports"])',
'type(signature) is tuple and len(signature) == 3',
'all(type(part) is tuple for part in signature)',
'type(token) is bytes','token.decode("ascii", "strict")','result[name] = converted'
])need(provider.includes(text),"strict parser ABI boundary "+text);
const plan=JSON.parse(input.originals[input.input.source_plan_path]),owner=JSON.parse(input.input.owner_plan_raw),body=input.input.owner_raw;
need(eq(owner,plan.unit_roster.find(r=>r.name==="owners"))&&eq(U.identity(body),owner.source),"complete actual Owner row from published64 plan");
const imports={};
for(const m of body.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) external\(\)$/gm)){
need(!Object.hasOwn(imports,m[1]),"unique Owner import "+m[1]);
imports[m[1]]=[m[2]?m[2].split(",").map(p=>p.split(":")[1]):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
}
need(Object.keys(imports).length===21&&eq(Object.fromEntries(Object.entries(imports).sort()),Object.fromEntries(Object.entries(owner.imports).sort())),"all21 complete real Owner signatures");
const checker=result.files[NS+"/source-check.py"];
for(const text of [
'builder.parse_source(owner, unit=True)','old_provider.canonical(parsed["imports"])',
'actual-provider-import-ABI','negative_exact_ABI_changes',
'complete_plan["unit_roster"]','context.with_context(original, path)',
'candidate_build_invocations": 0','synthetic_build_envelopes_created": 0',
'sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode',
'sys.version_info[:2] == (3, 12)','report["status"] = "FAIL_SOURCE_PREFLIGHT"',
'sys.addaudithook(audit)','runtime_qualified": False',
'generator131_current64_plus_probe65_gate="HOLD_EXCEEDS_ORIGINAL_64_OBJECT_LIMIT"',
'inputs.recheck()'
])need(checker.includes(text),"complete source preflight clause "+text);
need(!checker.includes("subprocess.Popen(")&&!checker.includes("subprocess.run(")&&!checker.includes("provider.from_context(")&&!checker.includes("provider.Candidate("),"no child or invented workspace admission in short source preflight");
const wf=result.files[".github/workflows/hia-main3908-original35-source-preflight.yml"];
for(const text of [U.identity(checker).sha256,U.identity(result.files[NS+"/source-contract.json"]).sha256,c.canonical_parent,'/usr/bin/python3 -I -S -B','if: always()','timeout-minutes: 15','sparse-checkout-cone-mode: false'])need(wf.includes(text),"exact workflow interface "+text);
need(wf.split("      - name:").length-1===4&&wf.split("uses:").length-1===3&&!wf.includes("torch-python"),"four source-only steps");
for(const p of Object.keys(c.original_inputs))need(wf.includes("            /"+p+"\n"),"exact unchanged parent sparse path "+p);
need(result.files[TN+"/context.py"].includes(JSON.stringify(U.identity(provider)))&&result.files[TN+"/f64_view.py"].includes(U.identity(provider).sha256),"complete context/F64 provider pins");
const f=result.files[TN+"/qualify_f64_view.py"];
need(f.includes("from main3908_original35_candidate_v1.f64_view import Inputs, qualify, require")&&f.includes("directory, inputs, args.candidate_context)")&&f.includes("sys.addaudithook(audit)"),"original F64 pure-replay predicates with explicit context and unchanged no-process audit");
need(eq(U.identity(input.input.historical_public_raw),{bytes:563079,sha256:"8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d"}),"unaltered historical public record; no unsafe integer round trip");
return {schema:"heptatorch.main3908.original35.partial-source-review.v1",status:"PASS_FINITE_PARTIAL_SOURCE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,production_roster:result.production_roster,original_inputs:input.input.original_roster,source_contract:result.source_contract,source_checker:result.source_checker,represented_original_groups:18,represented_comparisons:15250,full35_remaining_groups:17,full35_remaining_comparisons:1115,separate_F64_view_comparisons:1124,complete35_qualified:false,original_fixture_objects_modified:false,original_numeric_function_bodies_modified:false,CPython_executed:false,native_executed:false,Torch_executed:false,actual_build_workspace_admitted:false,runtime_qualified:false,full_project_status:"HOLD"};
}