(async function reviewFunctionalAdapterInterfaces(IO,H) {
"use strict";
const FIXED = {
  "derivation": {
    "path": "continuation/integrated_root_seed_profile_v1/complete-functional-adapter-derivation.json",
    "blob_sha": "7aa89021f80b071cf8d207d3433a4951c792ca5b",
    "bytes": 458934,
    "sha256": "1841e65ff3bb023c7141b5f0444fb2bd71b49241de8c2e2c967f3ccccc783faa"
  }
};
const rows=[], checks=[];
const canon=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]))):x;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
function pin3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function whole(pin,label){
 const raw=await IO.read(pin);
 need(same(H.identity(raw),pin3(pin)),label+": whole Git blob, byte count and SHA256");
 rows.push({role:label,pin});return raw;
}
function definitions(raw){
 const re=/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm;
 const found=[...raw.matchAll(re)], out={};
 for(let i=0;i<found.length;i++)out[found[i][1]]=raw.slice(found[i].index,i+1<found.length?found[i+1].index:raw.length);
 return out;
}
function constant(raw,name){
 const re=new RegExp("^"+name+" = ","m"), m=re.exec(raw);
 need(!!m,"literal assignment "+name);
 let i=m.index+m[0].length,start=i,quote="",escaped=false,depth=0;
 const wrapped="json.loads(r\'\'\'";
 if(raw.startsWith(wrapped,i)){const end=raw.indexOf("\'\'\')",i+wrapped.length);need(end>=0,"complete frozen JSON wrapper "+name);return JSON.parse(raw.slice(i+wrapped.length,end));}
 const first=raw[i], scalar=first==='"';
 need(scalar||first==="{"||first==="[","JSON-shaped fixed literal "+name);
 for(;i<raw.length;i++){
  const c=raw[i];
  if(quote){if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c===quote){quote="";if(scalar)return JSON.parse(raw.slice(start,i+1));}continue;}
  if(c==='"'){quote=c;continue;}
  if(c==="{"||c==="[")depth++;
  if(c==="}"||c==="]"){depth--;if(depth===0)return JSON.parse(raw.slice(start,i+1));}
 }
 throw new Error("unterminated fixed literal "+name);
}
function count(s,x){return s.split(x).length-1;}
function exactSignature(body,expected,label){
 const end=body.indexOf(":\n");need(end>=0&&body.slice(0,end+1).replace(/\s+/g," ")===expected,label);
}
const D=JSON.parse(await whole(FIXED.derivation,"complete adapter derivation"));
need(D.program_routes.length===10&&D.JSON_routes.length===4,"exact ten program and four JSON routes");
const allRoutes=[...D.program_routes.map(r=>({...r,kind:"program"})),...D.JSON_routes.map(r=>({...r,kind:"json"}))];
const requested=[];
for(const r of allRoutes)for(const version of ["before","after"])requested.push({role:r.role,version,pin:r[version],kind:r.kind});
const settled=await Promise.allSettled(requested.map(async x=>({x,raw:await IO.read(x.pin)})));
const bodies={}, pins={}, defs={}, values={};
for(let i=0;i<settled.length;i++){
 const r=settled[i];if(r.status!=="fulfilled")throw r.reason;
 const {x,raw}=r.value;
 need(same(H.identity(raw),pin3(x.pin)),x.role+"/"+x.version+": complete immutable body");
 rows.push({role:x.role+"/"+x.version,pin:x.pin});
 bodies[x.role]??={};pins[x.role]??={};bodies[x.role][x.version]=raw;pins[x.role][x.version]=x.pin;
 if(x.kind==="program"){defs[x.role]??={};defs[x.role][x.version]=definitions(raw);}
 else {values[x.role]??={};values[x.role][x.version]=JSON.parse(raw);}
}
const programFacts=[];
let literalTotal=0, definitionTotal=0, unchangedTotal=0;
for(const r of D.program_routes){
 let forward=bodies[r.role].before;
 for(const e of r.edits){
  need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0,r.role+": nonempty literal "+e.label);
  need(count(forward,e.before)===e.count,r.role+": complete forward occurrence "+e.label);
  forward=forward.split(e.before).join(e.after);literalTotal++;
 }
 need(forward===bodies[r.role].after,r.role+": full program forward equals published bytes");
 let reverse=bodies[r.role].after;
 for(const e of r.edits.slice().reverse()){
  need(count(reverse,e.after)===e.count,r.role+": complete reverse occurrence "+e.label);
  reverse=reverse.split(e.after).join(e.before);
 }
 need(reverse===bodies[r.role].before,r.role+": full program reverse equals predecessor bytes");
 const b=defs[r.role].before,a=defs[r.role].after;
 need(same(Object.keys(b),Object.keys(a)),r.role+": complete top-level definition roster");
 const changed=Object.keys(b).filter(k=>b[k]!==a[k]),unchanged=Object.keys(b).filter(k=>b[k]===a[k]);
 need(same(changed,r.changed_complete_definitions),r.role+": exact changed definition roster");
 need(same(unchanged,r.unchanged_complete_definitions),r.role+": exact unchanged definition roster");
 definitionTotal+=Object.keys(b).length;unchangedTotal+=unchanged.length;
 programFacts.push({role:r.role,before:r.before,after:r.after,literals:r.edits.length,definitions:Object.keys(b).length,
  changed_definitions:changed,unchanged_definitions:unchanged});
}
need(literalTotal===17,"all seventeen complete program literals");
need(definitionTotal===87&&unchangedTotal===86,"87 complete top-level definitions; 86 unchanged");
need(defs.F64_native.after.integrated_client_projection===
 defs.F64_native.before.integrated_client_projection.replace(
 'and value["profile"] == PROFILE_NAME','and value["profile"] == CLIENT_COMPOSITION_PROFILE'),
 "sole function change is the explicit historical client-composition profile guard");
