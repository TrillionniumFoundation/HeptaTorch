async function reviewInactiveObserverOuter(IO, H, inputPin) {
"use strict";
const checks = [];
function need(value, label) { if (!value) throw Error(label); checks.push(label); }
function canon(x) { return x === null || typeof x !== "object" ? x : Array.isArray(x) ? x.map(canon) : Object.fromEntries(Object.keys(x).sort().map(k => [k, canon(x[k])])); }
const enc = x => JSON.stringify(canon(x), null, 2) + "\n";
const same = (a, b) => enc(a) === enc(b);
const id = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
function exact(pin, raw, role) { need(typeof raw === "string" && same(H.identity(raw), id(pin)), "whole UTF8 three identities: " + role); }
function fn(raw, name) {
 const start = raw.indexOf("def " + name + "(");
 need(start >= 0, "complete function present: " + name);
 const end = raw.slice(start + 1).search(/\n(?:def |class |if __name__)/);
 return end < 0 ? raw.slice(start) : raw.slice(start, start + 1 + end);
}
const rawInput = await IO.read(inputPin); exact(inputPin, rawInput, "review input");
const I = JSON.parse(rawInput);
need(I.schema === "heptatorch.observing-cold-outer.small-source-review-input.v1", "fixed small SOURCE review schema");
const roles = Object.keys(I.pins).sort(), settled = await Promise.allSettled(roles.map(role => IO.read(I.pins[role])));
const failures = settled.map((r, i) => r.status === "rejected" ? {role:roles[i],error:String(r.reason)} : null).filter(Boolean);
if (failures.length) throw Error(JSON.stringify(failures));
const raw = {}, value = {}, whole = [{role:"review_input",pin:inputPin}];
for (let i=0;i<roles.length;i++) {
 const role=roles[i], body=settled[i].value; exact(I.pins[role],body,role); raw[role]=body;
 if (I.pins[role].path.endsWith(".json")) value[role]=JSON.parse(body);
 whole.push({role,pin:I.pins[role]});
}
const D=value.D, old=value.oldW, W=value.newW, QI=value.QI, MI=value.MI;
need(D.status === "SOURCE_ONLY_INACTIVE_OUTER_CANDIDATE", "inactive component status");
need(same(D.input.before,I.pins.oldW) && same(D.input.after,I.pins.newW), "whole workflow input before and after pins");
need(D.input.whole_top_level_field_edits.length === I.expected.input_top_level_field_edits, "exact nine W field edits");
const inverse=JSON.parse(JSON.stringify(W)), seen=new Set();
for (const e of D.input.whole_top_level_field_edits) {
 need(!seen.has(e.field), "unique W field edit: "+e.field); seen.add(e.field);
 need(same(inverse[e.field], e.after), "complete W after field: "+e.field);
 if(e.before_present)inverse[e.field]=e.before;else delete inverse[e.field];
}
need(enc(inverse) === raw.oldW && enc(W) === raw.newW, "whole canonical W byte inverse and final serialization");
for (const [role, prior, key, count] of [["newController","oldController","controller",16],["newPF","oldPF","preflight",3]]) {
 const p=D.programs[key]; need(same(p.before,I.pins[prior]) && same(p.after,I.pins[role]), "complete program pins: "+role);
 need(p.literal_edits.length===count, "complete literal edit count: "+role);
 let current=raw[prior];
 for(const e of p.literal_edits) {
  need(typeof e.before==="string" && e.before.length>0 && current.split(e.before).length-1===e.count, "exact before literal: "+role+":"+e.name);
  current=current.split(e.before).join(e.after);
 }
 need(current===raw[role], "whole program forward derivation: "+role);
 for(const e of p.literal_edits.slice().reverse()) {
  need(current.split(e.after).length-1===e.count, "exact inverse literal: "+role+":"+e.name);
  current=current.split(e.after).join(e.before);
 }
 need(current===raw[prior], "whole program byte inverse: "+role);
 const beforeNames=[...raw[prior].matchAll(/^def (\w+)\(/gm)].map(m=>m[1]), afterNames=[...raw[role].matchAll(/^def (\w+)\(/gm)].map(m=>m[1]);
 need(same(beforeNames,afterNames) && same(beforeNames,p.complete_function_roster), "complete function roster: "+role);
 for(const f of p.functions) {
  const a=fn(raw[prior],f.name),b=fn(raw[role],f.name);
  need(same(H.identity(a),f.before) && same(H.identity(b),f.after) && (a===b)===f.whole_body_equal, "complete function identities and preservation: "+role+":"+f.name);
 }
}


const expected=new Map();
function add(pin) {
 const before=expected.get(pin.path);
 need(!before || same(before,pin), "single whole runtime descriptor: "+pin.path);
 expected.set(pin.path,pin);
}
for(const pin of old.files)add(pin);
for(const pin of QI.files)add(pin);
for(const pin of [I.pins.QI,I.pins.newController,I.pins.newPF,I.pins.gzip,I.pins.wholeDecoder,I.pins.gzipDecoder,I.pins.strictNumbers])add(pin);
const list=[...expected.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(same(W.files,list), "entire original W plus observing Q and explicit caller/decoder union");
need(W.file_count===I.expected.runtime_files && W.file_count===list.length
 && W.python_count===I.expected.runtime_python && W.python_count===list.filter(p=>p.path.endsWith(".py")).length
 && W.full_file_bytes===I.expected.runtime_bytes && W.full_file_bytes===list.reduce((s,p)=>s+p.bytes,0), "all runtime counts and bytes recomputed");
need(old.file_count===427 && QI.file_count===422 && MI.file_count===420, "exact three immutable input populations");
for(const pin of old.files)need(same(expected.get(pin.path),pin), "original runtime identity retained: "+pin.path);
for(const key of ["emission_roles","priority_roles","required_success_whole_roles","budget","phase_seconds","retained_files","retained_commit","retained_tree","actual_context","build_scope","qualification","source_provider","source_runtime"])need(same(W[key],old[key]), "entire original field unchanged: "+key);
need(W.emission_roles.length===508 && W.priority_roles.length===181 && W.required_success_whole_roles.length===23
 && W.role_count===508 && W.console_bytes===2097152, "original 508 roles,181 priorities,23 required and2MiB");
need(W.schema==="heptatorch.main4396-observing-two-cold.workflow-input.v1"
 && W.build_driver_variant==="main64-object-layout-observation-v1"
 && W.profile===QI.profile && W.profile===MI.profile, "separate fixed profile and observer variant");
for(const [key,role] of [["cold","Q"],["workflow","newController"],["preflight","newPF"],["emitter","gzip"],["utilities","utility"],["supervisor","innerSupervisor"],["parent_supervisor","parentSupervisor"]])need(same(W.programs[key],I.pins[role]), "exact program role binding: "+key);
need(same(W.inputs.cold,I.pins.QI) && same(QI.materializer,I.pins.M)
 && same(QI.materializer_input,I.pins.MI), "Q and materializer complete input bindings");
need(same(W.post_capture.console_decoder,I.pins.wholeDecoder)
 && same(W.post_capture.gzip_decoder,I.pins.gzipDecoder)
 && same(W.post_capture.strict_integer_codec,I.pins.strictNumbers), "fixed raw/gzip whole decoder and exact integer codec");
const newConstant=(name)=>JSON.parse(raw.newController.match(new RegExp("^"+name+" = (.+)$","m"))[1]);
need(same(newConstant("COLD"),I.pins.Q) && same(newConstant("COLD_INPUT"),I.pins.QI)
 && same(newConstant("UTILITY"),I.pins.utility), "complete literal controller fixed identities");
need(newConstant("SCHEMA")===W.schema && newConstant("SOURCE_PROFILE")===W.profile
 && newConstant("DRIVER_VARIANT")===W.build_driver_variant, "actual controller constant/schema domain");
for(const role of ["newController","newPF"]) {
 const keys=[...new Set([...raw[role].matchAll(/W\["([^"]+)"\]/g)].map(m=>m[1]))].sort();
 for(const key of keys)need(Object.hasOwn(W,key),"every consumed top-level W key exists: "+role+":"+key);
}
for(const key of [...new Set([...raw.newController.matchAll(/I\["([^"]+)"\]/g)].map(m=>m[1]))])need(Object.hasOwn(QI,key),"every consumed Q input key exists: "+key);
need(fn(raw.newController,"child_command")===fn(raw.oldController,"child_command")
 && fn(raw.newController,"emit_workflow")===fn(raw.oldController,"emit_workflow")
 && fn(raw.newController,"seal_common_report")===fn(raw.oldController,"seal_common_report"), "entire original child routing and emitter/whole-common-report bodies");
need(W.phase_seconds.run===10262 && W.phase_seconds.read===600
 && W.controller_seconds===11162 && W.execution_step_minutes===189 && W.job_minutes===227
 && W.budget.tool_seconds_each===120 && W.budget.builder_seconds_each===330
 && W.budget.original_retained_driver_seconds===2040 && W.budget.original_archive_restore_seconds===600, "all original external and internal phase caps");
need(W.budget.step_minutes.reduce((s,n)=>s+n,0)===225
 && W.budget.total_step_minutes===225 && W.budget.run_phase_cap_sum_seconds===9300
 && 9300+962===10262 && 10262+600+300===11162 && 11162+90===11252
 && 11162+178===189*60 && 11252+30+58===189*60, "unchanged budget arithmetic:178s from controller,58s after shell and kill; IO remains unmeasured");
need(Object.keys(QI.limits).length===14 && same(QI.limits,value.oldQI.limits)
 && same(QI.limits,MI.original14_limits), "all fourteen original limits unchanged");
for(const name of ["verify_cold","elf_header","compare_builds"])need(fn(raw.Q,name)===fn(raw.oldQ,name),"whole original cold validator retained: "+name);


const setup=fn(raw.newController,"setup"),result=fn(raw.newController,"complete_result"),retain=fn(raw.newController,"retain_failed_tool");
for(const name of ["JOB","CURRENT","RETAINED"]) {
 const pattern=new RegExp("^"+name+" = .+$","m");
 need(raw.newController.match(pattern)[0]===raw.oldController.match(pattern)[0],"original true job/root constant: "+name);
}
need(setup.includes('context = {key: os.environ[key] for key in FIELDS}')
 && setup.includes('sys.flags.no_site == 1') && setup.includes('P.same(P.decode(custody.read(scope / "current-job.json")), context)'), "actual parent context and original strict CPython flags retained");
need(result.includes('admission["report"]["fact"]["identity"]')
 && result.includes('P.same(custody.files[str(admission_path)], admission["report"]["fact"])')
 && result.includes('admission_raw == P.encode(admission_value)'), "typed identity and complete physical fact, canonical whole admission bytes");
const source=fn(raw.Q,"source_state"),read=fn(raw.M,"read_source");
need(source.includes('original_SOURCE_state=original, observing_SOURCE_admission=admission')
 && source.includes('M.read_source(*binding, output, output / "observing-source")'), "Q actually returns both complete domains after original M reader");
need(read.includes('report=dict(fact=custody.files[str(output / REPORT)], value=value)')
 && read.includes('saved == P.encode(complete)')
 && raw.utility.includes('fact = dict(path=str(path), identity=actual, stat=fields(after))'), "actual materializer and utility nested fact return contract");
need(result.includes('source["source82"], materializer_input["source82_after"]')
 && result.includes('source["original_SOURCE_state"]["source82"]')
 && result.includes('materializer_input["source82_before"]')
 && result.includes('admission["whole_client14"], materializer_input["client14"]'), "separate frozen82, observing82 and unchanged14 entire identity maps");
const oldRetain=fn(raw.oldController,"retain_failed_tool");
need(retain.slice(0,retain.indexOf("    observing = []"))===oldRetain.slice(0,oldRetain.indexOf('    P.put_report(scope / "failed-tool-retention.json"')), "entire original failed-process/streams retention prefix");
need(retain.includes('for name in ("SOURCE-ADMISSION.json", "FAILURE.json"):')
 && retain.includes('state="MISSING", qualification=False')
 && retain.includes('raw == P.encode(value)')
 && retain.includes('identity=P.identity(raw)')
 && retain.includes('row["value"] = value')
 && retain.includes('original_file_retained=True')
 && retain.includes('complete_value_in_successful_cold_report'), "full existing admission evidence on failure without fabricated missing values");
need(!raw.newController.includes("setenv(") && !raw.newController.includes("os.environ.update(")
 && !raw.newPF.includes("setenv(") && !raw.newPF.includes("os.environ.update("), "no injected current-job context");
for(const name of ["packet","read_complete","save","controls","stopped_comparison","main"])need(fn(raw.gzip,name)===fn(raw.oldEmitter,name),"fixed gzip retains original full emitter function: "+name);
need(raw.gzip.includes("LIMIT=2*1024*1024") && raw.gzip.includes("blocks=[] if before.st_size<=LIMIT else None")
 && raw.wholeDecoder.includes("function decoderFactory(H,G)") && raw.wholeDecoder.includes("G.decodeGzip")
 && W.post_capture.no_index_only_as_complete_body===true, "unchanged raw2MiB bound and fixed independent complete gzip decoder");
need(D.boundaries.new_active_yaml===false && D.boundaries.new_inactive_yaml===false
 && D.boundaries.no_dispatch===true && D.boundaries.no_ref_writes===true
 && D.boundaries.no_new_population===true, "explicit inactive source-only publication boundary");
need(D.source_domains.physical_external_calls===24247 && D.source_domains.units===64
 && D.source_domains.tools_per_build===65 && D.source_domains.products_per_build===68
 && D.source_domains.original_whole_unit_objects===25
 && D.source_domains.functions===4396 && D.source_domains.blocks===44831
 && D.source_domains.instructions===208993, "all exact original64/65/68/25/24247 metrics");
need(raw.oldYAML.includes("timeout-minutes: 227")
 && raw.oldYAML.includes("timeout --signal=TERM --kill-after=30s 11252s")
 && raw.oldYAML.includes("timeout-minutes: 189")
 && raw.oldYAML.includes("timeout --signal=TERM --kill-after=30s 270s"), "complete original active YAML read as unchanged budget evidence only");


const treeProof=value.treeProof, pathProof=value.pathReceipt;
need(same(D.path_closure,I.pins.pathReceipt) && same(D.complete_tree_proof,I.pins.treeProof)
 && same(pathProof.tree_proof,I.pins.treeProof), "complete fixed Git proof and path receipt bindings");
need(same(treeProof.anchor,pathProof.anchor) && treeProof.trees.length===I.expected.tree_objects
 && treeProof.source_bodies_replayed===false, "same fixed snapshot and all101 complete Git tree objects");
need(typeof H.gitObjectSha==="function", "full Git tree object identity helper available");
const trees=new Map();
function gitTreeBytes(entries) {
 const sorted=entries.slice().sort((a,b)=>{
  const x=H.utf8(a.path+(a.type==="tree"?"/":"")),y=H.utf8(b.path+(b.type==="tree"?"/":""));
  for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]-y[i];
  return x.length-y.length;
 });
 const pieces=sorted.map(e=>{
  if(!/^[0-9a-f]{40}$/.test(e.sha)||e.path.includes("/")||e.path.includes("\0")||!["blob","tree","commit"].includes(e.type))throw Error("invalid complete tree entry");
  const head=H.utf8(e.mode.replace(/^0+/,"")+" "+e.path+"\0"),part=new Uint8Array(head.length+20);part.set(head);
  for(let i=0;i<20;i++)part[head.length+i]=parseInt(e.sha.slice(i*2,i*2+2),16);
  return part;
 });
 const bytes=new Uint8Array(pieces.reduce((n,a)=>n+a.length,0));let at=0;
 for(const part of pieces){bytes.set(part,at);at+=part.length;}return bytes;
}
for(const tree of treeProof.trees) {
 need(!trees.has(tree.sha) && H.gitObjectSha(gitTreeBytes(tree.tree),"tree")===tree.sha,"entire Git tree recomputed: "+tree.sha);
 trees.set(tree.sha,tree.tree);
}
function resolve(root,path) {
 let sha=root;const parts=path.split("/");
 for(let i=0;i<parts.length;i++) {
  if(!trees.has(sha))throw Error("missing full tree: "+sha);
  const row=trees.get(sha).find(e=>e.path===parts[i]);if(!row)return null;
  if(i===parts.length-1)return {type:row.type,mode:row.mode,blob_sha:row.sha};
  if(row.type!=="tree")return {type:row.type,mode:row.mode,blob_sha:row.sha};sha=row.sha;
 }
 throw Error("empty path");
}
const current=[...W.files,I.pins.newW].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
need(pathProof.current.count===443 && same(pathProof.current.rows.map(r=>r.expected),current), "entire443 current path census and exact descriptor order");
const newPayload=new Map([I.pins.newController,I.pins.newPF,I.pins.newW].map(p=>[p.path,p]));
let existing=0,pending=0;
for(const row of pathProof.current.rows) {
 const actual=resolve(pathProof.anchor.tree,row.path);
 need(same(actual,row.actual),"complete current tree lookup: "+row.path);
 if(actual) {
  need(row.status==="EXACT" && actual.type==="blob" && actual.mode==="100644"
   && actual.blob_sha===row.expected.blob_sha,"actual current complete path identity: "+row.path);existing++;
 } else {
  need(row.status==="MISSING" && same(row.expected,newPayload.get(row.path)),"only explicit new source payload absent: "+row.path);pending++;
 }
}
need(existing===440 && pending===3 && pathProof.current.existing===440
 && pathProof.current.pending_payload.length===3, "440 actual existing paths and3 explicit source payloads");
need(pathProof.retained.count===68 && same(pathProof.retained.rows.map(r=>r.expected),W.retained_files.slice().sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0))
 && pathProof.retained.tree===W.retained_tree && pathProof.retained.commit===W.retained_commit, "all68 original retained paths and fixed root");
for(const row of pathProof.retained.rows) {
 const actual=resolve(pathProof.retained.tree,row.path);
 need(same(actual,row.actual) && row.status==="EXACT" && actual.type==="blob"
  && actual.mode==="100644" && actual.blob_sha===row.expected.blob_sha,"complete retained68 tree lookup: "+row.path);
}
need(pathProof.root_must_refresh_lease_before_publication===true && pathProof.whole_runtime_body_review===false, "path evidence is snapshot-specific and not75MB SOURCE replay");
const unique=new Map(whole.map(row=>[row.pin.blob_sha,row.pin]));
return {
 schema:"heptatorch.observing-cold-outer.complete-small-review.v1",
 status:"PASS_HOSTED_INACTIVE_OUTER_SOURCE_REVIEW_ONLY",
 complete_checks:checks,
 summary:{checks:checks.length,logical_whole_files:whole.length,logical_whole_bytes:whole.reduce((s,r)=>s+r.pin.bytes,0),unique_whole_files:unique.size,unique_whole_bytes:[...unique.values()].reduce((s,p)=>s+p.bytes,0),
  runtime_files:W.file_count,runtime_python:W.python_count,runtime_declared_bytes:W.full_file_bytes,
  old_runtime_retained:old.file_count,retained_files:68,current_paths:443,current_existing:440,new_payload_paths:3,
  complete_tree_objects:treeProof.trees.length,roles:508,priorities:181,required_success_whole:23,
  controller_literal_edits:16,preflight_literal_edits:3,workflow_input_field_edits:9},
 whole_inputs:whole,
 findings:{source_profile:W.profile,build_driver_variant:W.build_driver_variant,
  original_source_and_observing_source_are_separate:true,full_admission_fact_and_value_bound:true,
  original_failed_tool_and_stream_logic_preserved:true,full_admission_value_retained_on_failure:true,
  same_frozen_gzip_emitter_and_complete_decoder:true,all_original_timeouts_and14_limits_unchanged:true,
  fixed_context_and_original_strict_CPython_flags_preserved:true,all508_181_23_rosters_unchanged:true,
  original_complete_W_runtime_paths_preserved:true,no_active_or_inactive_yaml_created:true,
  root_must_refresh_current_lease:true,actual_required_report_sizes_and_fit_pending:true},
 boundaries:{actual_CPython:false,actual_SOURCE_execution:false,actual_cold_build:false,linked_HIA_executed:false,
  Torch_executed:false,numerical_qualification:false,compatibility_qualification:false,
  full75MB_runtime_body_replay:false,new_test_population:false,Git_refs_written:false,Actions_accessed:false,
  source_review_is_author_review_not_independent_peer:true,original4396_outer_author_same:true,
  original_source_caps_and2MiB_limits_not_increased:true,INDEX_never_substitutes_whole:true}
};
}
