async function reviewBatchParseReuse(IO,H) {
"use strict";
const D_PIN={"path":"continuation/main64_source_batch_parse_reuse_v1/complete-source-derivation.json","blob_sha":"377f75eb2c489bd7ddef15a2abfcf52b6161e7a8","bytes":580858,"sha256":"d92f309af14c5620d749c8dec0ef77f266727bf5e9fcdbe0cfbcc1252b0ddf20"};
let checks=0;const whole=new Map();
function need(ok,label){checks++;if(!ok)throw Error(label);}
function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
function same(a,b,label){need(canon(a)===canon(b),label);}
function id(raw,p,label){const actual=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(actual[k]===p[k],label+" "+k);return actual;}
async function read(p){const raw=await IO.read(p);id(raw,p,p.path);whole.set(p.blob_sha,{path:p.path,...H.identity(raw)});return raw;}
function definitions(raw){const a=[...raw.matchAll(/^(?:@[^\n]*\n)*def (\w+)\(/mg)].map(m=>({name:m[1],at:m.index}));const r={};for(let i=0;i<a.length;i++){need(!(a[i].name in r),"unique definition "+a[i].name);r[a[i].name]=raw.slice(a[i].at,i+1<a.length?a[i+1].at:raw.length).replace(/\n+$/,"\n");}return r;}
function once(raw,a,b,label){need(a!==b&&a.length>0&&raw.split(a).length===2,label+" unique full prior");return raw.replace(a,b);}
const D=JSON.parse(await read(D_PIN));
need(D.schema==="heptatorch.main64-source-batch-exact-unit-parse-reuse.derivation.v1","fixed local derivation schema");
const pins=[D.before.batch,D.before.input,D.before.older_eight_batch,D.before.old_Q,D.after.batch,D.after.input,D.after.helper,D.authorities.builder,D.authorities.loader,D.authorities.recovery,...D.stage_read_call_graph.map(r=>r.program),...Object.values(D.peer_correction.intermediate_complete_before_images)];
const bodies=new Map();
for(let begin=0;begin<pins.length;begin+=8){
 const batch=pins.slice(begin,begin+8),rs=await Promise.allSettled(batch.map(read));
 for(let i=0;i<rs.length;i++){need(rs[i].status==="fulfilled","whole specified input "+batch[i].path);if(rs[i].status==="fulfilled")bodies.set(batch[i].blob_sha,rs[i].value);}
}
const get=p=>bodies.get(p.blob_sha);
const before=get(D.before.batch),after=get(D.after.batch),helper=get(D.after.helper);
let derived=before;for(const e of D.complete_program_literal_edits){need(e.count===1,"one exact program literal");derived=once(derived,e.before,e.after,e.label);}
need(derived===after,"whole program forward exact");
for(const e of [...D.complete_program_literal_edits].reverse())derived=once(derived,e.after,e.before,"inverse "+e.label);
need(derived===before,"whole program inverse exact");
need(D.complete_program_literal_edits.length===9,"only nine complete program edits");
const I0=JSON.parse(get(D.before.input)),I=JSON.parse(get(D.after.input));
const expected=JSON.parse(get(D.before.input));
for(const e of D.complete_input_field_edits){need(e.path.length===1,"top-level complete input field");const k=e.path[0];same(expected[k],e.before,"whole input prior "+k);expected[k]=e.after;}
need(JSON.stringify(expected,null,2)+"\n"===get(D.after.input),"whole input forward bytes");
for(const e of [...D.complete_input_field_edits].reverse()){const k=e.path[0];same(expected[k],e.after,"whole input inverse prior "+k);expected[k]=e.before;}
need(JSON.stringify(expected,null,2)+"\n"===get(D.before.input),"whole input inverse bytes");
same(D.complete_input_field_edits.map(e=>e.path[0]),["program","files","file_count","python_count","full_file_bytes"],"only five identity and census fields");
for(const k of ["schema","profile","stage_rows","base_conv","original14_limits","process_seconds","qualification"])same(I[k],I0[k],"original input field "+k);
const files=new Map(I0.files.filter(p=>p.path!==I0.program.path).map(p=>[p.path,p]));
for(const p of [D.after.batch,D.after.helper]){need(!files.has(p.path),"new explicit runtime path");files.set(p.path,p);}
const sorted=[...files.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
same(I.files,sorted,"exact runtime union, only old self retired");
need(I.file_count===849&&I.files.length===849,"849 exact descriptors");
need(I.python_count===115&&I.files.filter(p=>p.path.endsWith(".py")).length===115,"115 original plus helper Python descriptors");
need(I.full_file_bytes===101767345&&I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes,"complete runtime descriptor bytes");
same(I.program,D.after.batch,"actual complete candidate program");
same(I.original14_limits,I0.original14_limits,"all fourteen tool limits");
need(Object.keys(I.original14_limits).length===14&&I.process_seconds===600,"original14 and600");
const b=definitions(before),a=definitions(after),eight=definitions(get(D.before.older_eight_batch));
same(Object.keys(b),D.complete_function_mapping.map(r=>r.before_name),"all old batch definitions mapped");
for(const r of D.complete_function_mapping){
 id(b[r.before_name],r.before,"whole prior definition "+r.before_name);id(a[r.after_name],r.after,"whole following definition "+r.after_name);
 const restored=a[r.after_name].replace("def "+r.after_name+"(","def "+r.before_name+"(");
 need((restored===b[r.before_name])===r.same_complete_definition_except_name,"complete function relation "+r.before_name);
 need(["bind","assemble_value","main"].includes(r.before_name)||restored===b[r.before_name],"no hidden old body change "+r.before_name);
}
for(const k of ["deadline","scope_paths","stage_arguments","checked_read","report_row","read_source","run_source","main"]){
 if(k==="read_source"||k==="run_source")continue;
 need(b[k]===eight[k],"old8/new9 complete execution helper "+k);
}
need(a.deadline===b.deadline,"original permanent deadline unchanged");
const stdoutPrior='        profile=PROFILE, report=result["report"]["fact"],\n';
need(a.main===b.main.replace(stdoutPrior,stdoutPrior+'        unit_parse_reuse=result["report"]["value"]["unit_parse_reuse"],\n'),"main only adds explicit stdout disclosure");
const reportPrior="                original_stage_implementations_modified=False,\n";
need(a.assemble_value===b.assemble_value.replace(reportPrior,reportPrior+"                unit_parse_reuse=parse_reuse_policy(),\n"),"batch report only adds explicit static disclosure");
const helperLiteral=after.match(/^PARSE_REUSE = (.*)$/m);
need(!!helperLiteral,"complete helper literal present");same(JSON.parse(helperLiteral[1]),D.after.helper,"batch binds final helper");
need(a.bind===b.bind.replace('    add(I["program"])\n','    add(I["program"])\n    add(PARSE_REUSE)\n'),"bind only admits exact helper");
need(a.read_source.includes("with parser_scope(bound):\n        return _read_source(bound, scope, output)"),"public read retains complete original reader");
need(a.run_source.includes("with parser_scope(bound):\n        return _run_source(bound, scope, output)"),"public run retains complete original producer");
for(const token of ['R.complete(path, PARSE_REUSE)','R.complete(R.relative(root, K.BUILDER["path"]), K.BUILDER)','S.services(stage_binding[1], stage_binding[3])','with K.reuse_unit_parses(A, builder_raw):'])need(a.parser_scope.includes(token),"actual parser scope "+token);
need(a.parser_scope.includes('== root / "continuation/main_f32_current86_adamw_v1/apply_source.py"'),"fixed existing SOURCE loader");
const builder=get(D.authorities.builder),bd=definitions(builder),loader=definitions(get(D.authorities.loader)),recovery=definitions(get(D.authorities.recovery));
id(bd.check_sources,D.original_B_check_sources.complete_function_unchanged,"complete original check_sources");
need(loader.module.includes('exec(compile(raw, str(path), "exec"), value.__dict__)'),"original full module compile and execution retained");
for(const token of ['R.complete(path)','B.check_sources(','raw == expected[RUNTIME]','body == expected[SOURCE + unit["path"]]'])need(loader.check_sources.includes(token),"original physical builder adapter "+token);
for(const token of ["stream.read()","physical(before) == physical(after) == physical(path.lstat())","got = identity(raw)","same(got,"])need(recovery.complete.includes(token),"original complete reader "+token);
for(const token of ['runtime = parse_source(raw)','unit = parse_source(unit_raw, unit=True)','core.keys() == runtime["definitions"].keys()','actual == sig and provider != entry["name"]','cyclic module imports'])need(bd.check_sources.includes(token),"complete builder global gate "+token);
const builderPinMatch=helper.match(/BUILDER = (\{[\s\S]*?\})\nLIMITS = /);
need(!!builderPinMatch,"literal complete builder authority");same(JSON.parse(builderPinMatch[1]),D.authorities.builder,"exact75f full builder authority");
const limits=helper.match(/LIMITS = (\{[\s\S]*?\})\n# /);
need(!!limits,"literal original cache-global limits");same(JSON.parse(limits[1]),I.original14_limits,"parser depends on unchanged fourteen limits");
for(const token of [
 'MAX_RAW_BYTES = 32 << 20','MAX_ENTRIES = 128','self.active = True','self.active = False',
 'type(raw) is not bytes or unit is not True','len(raw) > LIMITS["source_bytes"] or not unchanged()',
 'return original(raw, unit=unit)','saved = self.entries.get(raw)','return thaw(saved)',
 'parsed = original(raw, unit=True)','saved = freeze(parsed, call)','self.entries[raw] = saved',
 'len(self.entries) >= MAX_ENTRIES','self.raw_bytes + len(raw) > MAX_RAW_BYTES',
 'discarded, _ = self.entries.popitem(last=False)','self.raw_bytes -= len(discarded)',
 'B = original_module(raw, path, name)','raw == builder_raw','B.parse_source = cache.wrap(B)',
 '    try:\n        A.module = module\n        yield\n    finally:\n        try:\n            A.module = original_module\n        finally:\n            cache.clear()',
 'original.__code__ is code','signature.__code__ is signature_code','required.__code__ is required_code',
 'B.HEADER is header and B.CALL is call and B.NAME == name','regex.findall is findall and regex.fullmatch is fullmatch',
 'and fixed_limits(B.LIMITS)'])need(helper.includes(token),"complete pure cache guard "+token);
need(helper.indexOf('parsed = original(raw, unit=True)')<helper.indexOf('self.entries[raw] = saved'),"only completed original successes admitted");
for(const token of ["self.regex_dependencies = (re, re.compile, re.match, re.findall,","re.fullmatch, re.M)","(regex, regex.compile, regex.match, regex.findall,","regex.fullmatch, regex.M), self.regex_dependencies)"])need(helper.includes(token),"same cache context complete regex baseline "+token);
for(const token of ["helper=dict(PARSE_REUSE)","complete_unit_bytes_key=True","aggregate_parse_reused=False","physical_reads_reused=False","parent_or_report_readback_reused=False","raw_key_limit_is_total_heap_bound=False","actual_performance_qualification=False"])need(a.parse_reuse_policy.includes(token),"explicit report policy "+token);
need(a.parser_scope.includes("K.MAX_RAW_BYTES == 33554432 and K.MAX_ENTRIES == 128"),"runtime disclosure bound to helper");
for(const kind of ["helper","batch"]){
 const alias=D.peer_correction.intermediate_complete_before_images[kind],prior=get(alias),following=kind==="helper"?helper:after;
 const edits=D.peer_correction[kind+"_complete_literal_edits"];
 let s=prior;for(const e of edits)s=once(s,e.before,e.after,"peer forward "+kind+" "+e.label);
 need(s===following,"complete peer-correction forward "+kind);
 for(const e of [...edits].reverse())s=once(s,e.after,e.before,"peer inverse "+kind+" "+e.label);
 need(s===prior,"complete peer-correction inverse "+kind);
}
const middleRaw=get(D.peer_correction.intermediate_complete_before_images.input),middle=JSON.parse(middleRaw);
function target(v,path){for(let i=0;i<path.length-1;i++)v=v[path[i]];return v;}
for(const e of D.peer_correction.input_complete_value_edits){const v=target(middle,e.path),k=e.path[e.path.length-1];same(v[k],e.before,"peer input exact prior");v[k]=e.after;}
need(JSON.stringify(middle,null,2)+"\n"===get(D.after.input),"whole peer input forward");
for(const e of [...D.peer_correction.input_complete_value_edits].reverse()){const v=target(middle,e.path),k=e.path[e.path.length-1];same(v[k],e.after,"peer input exact inverse prior");v[k]=e.before;}
need(JSON.stringify(middle,null,2)+"\n"===middleRaw,"whole peer input inverse");
need(!/except\s/.test(helper),"original parser exceptions not swallowed or cached");
const expectedThaw='    return {"definitions": dict(definitions), "imports": dict(imports),\n            "signatures": dict(signatures), "exports": list(exports),\n            "calls": {name: {target for target in sequence} for name, sequence in calls},\n            "functions": functions, "blocks": blocks, "instructions": instructions}';
need(helper.includes(expectedThaw),"every mutable parse container separately reconstructed");
for(const token of ['tuple(target.decode("ascii") for target in CALL.findall(body))','{target for target in sequence} == parsed["calls"][name]','[name for name, _ in call_rows] == list(parsed["calls"])'])need(helper.includes(token),"complete original CALL order "+token);
need(!/R\.(complete|write_new|read_recovery|decode|encode)\s*=/.test(helper+after),"no reader or codec override");
need(!/\b(?:read_source|calculate|construct)\s*=/.test(helper),"no parent or report memoization");
need(!/\b(open|subprocess|os\.environ)\s*\(/.test(helper),"pure helper has no external file or process reader");
const stageRows=[];
for(const row of D.stage_read_call_graph){
 const fs=definitions(get(row.program));
 for(const n of ["construct","calculate","read_source","run_source"])id(fs[n],row.functions[n],row.name+" whole "+n);
 const f={construct_parent_read_calls:(fs.construct.match(/P\.read_source\(/g)||[]).length,run_direct_construct_calls:(fs.run_source.match(/\bconstruct\(/g)||[]).length,run_direct_calculate_calls:(fs.run_source.match(/\bcalculate\(/g)||[]).length,run_terminal_read_calls:(fs.run_source.match(/\bread_source\(/g)||[]).length,reader_calculate_calls:(fs.read_source.match(/\bcalculate\(/g)||[]).length,calculate_construct_calls:(fs.calculate.match(/\bconstruct\(/g)||[]).length,calculate_physical_check_sources_calls:(fs.calculate.match(/A\.check_sources\(/g)||[]).length};
 same(f,row.facts,row.name+" whole direct call topology");
 for(const [k,v]of Object.entries(f))need(v===(k==="calculate_physical_check_sources_calls"?2:1),row.name+" complete original call count "+k);
 stageRows.push({name:row.name,program:row.program,facts:f});
}
need(stageRows.length===9,"all nine original stage programs read, no source body execution");
for(const n of [8,9]){
 const key=n===8?"eight":"nine",value=D.static_success_path_counts[key];
 same(value,{conv_read_entries_in_run:4*n,batch_stage_calculate_entries_in_run:2*n*n+n,conv_read_entries_in_independent_read:n,batch_stage_calculate_entries_in_independent_read:n*(n+1)/2},"structural successful-path count "+key);
}
const q=definitions(get(D.before.old_Q));
need(q.commands.includes('("source-batch", batch + ["--mode", "run"], 600)')&&q.commands.includes('("source-batch-read", batch + ["--mode", "read"], 600)'),"oldQ distinct600 run/read phases");
need(q.run.indexOf('if label == STAGES[0]:')<q.run.indexOf('M.run_source(')&&q.run.indexOf('M.run_source(')<q.run.indexOf('if label in STAGES:'),"M remains after both batch phases and before cold");
for(const value of Object.values(D.pending))need(value===true,"actual outcome remains pending");
for(const value of Object.values(D.qualification))need(value===false,"no runtime or test qualification created");
const records=[...whole.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
return {schema:"heptatorch.main64-source-batch-exact-unit-parse-reuse.static-review.v1",status:"PASS_LIMITED_COMPLETE_SOURCE_DERIVATION_ONLY",checks,derivation:D_PIN,
 whole_inputs:records,whole_input_count:records.length,whole_input_bytes:records.reduce((n,p)=>n+p.bytes,0),
 whole_program_forward_inverse:true,whole_input_forward_inverse:true,complete_original_stage_call_topology:stageRows,static_success_path_counts:D.static_success_path_counts,
 exact_runtime_descriptors:{files:I.file_count,Python:I.python_count,bytes:I.full_file_bytes,all_runtime_bodies_read_here:false},
 complete_original_deadline_preserved:true,complete_original_stage_reports_and_physical_gates_preserved:true,
 pure_cache_scope:D.pure_cache_contract,pending:D.pending,qualification:D.qualification};
}