let fieldTotal=0;
const jsonFacts=[];
for(const r of D.JSON_routes){
 const b=values[r.role].before,a=values[r.role].after,f=JSON.parse(JSON.stringify(b));
 for(const e of r.fields){
  need(Object.hasOwn(b,e.field)===e.before_present&&(!e.before_present||same(b[e.field],e.before)),r.role+": entire before field "+e.field);
  need(Object.hasOwn(a,e.field)===e.after_present&&(!e.after_present||same(a[e.field],e.after)),r.role+": entire after field "+e.field);
  if(e.after_present)f[e.field]=e.after;else delete f[e.field];fieldTotal++;
 }
 need(same(f,a),r.role+": complete JSON forward");
 const reverse=JSON.parse(JSON.stringify(a));
 for(const e of r.fields.slice().reverse()){if(e.before_present)reverse[e.field]=e.before;else delete reverse[e.field];}
 need(same(reverse,b),r.role+": complete JSON inverse");
 const differences=[...new Set([...Object.keys(b),...Object.keys(a)])].sort().filter(k=>
  Object.hasOwn(a,k)!==Object.hasOwn(b,k)||!same(a[k],b[k]));
 need(same(differences,r.fields.map(x=>x.field).sort()),r.role+": no undeclared top-level field change");
 const census={};
 if(a.files){
  const paths=a.files.map(x=>x.path),old=new Map(b.files.map(x=>[x.path,x]));
  need(new Set(paths).size===paths.length,r.role+": unique complete descriptor paths");
  need(same(paths,paths.slice().sort()),r.role+": canonical complete descriptor order");
  need(paths.length===a.file_count,r.role+": exact descriptor count");
  need(a.files.filter(x=>x.path.endsWith(".py")).length===a.python_count,r.role+": exact Python count");
  need(a.files.reduce((s,x)=>s+x.bytes,0)===a.full_file_bytes,r.role+": exact declared full byte sum");
  const now=new Map(a.files.map(x=>[x.path,x]));
  for(const row of b.files)need(same(now.get(row.path),row),r.role+": unchanged predecessor descriptor "+row.path);
  Object.assign(census,{file_count:a.file_count,python_count:a.python_count,full_file_bytes:a.full_file_bytes,
    predecessor_files_retained:b.files.length,new_files:a.files.filter(x=>!old.has(x.path))});
 }
 jsonFacts.push({role:r.role,before:r.before,after:r.after,changed_fields:differences,descriptor_census:census});
}
need(fieldTotal===31,"all thirty-one complete JSON field changes");

const extraPins=[D.producer.program,D.producer.input,D.original_producer.program,D.original_producer.input,
 D.original_client_composition,values.F64_native_input.after.cases,values.Heaviside_functional_input.after.inputs.reference];
const er=await Promise.allSettled(extraPins.map(pin=>IO.read(pin))),extra={};
for(let i=0;i<er.length;i++){
 if(er[i].status!=="fulfilled")throw er[i].reason;
 const pin=extraPins[i],raw=er[i].value;
 need(same(H.identity(raw),pin3(pin)),"whole necessary interface source "+pin.path);
 rows.push({role:"necessary interface source",pin});extra[pin.blob_sha]=raw;
}
const Praw=extra[D.producer.program.blob_sha],OPraw=extra[D.original_producer.program.blob_sha];
const P=definitions(Praw),OP=definitions(OPraw);
const I=JSON.parse(extra[D.producer.input.blob_sha]),OI=JSON.parse(extra[D.original_producer.input.blob_sha]);
const C=JSON.parse(extra[D.original_client_composition.blob_sha]);
const N=values.F64_native_input.after,J=values.Heaviside_functional_input.after;
const R=values.shared_installed_runtime.after,F=values.F64_runtime_manifest.after;
const newProfile="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1";
const oldClientProfile="operator-inputs-gc-f64-leaf-heaviside-power-v1";
need(I.profile===newProfile&&C.profile===oldClientProfile,"actual producer and historical client composition are distinct fixed domains");
need(constant(bodies.F64_native.after,"PROFILE_NAME")===newProfile&&
 constant(bodies.F64_native.after,"CLIENT_COMPOSITION_PROFILE")===C.profile,"F64 fixed profile and client-composition labels");
need(same(constant(bodies.F64_native.after,"PROFILE_PROGRAM"),D.producer.program)&&
 same(constant(bodies.F64_native.after,"PROFILE_INPUT"),D.producer.input)&&
 same(constant(bodies.F64_native.after,"CLIENT_COMPOSITION"),D.original_client_composition),"F64 complete producer/input/client-composition pins");
need(same(N.profile_program,D.producer.program)&&same(N.profile_input,D.producer.input)&&
 same(N.programs.native,pins.F64_native.after)&&same(N.client_composition,D.original_client_composition),
 "F64 native input binds exact current program and separate historical client composition");
need(same(I.client14,C.after_client14)&&same(I.client14,OI.client14)&&Object.keys(I.client14).length===14,
 "all fourteen actual current clients equal the unchanged complete historical composition");
for(const role of ["client","installer","functional","Heaviside_native"])
 need(constant(bodies[role].after,"PROFILE")===newProfile,role+": exact current profile label");
need(same(constant(bodies.wrapper.after,"READER"),D.producer.program)&&
 same(constant(bodies.wrapper.after,"INPUT"),D.producer.input),"installed wrapper binds whole current producer and input");
need(same(constant(bodies.client.after,"AFTER"),I.client14),"installed factory validates all fourteen exact final clients");
const installedPrograms=constant(bodies.installer.after,"PROGRAMS");
for(const [name,role] of [["__init__.py","init"],["_client.py","client"],["_profile.py","wrapper"]])
 need(same(installedPrograms[name],pins[role].after),name+": installer exact complete program binding");
const loaderFixed=constant(bodies.source_controls.after,"FIXED");
need(same(loaderFixed.program,pins.client.after),"SOURCE21 loads the exact current factory");
for(const [name,pin] of Object.entries(loaderFixed.client14))
 need(same(pin3(pin),I.client14[name]),"SOURCE21 exact unchanged final client "+name);
need(same(constant(bodies.F64_runtime_controls.after,"NATIVE"),pins.F64_native.after),"original cache24/Owner10 SOURCE loads exact current F64 worker");
need(constant(Praw,"PROFILE")===newProfile&&same(constant(Praw,"EXPECTED_RUNTIME"),D.source_runtime),
 "current producer runtime and actual profile binding");
need(same(I.after_runtime,D.source_runtime)&&same(I.after_counts,D.source_counts)&&
 same(D.source_counts,{functions:4230,blocks:43460,instructions:199786}),"86 complete runtime identity and count propagation");
need(Praw.includes("EXPECTED_COUNTS = dict(functions=4230, blocks=43460, instructions=199786)"),
 "current actual producer runtime-count literal");
for(const name of ["read_profile","stopped","observed_terminal","verify_cold","compare_builds","read_output_tree",
 "source_value","read_source","main"])
 need(P[name]===OP[name],"producer complete "+name+" interface and predicates unchanged");
exactSignature(P.read_profile,"def read_profile(repository, input_path, input_sha256, profile_root, *, profile=PROFILE):",
 "producer four positional arguments plus explicit profile keyword");
need(defs.wrapper.after._read_full_profile.includes(
 "module.read_profile(\n            repository, input_path, INPUT[\"sha256\"], profile_root, profile=PROFILE)"),
 "wrapper calls all four actual producer positional arguments and profile keyword");
need(defs.wrapper.after._read_full_profile.includes("_validate_binding(frozen, profile_root)")&&
 defs.wrapper.after._read_full_profile.includes("_same(result, frozen)")&&
 defs.wrapper.after._read_full_profile.includes('len(raw) <= READBACK_LIMIT'),
 "full producer result frozen, validated, and bounded before public session opening");
need(defs.wrapper.after._installation.includes('root / "heptatorch_integrated" / name')&&
 defs.installer.after.install.includes('package_root = output / "heptatorch_integrated"'),
 "actual installed package path agrees on creation and reread");
need(defs.installer.after.install.includes("with package.open_profile(output, profile=PROFILE) as bound:")&&
 defs.wrapper.after.open_profile.includes("_same(before, current)"),"installer reopens with full current readback equality");
need(defs.client.after._BoundProfile.includes('expected_sha256=self._binary["sha256"]')&&
 defs.client.after._BoundProfile.includes("session.__exit__(kind, error, traceback)")&&
 defs.client.after.open_checked_client.includes("bound._finish"),"receipt-bound session SHA and all original cleanup logic retained");
need(Object.keys(I.limits).length===14&&same(I.limits,OI.limits)&&same(I.budgets,OI.budgets),
 "all original fourteen compiler limits and profile budgets identical");
need(Object.keys(I.unchanged_objects).length===44&&same(I.unchanged_objects,OI.unchanged_objects),
 "all forty-four original object identities unchanged");
need(I.retained_files.length===68&&same(I.retained_files,OI.retained_files)&&
 I.retained_commit===OI.retained_commit&&I.retained_tree===OI.retained_tree,
 "complete original sixty-eight retained input descriptors and authority unchanged");
need(I.file_count===118&&I.python_count===48&&I.full_file_bytes===24697305&&OI.file_count===111,
 "producer118/48/24697305 with original111 input domain");
const im=new Map(I.files.map(x=>[x.path,x]));
for(const x of OI.files)need(same(im.get(x.path),x),"producer preserves original111 member "+x.path);

need(R.profile===newProfile&&R.package==="heptatorch_integrated"&&same(R.complete_client14,I.client14),
 "shared installed runtime profile, actual package and all14");
need(same(R.producer.program,D.producer.program)&&same(R.producer.input,D.producer.input)&&
 same(R.producer.source_runtime,D.source_runtime)&&same(R.producer.source_counts,D.source_counts),
 "shared runtime exact producer/current-source authority");
need(R.producer.source_units===53&&R.producer.external_calls===22463&&
 R.producer.unchanged_original_objects===44&&same(R.producer.all_original_limits,I.limits)&&
 same(R.producer.all_original_budgets,I.budgets),"shared runtime53/22463/44 and whole original limits/budgets");
need(R.retained.files.length===68&&same(R.retained.files,I.retained_files),"shared installation exact retained68");
for(const role of ["init","client","wrapper","installer","source_controls","functional"])
 need(same(R.programs[role],pins[role].after),"shared runtime exact program "+role);
need(R.entry_contracts.source_controls===21&&R.entry_contracts.original_functional_examples===3&&
 R.entry_contracts.session_binary_override_allowed===false&&R.entry_contracts.session_expected_sha256_override_allowed===false,
 "shared existing SOURCE21, three smoke examples and forced binary/hash");
need(R.qualification.native_numeric_qualification===false&&R.qualification.full_PyTorch_qualification===false&&
 R.qualification.f64_root_seed_native_qualification===false,"new source does not transfer native or full-framework qualification");

need(N.case_count===28&&N.backward_attempts===46&&N.before_None_refusals===2,
 "F64 exact original28 cases46 attempts and2 before None refusals");
need(same(F.original_population,{cases:28,backward_attempts_each:46,original_None_refusals_each:2,cold_images:2}),
 "F64 two original cold-image populations");
const expectedNine={"client-source":600,"reference-source":600,"runtime-controls":600,"build":4200,"read":600,
 "reference-prepare":2040,"actual-reference":2040,"native-a":600,"native-b":600};
need(same(F.original_nine_phase_seconds,expectedNine),"all original nine F64 stage limits retained in input");
need(same(F.profile_program,D.producer.program)&&same(F.profile_input,D.producer.input)&&
 same(F.native_program,pins.F64_native.after)&&same(F.native_input,pins.F64_native_input.after)&&
 same(F.installation_runtime,pins.shared_installed_runtime.after),"F64 complete source/native/installation mapping");
need(same(F.retained_files,I.retained_files),"F64 retained68 mapping");
exactSignature(defs.F64_native.after.run_native,
 "def run_native(A, custody, I, repository, binary, expected_binary_pin, reference_path, reference_pin, output, client_admission):",
 "F64 run original ten positional arguments");
exactSignature(defs.F64_native.after.read_native,
 "def read_native(A, custody, I, repository, binary, expected_binary_pin, reference_path, reference_pin, output, client_admission):",
 "F64 read original ten positional arguments");
for(const name of ["Live","Replay","NativeAPI","released","exercise","comparison_observation","run_phase","read_phase",
 "verify_transport","run_native","read_native"])
 need(defs.F64_native.after[name]===defs.F64_native.before[name],"F64 complete original "+name+" retained");
need(defs.F64_native.after.load_inputs.includes('profile=PROFILE_NAME')&&
 defs.F64_native.after.load_inputs.includes('integrated_client_projection')&&
 defs.F64_native.after.load_inputs.includes('actual_after'),"F64 reads actual profile and restores actual final14 after historical client-only projection");

const href=JSON.parse(extra[J.inputs.reference.blob_sha]);
need(href.selected_case_count===52&&href.actual_reference_attempts===52,"complete original fixed Heaviside reference selects52 actual attempts");
need(J.profile===newProfile&&same(J.programs.profile_reader,D.producer.program)&&same(J.inputs.profile,D.producer.input),
 "Heaviside whole producer and profile input binding");
need(same(J.source_runtime,D.source_runtime)&&same(J.runtime_counts,D.source_counts)&&same(J.client14,I.client14),
 "Heaviside actual86 HIA identity/counts and unchanged final14");
need(J.cases===52&&J.primary_calls===104&&J.reference_successes===100&&J.shape_refusals===4&&
 J.continuations===4&&J.native_operations===108&&J.source_controls===19,"Heaviside exact original52/104,100 successes,4 refusals+4 continuations");
need(same(J.phase_seconds,{source:600,"source-read":600,reference:2040,native:600})&&
 J.serial_phase_seconds===3840&&J.native_seconds===600&&J.reference_parent_seconds===2040&&
 J.private_Torch_child_seconds===600,"all original Heaviside source/reference/native deadlines");
need(same(J.inputs.installed_runtime,pins.shared_installed_runtime.after)&&
 same(J.inputs.integrated_source_composition,D.original_client_composition),"Heaviside installed runtime and historical client composition domains");
for(const [name,role] of [["__init__.py","init"],["_client.py","client"],["_profile.py","wrapper"]])
 need(same(J.variant_programs[name],pins[role].after),"Heaviside compatibility field binds actual integrated package "+name);
for(const [name,role] of [["native","Heaviside_native"],["runner","Heaviside_parent"],
 ["profile_installer","installer"],["profile_loader_source","source_controls"]])
 need(same(J.programs[name],pins[role].after),"Heaviside exact current program "+name);
need(same(J.retained_files,I.retained_files),"Heaviside retained68 mapping");
for(const name of ["make_public_run","read_native","run_native","verify_transport","admission","installed_variant","read_installed_profile"])
 need(defs.Heaviside_native.after[name]===defs.Heaviside_native.before[name],"Heaviside entire original "+name+" retained");
for(const name of ["run_native","read_native"])
 exactSignature(defs.Heaviside_native.after[name],
 "def "+name+"(repository, input_path, input_sha256, installation, source_output, reference_output, output):",
 "Heaviside "+name+" original seven positional arguments");
for(const name of ["run_functional","read_functional"])
 exactSignature(defs.Heaviside_parent.after[name],
 "def "+name+"(repository, input_path, input_sha256, installation, reference_root, output):",
 "Heaviside parent "+name+" original six positional arguments");
need(defs.Heaviside_native.after.read_native.includes('len(report["records"]) == 108 and len(report["cases"]) == 52')&&
 defs.Heaviside_native.after.read_native.includes('all52_eight_table_release_conditions_replayed=True')&&
 defs.Heaviside_native.after.read_native.includes('modules["release"].released(A, final_owner)'),
 "complete stopped Heaviside comparison and all52 eight-table release predicates remain active");
need(defs.Heaviside_native.after.run_native.includes('failed_operation')&&
 defs.Heaviside_native.after.run_native.includes('admission('),"original current failure observation and before/after complete admission retained");
need(defs.source_controls.after.run_source.includes("complete21 fixed SOURCE controls")&&
 defs.functional.after.main.includes("for case in CASES:"),"original installed SOURCE21 and all three actual smoke cases still executed by their unchanged entry bodies");
need(!bodies.Heaviside_native.after.includes('GITHUB_JOB')&&!bodies.wrapper.after.includes('GITHUB_JOB'),
 "portable installed reader is not an old CI-context reader in a BASE3 numerical child");
need(J.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&
 J.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&
 J.qualification.target_source_version_equivalence_qualified===false&&
 J.qualification.full_PyTorch_qualification===false,"historical actual Torch wheel and frozen source remain separately qualified");

const union=new Map();
for(const role of ["shared_installed_runtime","Heaviside_functional_input","F64_runtime_manifest"])
 for(const x of values[role].after.files){
  if(union.has(x.path))need(same(union.get(x.path),x),"no conflicting cross-input descriptor "+x.path);
  else union.set(x.path,x);
 }
for(const role of ["shared_installed_runtime","Heaviside_functional_input","F64_runtime_manifest"]){
 const x=pins[role].after;if(union.has(x.path))need(same(union.get(x.path),x),"runtime input descriptor "+x.path);else union.set(x.path,x);
}
const declared=D.runtime;
need(same([...union.values()].sort((a,b)=>a.path.localeCompare(b.path)),
 declared.files.slice().sort((a,b)=>a.path.localeCompare(b.path))),"author runtime roster equals actual three complete input unions and their whole input files");
need(declared.file_count===227&&declared.python_count===125&&declared.full_file_bytes===30746790,
 "descriptor-only union227/125/30746790; no claim these227 were reread");
const unique=new Map(rows.map(x=>[x.pin.blob_sha,x.pin]));
return {
 schema:"heptatorch.integrated-root-seed.functional-adapter-independent-interface-review.v1",
 status:"PASS_FINITE_STATIC_ADAPTER_INTERFACE_REVIEW",
 derivation:FIXED.derivation,profile:newProfile,source_runtime:D.source_runtime,source_counts:D.source_counts,
 role_boundary:{
  reviewer_is_author_of_prior_integrated_root_seed_SOURCE_composition:true,
  independent_scope:"The ten adapter program pairs, four input derivations, and their actual producer/installation/client interfaces.",
  independent_HIA_source_semantic_review_in_this_report:false,
  prior_independent_source_peer:"continuation/integrated_root_seed_source_v1/peer-independent-source-composition-review.json",
  no_authorship_of_these_adapter_changes:true
 },
 whole_read_scope:{logical_files:rows.length,logical_bytes:rows.reduce((s,x)=>s+x.pin.bytes,0),
  unique_blob_bodies:unique.size,unique_blob_bytes:[...unique.values()].reduce((s,x)=>s+x.bytes,0),
  files:rows,full_author_239_file_replay_repeated:false},
 checks_passed:checks.length,checks,program_routes:programFacts,json_routes:jsonFacts,
 complete_producer_binding:D.producer,historical_client_composition:D.original_client_composition,
 program_literal_count:literalTotal,JSON_field_count:fieldTotal,
 complete_definition_count:definitionTotal,unchanged_complete_definition_count:unchangedTotal,
 only_changed_definition:"F64_native.integrated_client_projection: historical 9de label guard",
 API:{producer:"read_profile(repository,input_path,input_sha256,profile_root,*,profile=PROFILE)",
  F64_run_read_positional_arguments:10,Heaviside_native_run_read_positional_arguments:7,
  Heaviside_parent_run_read_positional_arguments:6,
  install:"install(repository,profile_root,output,*,profile=PROFILE)",
  public_open:"heptatorch_integrated.open_profile(installation,*,profile=PROFILE)"},
 contracts:{F64:{cases:28,backward_attempts_each:46,before_None_refusals_each:2,cold_images:2,
    complete_execution_comparison_failure_retention_transport_Owner_bodies_unchanged:true},
  Heaviside:{cases:52,primary_calls:104,successful_primary_calls:100,shape_refusals:4,continuations:4,
    public_operations:108,all52_eight_table_release_gates_unchanged:true,
    complete_failed_current_observation_retention_unchanged:true},
  installed:{SOURCE_controls:21,functional_smoke_cases:3,forced_actual_binary_SHA:true,
    original_session_factory_and_cleanup_unchanged:true},
  producer:{units:53,original_objects:44,external_calls:22463,retained_files:68,
    limits:I.limits,budgets:I.budgets,full_two_cold_read_gate_preserved:true},
  timing:{F64_existing_nine_stage_seconds:expectedNine,Heaviside_phase_seconds:J.phase_seconds,
    Heaviside_serial_phase_seconds:3840,no_outer_workflow_in_scope:true}},
 findings:[
  "The actual86 HIA profile and historical9de client-composition label are explicitly separated. The original full client inverse remains, then execution uses the unchanged final fourteen actual clients.",
  "Installer, installed loader, F64 worker, and Heaviside worker bind exactly65b/e76 and use the unchanged complete four-positional-plus-profile reader. The complete build report and both cold builds remain authoritative.",
  "All original numerical, metadata, version, transport, stopped-reader, failure-observation, and Owner release bodies are unchanged. No error acceptance or zero predicate is broadened.",
  "Compatibility names such as installed_variant do not select an old variant: the three fixed files form heptatorch_integrated and load the current profile through the complete reader.",
  "No definite interface blocker was found within this finite static scope."
 ],
 descriptor_only_runtime_union:{file_count:227,python_count:125,full_file_bytes:30746790,all_union_bodies_reread:false},
 exclusions:{CPython_executed:false,HIA_compiled_or_executed:false,Torch_executed:false,
  numerical_or_full_framework_qualification:false,Actions_or_logs_or_artifacts_accessed:false,
  refs_written:false,new_test_cases_or_protocol_or_memory_population:false,
  final_adapter_READY_reviewed:false,two_job_controller_YAML_reviewed:false,
  new_source_semantics_independently_requalified:false}
};
})
