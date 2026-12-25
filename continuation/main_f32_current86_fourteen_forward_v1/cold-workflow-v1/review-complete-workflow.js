async function reviewMain4395TwoCold(IO,H) {
"use strict";
const FIXED_D={"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/complete-workflow-derivation.json","blob_sha":"3737cad44bfa68a30ba1cab9e9ee2a993cf0cc38","bytes":588061,"sha256":"e63336bce6d17e1f1dbe6807e0ef56f8247f0ceea7b9ae4fa51858fe8f46e36d"},parseDefs=(function pydefs(raw){const out={};const rows=[...raw.matchAll(/^(?:def ([A-Za-z_]\w*)\(|class [A-Za-z_]\w*|[A-Za-z_]\w*\s*=|if __name__\s*==)/gm)];for(let i=0;i<rows.length;i++)if(rows[i][1])out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);return out;});
const checks=[],records=[],cache=new Map(),ids=new Map();
function ok(x,s){if(!x)throw Error(s);checks.push(s);}
function stable(v){return Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;}
function same(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
function pin3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function id(s){if(!ids.has(s))ids.set(s,H.identity(s));return ids.get(s);}
function accept(p,v){const s=typeof v==="string"?v:v.raw;ok(typeof s==="string","whole UTF8 "+p.path);ok(same(id(s),pin3(p)),"whole three identities "+p.path);const k=p.path+"\0"+p.blob_sha;if(!cache.has(k)){cache.set(k,s);records.push({...p});}return s;}
async function read(p){const k=p.path+"\0"+p.blob_sha;return cache.has(k)?accept(p,cache.get(k)):accept(p,await IO.read(p));}
async function reads(ps){for(let n=0;n<ps.length;n+=8){const bs=ps.slice(n,n+8),rs=await Promise.allSettled(bs.map(p=>cache.has(p.path+"\0"+p.blob_sha)?Promise.resolve(cache.get(p.path+"\0"+p.blob_sha)):IO.read(p)));for(let i=0;i<bs.length;i++){if(rs[i].status!=="fulfilled")throw Error("whole read "+bs[i].path+": "+String(rs[i].reason));accept(bs[i],rs[i].value);}}}
function body(p){const s=cache.get(p.path+"\0"+p.blob_sha);ok(typeof s==="string","already whole-read "+p.path);return s;}
function rep(s,es,rev,label){for(const [i,e]of(rev?[...es].reverse():es).entries()){const a=rev?e.after:e.before,b=rev?e.before:e.after;ok(typeof a==="string"&&a.length>0&&typeof b==="string"&&b.length>0&&a!==b&&Number.isInteger(e.count)&&e.count>0,label+" complete distinct literal "+i);ok(s.split(a).length-1===e.count,label+" exact count "+i);s=s.split(a).join(b);}return s;}
function inc(s,vs,label){for(const v of vs)ok(s.includes(v),label+" "+v);}
function roster(ps,label){ok(Array.isArray(ps)&&ps.length>0,label+" list");ok(same(ps.map(p=>p.path),[...new Set(ps.map(p=>p.path))].sort()),label+" exact ordered paths");for(const p of ps)ok(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isInteger(p.bytes)&&p.bytes>=0,label+" fixed pin "+p.path);}
function subset(old,ps,label){const m=new Map(ps.map(p=>[p.path,p]));for(const p of old)ok(same(m.get(p.path),p),label+" "+p.path);}
function constant(s,n){const m=s.match(new RegExp("^"+n+" = (\\{[^\\n]+\\})$","m"));ok(!!m,"exact JSON constant "+n);return JSON.parse(m[1]);}
function codeOnly(s){let r="",i=0;while(i<s.length){const c=s[i];if(c==="#"){while(i<s.length&&s[i]!=="\n"){r+=" ";i++;}continue;}if(c==="'"||c==='"'){const d=s.slice(i,i+3)===c+c+c?c+c+c:c;r+=" ".repeat(d.length);i+=d.length;while(i<s.length){if(s[i]==="\\"){r+="  ";i+=2;continue;}if(s.slice(i,i+d.length)===d){r+=" ".repeat(d.length);i+=d.length;break;}r+=s[i]==="\n"?"\n":" ";i++;}continue;}r+=c;i++;}return r;}
function globals(s,label){const c=codeOnly(s),ds=[...c.matchAll(/^\s*def ([A-Za-z_]\w*)\(/gm)].map(m=>m[1]),allow=new Set([...ds,"all","any","dict","len","list","set","str","sum","sorted","next","getattr","type","int","range","enumerate","compile","exec","isinstance","hasattr","repr","bool","bytes","Path","ValueError","SystemExit","if","for","while","return","with","except"]),calls=[...new Set([...c.matchAll(/(?<![.\w])([A-Za-z_]\w*)\s*\(/g)].map(m=>m[1]))].sort();const keywords=new Set(["if","for","while","return","with","except","in","not","and","or","else"]);const actual=calls.filter(n=>!keywords.has(n));for(const n of actual)ok(allow.has(n),label+" explicit bare-call binding "+n);return actual;}


function patchFields(value, edits, reverse, label){
 const result=JSON.parse(JSON.stringify(value));
 for(const e of (reverse?[...edits].reverse():edits)){
  ok(typeof e.key==="string"&&typeof e.before_present==="boolean",label+" field "+e.key);
  if(reverse){ok(same(result[e.key],e.after),label+" after "+e.key);if(e.before_present)result[e.key]=e.before;else delete result[e.key];}
  else{ok(Object.hasOwn(result,e.key)===e.before_present,label+" presence "+e.key);if(e.before_present)ok(same(result[e.key],e.before),label+" before "+e.key);result[e.key]=e.after;}
 }return result;
}
const D=JSON.parse(await read(FIXED_D));
ok(D.schema==="heptatorch.main4395-two-cold.complete-workflow-derivation.v1","fixed4395 derivation");
await reads([...Object.values(D.execution),D.component_derivation,...Object.values(D.original),...Object.values(D.fixed_sources),D.source_ready,...Object.values(D.console.post_capture).filter(p=>p&&typeof p==="object"&&p.path)]);
const E=D.execution,W=JSON.parse(body(E.workflow_input)),I=JSON.parse(body(E.cold_input)),CD=JSON.parse(body(D.component_derivation)),oldW=JSON.parse(body(D.original.workflow_input)),oldI=JSON.parse(body(D.original.cold_input));
ok(W.schema==="heptatorch.main4395-two-cold.workflow-input.v1"&&I.schema==="heptatorch.main4395-two-cold.input.v1","both current schemas");
roster(W.files,"workflow376");roster(I.files,"cold366");
ok(W.file_count===376&&W.files.length===376&&W.python_count===57&&W.files.filter(p=>p.path.endsWith(".py")).length===57&&W.full_file_bytes===71974116&&W.files.reduce((a,p)=>a+p.bytes,0)===W.full_file_bytes,"complete376/57/71974116");
ok(I.file_count===366&&I.files.length===366&&I.python_count===49&&I.files.filter(p=>p.path.endsWith(".py")).length===49&&I.files.reduce((a,p)=>a+p.bytes,0)===I.full_file_bytes,"complete366/49 cold census");
subset(oldI.files,I.files,"old239 preserved");subset(oldW.files,W.files,"old244 preserved");subset(I.files,W.files,"current366 preserved");
await reads(W.files);
ok(same(patchFields(oldI,CD.whole_input_field_edits,false,"I forward"),I),"entire I forward");
ok(same(patchFields(I,CD.whole_input_field_edits,true,"I inverse"),oldI),"entire I inverse");
ok(same(patchFields(oldW,D.whole_workflow_input_field_edits,false,"W forward"),W),"entire W forward");
ok(same(patchFields(W,D.whole_workflow_input_field_edits,true,"W inverse"),oldW),"entire W inverse");
ok(same(CD.program,E.cold)&&same(CD.input,E.cold_input)&&same(CD.runtime.current,I.files)&&same(CD.runtime.original,oldI.files)&&CD.runtime.full_file_bytes===I.full_file_bytes,"component whole binding");
const FI=JSON.parse(body(D.fixed_sources.forward_input)),AI=JSON.parse(body(D.fixed_sources.adamw_input)),CI=JSON.parse(body(D.fixed_sources.client_input)),SI=JSON.parse(body(D.fixed_sources.source_input)),RI=JSON.parse(body(D.fixed_sources.recovery_input)),PI=JSON.parse(body(D.fixed_sources.retained_parent_input)),C=JSON.parse(body(D.fixed_sources.original_contract));
for(const [v,n]of [[FI,352],[AI,303],[CI,245],[SI,227]]){ok(v.files.length===n&&v.file_count===n,"parent complete population "+n);subset(v.files,I.files,"whole parent closure "+n);}
ok(same(W.retained_files,I.retained_files)&&same(I.retained_files,PI.retained_files)&&same(W.retained_files,oldW.retained_files)&&W.retained_files.length===68,"complete original retained68");
ok(I.retained_commit===PI.retained_commit&&I.retained_commit===W.retained_commit&&I.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b"&&I.retained_tree===PI.retained_tree&&I.retained_tree===W.retained_tree,"exact original retained commit and tree");
await reads(W.retained_files);
const Q=body(E.cold),F=body(E.workflow),PF=body(E.preflight),O=body(E.parent_supervisor),EM=body(E.emitter),Y=body(E.yaml),P=body(D.fixed_sources.utility),S=body(D.fixed_sources.supervisor),FU=body(D.fixed_sources.forward_program),AU=body(D.fixed_sources.adamw_program),CU=body(D.fixed_sources.client_program),SU=body(D.fixed_sources.source),RU=body(D.fixed_sources.recovery);
const qf=parseDefs(Q),ff=parseDefs(F),pf=parseDefs(P),fu=parseDefs(FU),au=parseDefs(AU),cu=parseDefs(CU),su=parseDefs(SU),ru=parseDefs(RU),sf=parseDefs(S),of=parseDefs(O);
ok(rep(body(D.original.cold),CD.whole_program_literal_edits,false,"Q forward")===Q,"entire Q forward");
ok(rep(Q,CD.whole_program_literal_edits,true,"Q inverse")===body(D.original.cold),"entire Q inverse");
ok(CD.whole_program_literal_edits.length===35&&Object.keys(qf).length===15,"35 complete literals/15 definitions");
for(const r of CD.complete_function_preservation){const b=parseDefs(body(D.original.cold))[r.name],a=qf[r.name];ok(same(id(b),r.before)&&same(id(a),r.after)&&r.byte_equal===(a===b),"whole function identity "+r.name);}
for(const n of ["require","identity","initial_read","module","elf_header","output_tree"])ok(qf[n]===parseDefs(body(D.original.cold))[n],"complete original helper "+n);
for(const r of D.exact_derivations){ok(rep(body(r.before),r.edits,false,r.name+" forward")===body(r.after),"entire forward "+r.name);ok(rep(body(r.after),r.edits,true,r.name+" inverse")===body(r.before),"entire inverse "+r.name);}
for(const r of D.unchanged_whole_programs)ok(body(r.before)===body(r.after),"complete unchanged "+r.name);
ok(same(D.exact_derivations.map(r=>r.edits.length),[15,3,9]),"15+3+9 original program/YAML literal groups");
const bindings={UTILITY:"utility",SOURCE_PROGRAM:"source",SOURCE_INPUT:"source_input",CLIENT_PROGRAM:"client_program",CLIENT_INPUT:"client_input",ADAMW_PROGRAM:"adamw_program",ADAMW_INPUT:"adamw_input",FORWARD_PROGRAM:"forward_program",FORWARD_INPUT:"forward_input",RETAINED_PARENT_INPUT:"retained_parent_input"};
for(const[n,k]of Object.entries(bindings))ok(same(constant(Q,n),D.fixed_sources[k]),"complete Q constant "+n);
for(const[n,p]of [["UTILITY",D.fixed_sources.utility],["COLD",E.cold],["COLD_INPUT",E.cold_input]])ok(same(constant(F,n),p),"complete F constant "+n);
for(const[k,p]of Object.entries(W.programs))ok(W.files.some(v=>same(v,p)),"program role in runtime "+k);
for(const[k,p]of Object.entries(W.inputs))ok(W.files.some(v=>same(v,p)),"input role in runtime "+k);
for(const k of ["client_program","client_input","adamw_program","adamw_input","forward_program","forward_input"])ok(same(I[k],D.fixed_sources[k]),"exact nested chain "+k);
ok(same(FI.parent_program,AI.program)&&same(FI.parent_input,D.fixed_sources.adamw_input)&&same(AI.parent_program,CI.program)&&same(AI.parent_input,D.fixed_sources.client_input),"real complete nested parent bindings");
inc(qf.bootstrap,["dict(os.environ) == BASE3","sys.flags.no_site == 1","platform.machine() == \"x86_64\"","compile(body, str(path), \"exec\", dont_inherit=True, optimize=0)","root, R, SI, source_fact = U.bind","F.bind(repository, repository / FORWARD_INPUT[\"path\"]","len(forward_binding) == 6","len(adamw_binding) == 6","len(client_binding) == 7","P.same(client_binding[3], SI)","whole352","str(interpreter), chain"],"complete cold bootstrap");
ok(fu.bind.includes("return root, A, R, adamw_binding, I, input_fact"),"real final six-slot bind");
ok(/^def read_source\(root, A, R, adamw_binding, I, input_fact, recovery_output,\n                source_output, client_output, adamw_output, output\):/.test(fu.read_source),"real final eleven-position reader");
inc(fu.construct,["A.read_source(*adamw_binding, recovery_output, source_output,","client_output, adamw_output)"],"full AdamW reader");
inc(au.construct,["C.read_client(*client_binding, recovery_output, source_output, client_output)"],"full client reader");
inc(cu.construct,["U.read_source(root, R, UI, upin, recovery_output, source_output)"],"full original4393 reader");
inc(su.construct,["R.read_recovery"],"full main recovery reader");
inc(qf.source_state,["U.read_source(repository, R, SI, source_fact,","F.read_source(*forward_binding, output / \"main-recovery\", output / \"source\",","output / \"client\", output / \"adamw\", output / \"fourteen\")","P.same(client[\"report\"][\"value\"][\"parent_source_readback\"], current)","fv[\"source_checks\"][\"source_summary\"]","fv[\"source_checks\"][\"external_calls\"] == 24285","fv[\"whole_client14\"], FI[\"client14\"]","complete_original4393_SOURCE=current","complete_client_SOURCE=client","complete_AdamW_SOURCE=adamw","complete_current_SOURCE=final","separate_main_client14=value[\"main_client14\"]","separate_current86_client14=value[\"current86_client14\"]"],"complete readback chain");
for(const key of ["source82_count","client14_count","source82_changed","source82_unchanged","all14_clients_whole_unchanged","parent_AdamW_source_readback","source_runtime","source_checks","whole_client14"])ok(fu.calculate.includes('"'+key+'"'),"real final report key "+key);
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
ok(same(I.limits,limits)&&same(PI.limits,limits)&&same(C.limits,limits)&&same(FI.original14_limits,limits)&&same(AI.original14_limits,limits)&&same(D.unchanged_limits,limits),"all14 original exact limits");
ok(same(I.compiler,PI.compiler)&&same(I.compiler,C.compiler)&&same(I.linker,PI.linker)&&same(I.linker,C.linker),"whole fixed compiler/linker");
const globals_checked={cold:globals(Q,"cold"),workflow:globals(F,"workflow")};
for(const n of [...new Set([...Q.matchAll(/\bA\.([A-Za-z_]\w*)/g)].map(m=>m[1]))])ok(new RegExp("\\b"+n+"=").test(pf.api),"actual P.api member "+n);
for(const n of [...new Set([...(Q+"\n"+F).matchAll(/\bP\.([A-Za-z_]\w*)\(/g)].map(m=>m[1]))])ok(!!pf[n]||new RegExp("^class "+n+"[(:]","m").test(P),"actual bound P method "+n);
for(const [s,o,v]of [[Q,I,"I"],[F,W,"W"],[PF,W,"W"]])for(const key of [...new Set([...s.matchAll(new RegExp("\\b"+v+"\\[\"([^\"]+)\"\\]","g"))].map(m=>m[1]))])ok(Object.hasOwn(o,key),"literal top-level input "+v+"."+key);


const SD=JSON.parse(body(SI.derivation)),AD=JSON.parse(body(AI.derivation)),FD=JSON.parse(body(FI.derivation)),XM=JSON.parse(body(RI.history.export_manifest)),M=JSON.parse(body(D.fixed_sources.manifest)),PM=JSON.parse(body(FD.source4393_parts));
ok(same(SD.source82_after,AD.source82_before)&&same(AD.source82_after,FD.source82_before)&&same(FD.source82_after,FI.source82)&&same(AD.client14_after,FD.client14)&&same(FD.client14,FI.client14),"entire source82 and client14 chain");
ok(same(AD.before_runtime,SD.after_runtime)&&same(FD.before_runtime,AD.after_runtime)&&same(FD.after_runtime,FI.source_runtime)&&same(W.source_runtime,FI.source_runtime),"whole three aggregate identity chain");
const byteBodies=new Map();for(const p of records)byteBodies.set(p.blob_sha,body(p));
function wholeByIdentity(p,label){const raw=byteBodies.get(p.blob_sha);ok(typeof raw==="string"&&same(id(raw),pin3(p)),"whole restored body "+label);return raw;}
let logicalFiles=0,logicalBytes=0,partIntervals=0;
for(const domain of ["parent82","client14"]){
 ok(same(Object.keys(XM.domains[domain]).sort(),Object.keys(RI.logical[domain]).sort()),"exact original domain paths "+domain);
 for(const name of Object.keys(RI.logical[domain]).sort()){
  const row=XM.domains[domain][name], wanted=RI.logical[domain][name];let raw="",offset=0;
  for(const p of row.parts){const carrier=RI.parts[p.blob_sha];ok(!!carrier&&p.offset===offset&&p.bytes===carrier.bytes&&p.sha256===carrier.sha256&&p.bytes<=400000,"complete original part "+domain+"/"+name+"@"+offset);raw+=body(carrier);offset+=p.bytes;partIntervals++;}
  ok(same(pin3(row.original),pin3(wanted))&&same(id(raw),pin3(wanted))&&offset===wanted.bytes,"entire logical domain file "+domain+"/"+name);
  byteBodies.set(wanted.blob_sha,raw);logicalFiles++;logicalBytes+=wanted.bytes;
 }
}
ok(logicalFiles===96&&logicalBytes===31675941&&partIntervals===157&&Object.keys(RI.parts).length===149,"all96 separate logical files/149 whole carriers/157 intervals");
ok(XM.logical_files===96&&XM.logical_bytes===logicalBytes,"actual export logical census");
let original4393="",offset4393=0;
for(let index=0;index<PM.parts.length;index++){const r=PM.parts[index];ok(r.ordinal===index&&r.byte_offset===offset4393&&r.pin.bytes<=700000,"ordered complete4393 aggregate part "+index);original4393+=body(r.pin);offset4393+=r.pin.bytes;}
ok(PM.parts.length===22&&same(id(original4393),pin3(SD.after_runtime))&&same(PM.logical_after,SD.after_runtime),"whole4393 original aggregate");
byteBodies.set(SD.after_runtime.blob_sha,original4393);
function changeFunctions(raw,changes,additions,reverse,label){
 let out=raw;
 if(reverse)for(const row of [...additions].reverse()){const text=body(row.definition);ok(out.endsWith(text),label+" complete appended inverse "+row.name);out=out.slice(0,-text.length);}
 for(const row of(reverse?[...changes].reverse():changes)){
  const before=body(reverse?row.after:row.before),after=body(reverse?row.before:row.after);
  ok(before!==after&&out.split(before).length-1===1,label+" exact complete definition "+row.name);
  out=out.replace(before,after);
 }
 if(!reverse)for(const row of additions){const text=body(row.definition);ok(!out.includes(text),label+" absent complete appended function "+row.name);out+=text;}
 return out;
}
const original4394=changeFunctions(original4393,AD.changed_functions,AD.added_functions,false,"4393 to4394");
ok(same(id(original4394),pin3(AD.after_runtime)),"whole4394 aggregate identity");
ok(changeFunctions(original4394,AD.changed_functions,AD.added_functions,true,"4394 to4393")===original4393,"entire4394 inverse");
const current4395=changeFunctions(original4394,FD.changed_functions,[FD.added_function],false,"4394 to4395");
ok(same(id(current4395),pin3(FI.source_runtime))&&current4395.length===15401478,"whole4395 aggregate identity");
ok(changeFunctions(current4395,FD.changed_functions,[FD.added_function],true,"4395 to4394")===original4394,"entire4395 inverse");
byteBodies.set(AD.after_runtime.blob_sha,original4394);byteBodies.set(FI.source_runtime.blob_sha,current4395);
for(const[name,p]of Object.entries(FI.source82))wholeByIdentity(p,"source82/"+name);
for(const[name,p]of Object.entries(FI.client14))wholeByIdentity(p,"client14/"+name);
ok(Object.keys(FI.source82).length===82&&Object.keys(FI.client14).length===14&&Object.values(FI.client14).reduce((n,p)=>n+p.bytes,0)===344707,"all82 current source and14 merged client whole bodies");
const optimBefore=wholeByIdentity(AD.AdamW_append.before,"whole original optimizer38177"),optimAfter=wholeByIdentity(AD.AdamW_append.after,"whole final optimizer39111"),optimAppend=body(AD.AdamW_append.append);
ok(optimBefore.length===38177&&optimAppend.length===934&&optimAfter===optimBefore+optimAppend&&optimAfter.slice(0,-934)===optimBefore,"complete original optimizer plus934 append exact inverse");
function parseHia(raw,label){
 const defs={},imports={},signatures={};
 const re=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\([^)]*\))\n/gm;
 for(const m of raw.matchAll(re)){
  if(Object.hasOwn(signatures,m[1]))throw Error(label+" duplicate signature "+m[1]);
  const parameters=m[2]?m[2].split(",").map(x=>x.trim().split(":").at(-1)):[],results=m[3]?m[3].split(",").map(x=>x.trim()):[],effects=m[4]?m[4].split(",").map(x=>x.trim()).sort():[];
  if(parameters.length>16||results.length>3)throw Error(label+" ABI limit");
  signatures[m[1]]={parameters,results,effects};
  if(m[5]==="external()")imports[m[1]]=signatures[m[1]];
  else{const end=raw.indexOf("\nend\n",m.index+m[0].length);if(end<0)throw Error(label+" missing complete end");const text=raw.slice(m.index,end+5);if((text.match(/^block /gm)||[]).length>256)throw Error(label+" per-function blocks");defs[m[1]]=text;}
 }
 if(Object.keys(signatures).length!==(raw.match(/^fn /gm)||[]).length)throw Error(label+" full header coverage");
 return{definitions:defs,imports,signatures,counts:{functions:Object.keys(defs).length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:id(raw).bytes}};
}
const aggregate=parseHia(current4395,"aggregate4395");
ok(aggregate.counts.functions===4395&&aggregate.counts.blocks===44885&&aggregate.counts.instructions===209214,"full aggregate count4395/44885/209214");
ok(M.units.length===64&&new Set(M.units.map(u=>u.name)).size===64&&same(M.runtime,{path:"runtime.hepta",sha256:FI.source_runtime.sha256,functions:4395,blocks:44885,instructions:209214}),"final64 manifest and exact aggregate counts");
const units=[],owners=new Map(),exports=new Map(),graph={};let externalCalls=0;
for(const u of M.units){
 const path="tools/current_runtime/source/"+u.path,pin=FI.source82[path],raw=wholeByIdentity(pin,path),parsed=parseHia(raw,u.name),c=parsed.counts;
 ok(pin.sha256===u.sha256&&/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z0-9_]*\n/.test(raw),"whole unit envelope/manifest identity "+u.name);
 ok(c.source_bytes<=limits.source_bytes&&c.signatures<=limits.functions&&c.blocks<=limits.blocks&&c.instructions<=limits.instructions,"all unchanged source capacities "+u.name);
 let localExternal=0;for(const text of Object.values(parsed.definitions)){
  const targets=[...text.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1]);
  if(targets.length!==text.split(" = call(").length-1)throw Error(u.name+" call coverage");
  for(const name of targets){if(!Object.hasOwn(parsed.signatures,name))throw Error(u.name+" undeclared call "+name);if(Object.hasOwn(parsed.imports,name))localExternal++;}
 }
 const declared=FD.module_plan.complete_units.find(x=>x.name===u.name);
 ok(!!declared&&same(declared.identity,pin3(pin))&&same(declared.counts,c)&&declared.external_calls===localExternal,"complete original per-unit count and call contract "+u.name);
 externalCalls+=localExternal;
 const exportLine=raw.match(/^exports\(([^)]*)\)\n/m);if(!exportLine)throw Error(u.name+" exports");
 const names=exportLine[1]?exportLine[1].split(",").map(x=>x.trim()):[];
 for(const name of names){if(!parsed.definitions[name]||exports.has(name))throw Error(u.name+" export ownership "+name);exports.set(name,{unit:u.name,abi:parsed.signatures[name]});}
 if(!["rng03","owners"].includes(u.name))for(const [name,text]of Object.entries(parsed.definitions)){if(owners.has(name)||aggregate.definitions[name]!==text)throw Error(u.name+" complete aggregate ownership "+name);owners.set(name,u.name);}
 units.push({name:u.name,path,identity:pin3(pin),counts:c,external_calls:localExternal,parsed});
}
ok(externalCalls===24285&&owners.size===4395&&Object.keys(aggregate.definitions).every(n=>owners.has(n)),"all4395 exact owned bodies and24285 external call sites");
for(const unit of units){const deps=new Set();for(const[name,abi]of Object.entries(unit.parsed.imports)){const target=exports.get(name);if(!target||target.unit===unit.name||!same(abi,target.abi))throw Error(unit.name+" full import ABI "+name);deps.add(target.unit);}graph[unit.name]=[...deps].sort();ok(same(graph[unit.name],FD.module_plan.dependencies[unit.name]),"complete module dependency/ABI "+unit.name);}
const remaining=new Set(Object.keys(graph)),layers=[];while(remaining.size){const layer=[...remaining].filter(n=>graph[n].every(dep=>!remaining.has(dep)));if(!layer.length)throw Error("module DAG cycle");layers.push(layer);for(const name of layer)remaining.delete(name);}
ok(layers.flat().length===64,"all64 module DAG finite");
const unchanged={},changed=[];
for(const u of M.units){const path="tools/current_runtime/source/"+u.path,a=PI.original_source70[path],b=FI.source82[path];
 if(a&&a.bytes===b.bytes&&a.sha256===b.sha256){ok(!!C.products[u.name+".o"],"original exact object descriptor "+u.name);unchanged[u.name]={source_path:path,source:b,object:C.products[u.name+".o"]};}
 else changed.push({name:u.name,path,original_source:a??null,current_source:b});
}
ok(Object.keys(unchanged).length===25&&same(unchanged,I.unchanged_original_objects)&&same(unchanged,CD.original_objects.whole25)&&same(changed,CD.original_objects.remaining39),"independently recomputed whole25 old-object domains and39 remaining units");
const reconstruction={original96:{domains:["parent82","client14"],logical_files:logicalFiles,logical_bytes:logicalBytes,whole_unique_parts:149,intervals:partIntervals,historical_physical_JSON_integers_not_reencoded:true},original4393:pin3(SD.after_runtime),original4394:pin3(AD.after_runtime),final4395:pin3(FI.source_runtime),both_complete_inverse:true,source82:FI.source82,client14:FI.client14,unit_facts:units.map(({parsed,...x})=>x),module_dependencies:graph,external_calls:externalCalls,all25_original_object_domains:unchanged};


ok(I.build_scope.functions===4395&&I.build_scope.blocks===44885&&I.build_scope.instructions===209214&&I.build_scope.units===64&&I.build_scope.external_calls===24285&&I.build_scope.merged_client14_bytes===344707&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65&&W.build_scope.original_whole_unit_objects===25,"exact4395/64/65/68/25/24285 domains");
inc(qf.verify_cold,["B[\"limits\"], C[\"limits\"]","len(B[\"limits\"]) == 14","len(B[\"processes\"]) == 65","stdout_EOF","stderr_EOF","not p.get(\"timed_out\")","elf_header(A, image","C[\"products\"][name + \".o\"]","struct.pack(\"<3Q\", 64, 4, 0)","h[9] == 24","C[\"limits\"][\"stack_path_bytes\"]","source_report[\"external_call_sites\"]","len(products) == 68"],"actual complete ELF/build reader");
inc(qf.compare_builds,["== 25","== 68","== 64","== 24285","custody.read(Path(a[\"path\"]), a) == custody.read(Path(b[\"path\"]), b)"],"complete cross-build products");
ok(qf.elf_header===pf.elf_header,"original ELF helper bound locally whole");
inc(pf.recovery_terminals,["output / \"recovery\"","output / \"recovery/recovered\"","command, 900","RI[\"retained_restore_timeout_seconds\"]"],"original retained topology and caps");
const phaseCaps=[2040,600,600,600,600,600,600,600,600,600,330,330];
inc(qf.commands,["(\"retained\", retained, 2040)","(\"main-recovery\", recovered, 600)","(\"source\", source + [\"--mode\", \"run\"], 600)","(\"source-read\", source + [\"--mode\", \"read\"], 600)","(\"client\", client + [\"--mode\", \"run\"], 600)","(\"client-read\", client + [\"--mode\", \"read\"], 600)","(\"adamw\", adamw + [\"--mode\", \"run\"], 600)","(\"adamw-read\", adamw + [\"--mode\", \"read\"], 600)","(\"fourteen\", forward + [\"--mode\", \"run\"], 600)","(\"fourteen-read\", forward + [\"--mode\", \"read\"], 600)","compiler, linker, output / label), 330)","P.builder_argv(interpreter, output / \"fourteen/source82\"","(\"client\", \"adamw\")"],"exact twelve phase deadlines and real parent outputs");
inc(qf.run,["(output / \"recovery\").mkdir()","P.run_process(P.api(), custody, S, argv,","receipt[\"value\"][\"exit_code\"] == 0","receipt[\"value\"][\"stderr_bytes\"] == 0","P.put_report(output / \"REPORT.json\", value)","return read_complete(bound, output)","P.put_report(output / \"FAILURE.json\", failure)","raise"],"real supervision and primary failure retention");
inc(qf.read_complete,["result = calculate(bound, output)","raw == P.encode(result) and P.same(P.decode(raw), result)"],"whole independent report bytes recomputed");
inc(qf.output_tree,["64 << 20","1 << 30","P.inventory(output)","REPORT.json","FAILURE.json"],"original bounded complete output tree");
inc(qf.calculate,["output / \"fourteen/source82\"","functions=4395, blocks=44885, instructions=209214, units=64","actual_external_relocations_per_build=24285","complete_merged_client14=True, complete_SOURCE_chain=True","linked_HIA_image_executed=False","numerical_qualification=False"],"complete actual report shape");
inc(ff.run_workflow,["for phase in (\"run\", \"read\"):","P.run_process(P.api(), custody, S, child_command(state, phase)","W[\"phase_seconds\"][phase]","complete_result(state, phase)","P.same(reports[0], reports[1])"],"independent stopped run/read");
inc(ff.supervise_workflow,["O.execute(argv, directory, 9900","P.stopped(P.api(), custody, O, directory, argv, 9900","returned[\"exit_code\"] == 0","value[\"status\"] == STATUS"],"original real-context outer supervision");
inc(sf.execute,["env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","start_new_session=True"],"original exactBASE3 child");
inc(of.execute,["env=source_parent_environment()","start_new_session=True","mirror_stdout=False"],"unchanged real-context parent");
inc(ff.setup,["context = {key: os.environ[key] for key in FIELDS}","GITHUB_REPOSITORY","GITHUB_JOB","RUNNER_OS","current-job.json",".git/HEAD","9900","205","167","2 << 20"],"strict actual job entry");
for(const k of W.actual_context.fields)ok(F.includes('"'+k+'"')&&PF.includes('"'+k+'"'),"actual field in both entries "+k);
ok(W.actual_context.fields.length===11&&W.actual_context.inner_environment.PATH==="os.defpath","all eleven real fields and separate child environment");
inc(ff.seal_common_report,["gzip.compress(raw, compresslevel=9, mtime=0)","gzip.decompress(actual) == raw","original_file_retained=True"],"whole report lossless inverse");
inc(ff.emit_workflow,["P.stopped(P.api(), custody, O","retain_failed_tool(state)","stop_error","E.emit_complete_or_index","modes.get(role) == \"complete\"","W[\"required_success_whole_roles\"]","raise stop_error"],"complete evidence and failed stop cannot pass");
inc(ff.retain_failed_tool,["last_failed_original_process","item[\"name\"] + \".stderr\"","item[\"name\"] + \".o\"","P.put(target, body)"],"complete failing compiler streams");
ok(W.emission_roles.length===499&&W.role_count===499&&new Set(W.emission_roles.map(r=>r.role)).size===499&&new Set(W.emission_roles.map(r=>r.path)).size===499,"all499 unique evidence roles and paths");
const oldRoles=new Set(oldW.emission_roles.map(r=>r.role));
ok(same(W.emission_roles.filter(r=>oldRoles.has(r.role)),oldW.emission_roles)&&same(W.emission_roles.filter(r=>!oldRoles.has(r.role)),D.console.added_roles)&&D.console.added_roles.length===27,"all472 original ordered roles plus exact27");
const oldPriorities=new Set(oldW.priority_roles);
ok(same(W.priority_roles.filter(r=>oldPriorities.has(r)),oldW.priority_roles)&&W.priority_roles.length===177&&W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r)),"all original165 priority order plus12 phase failures");
ok(W.required_success_whole_roles.length===21&&oldW.required_success_whole_roles.every(r=>W.required_success_whole_roles.includes(r))&&W.required_success_whole_roles.every(r=>W.priority_roles.includes(r)),"original15 plus6 required full stopped receipts");
ok(same(D.console.required_whole_roles,W.required_success_whole_roles)&&same(D.console.complete_rosters_bound_by_workflow_input,E.workflow_input),"entire console contract binding");
ok(W.console_bytes===2097152&&EM.includes("LIMIT=2*1024*1024")&&EM.includes("ROLE_PRIORITY.get(row[\"role\"]"),"single unchanged2MiB emitter cap");
ok(same(W.post_capture,D.console.post_capture)&&W.post_capture.no_index_only_as_complete_body===true&&typeof body(W.post_capture.gzip_decoder)==="string"&&typeof body(W.post_capture.console_decoder)==="string","complete fixed hosted gzip and console decoders available");
const steps=Y.slice(Y.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);ok(steps.length===7,"exact seven actual steps");
const mins=[...Y.matchAll(/timeout-minutes: (\d+)/g)].map(m=>Number(m[1]));
ok(same(mins,[205,10,10,1,5,167,5,5]),"whole job and every step deadline");
ok(mins.slice(1).reduce((n,x)=>n+x,0)===203&&W.budget.total_step_minutes===203,"all203 allocated minutes below205 job");
ok(same(W.phase_seconds,{run:9000,read:600})&&W.controller_seconds===9900&&W.budget.run_phase_cap_sum_seconds===8100,"new enclosing deadlines explicit");
ok(phaseCaps.reduce((n,x)=>n+x,0)===8100&&8100+900===9000&&9000+600+300===9900&&9990+30===167*60,"all original stages and explicit enclosure arithmetic");
ok(W.budget.explicit_supervisor_wait_seconds_all_phases_conservative===12*31&&W.budget.remaining_run_validation_io_margin_after_explicit_waits_seconds===900-12*31&&W.budget.actual_duration_pending===true&&W.budget.actual_runtime_pending===true,"372 explicit-wait allowance and528 unmeasured validation IO margin");
ok(W.budget.outer_shell_timeout_seconds===9990&&W.budget.outer_shell_kill_after_seconds===30&&D.budget.actual_duration_pending===true,"no unobserved timing qualification");
const current=steps[0].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim()),expected=[...new Set(W.files.map(p=>p.path).concat([E.workflow_input.path,E.yaml.path]))].sort();
ok(current.length===378&&same(current,expected)&&same(current,D.runtime.current_checkout378),"whole378 current sparse closure");
const filters=Y.match(/    paths:\n([\s\S]*?)  workflow_dispatch:/)[1].trimEnd().split("\n").map(x=>x.trim().slice(3,-1));ok(same(filters,current),"exact all-runtime push path filter");
const retained=steps[1].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim());ok(retained.length===68&&same([...retained].sort(),W.retained_files.map(p=>p.path).sort()),"original full68 retained checkout");
const oldY=body(D.original.yaml),oldSteps=oldY.slice(oldY.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);
ok(steps[1]===oldSteps[1].replaceAll(".main4393-source-cold-retained",".main4395-source-cold-retained"),"whole retained step only local root changes");
const inline=Y.split("<<'MAIN4395_PREFLIGHT'\n")[1].split("          MAIN4395_PREFLIGHT\n")[0].split("\n").slice(0,-1).map(l=>l.slice(10)).join("\n")+"\n";
ok(inline===PF,"complete inline preflight equals fixed source");
ok(Y.split(W.programs.workflow.path+" --mode supervise").length===2&&Y.split(W.programs.workflow.path+" --mode emit").length===2,"exact controller modes");
ok(Y.split(E.workflow_input.sha256).length-1===3,"all three whole workflow SHA pins");
inc(Y,["timeout --signal=TERM --kill-after=30s 9990s","timeout --signal=TERM --kill-after=30s 270s","contents: read","cancel-in-progress: false","runs-on: ubuntu-24.04","/usr/bin/python3.12 -I -S -B","include-hidden-files: true","compression-level: 0"],"actual YAML");
ok(!Y.includes("continue-on-error")&&!Y.includes("skip ci")&&!Y.includes("secrets."),"no skipped gates or secret expansion");
ok(same(W.qualification,{actual_CPython:false,actual_cold_build:false,linked_HIA_image_executed:false,numerical_qualification:false,Torch_executed:false,public_client_merge_complete:true,default_profile_promoted:false,historical_qualification_transferred:false}),"SOURCE imports declared separately; actual/default/numeric qualification false");
return{schema:"heptatorch.main4395-two-cold.complete-hosted-review.v1",status:"PASS_COMPLETE_STATIC_REPLAY_ONLY",derivation:FIXED_D,execution:E,checks:checks.length,complete_checks:checks,whole_inputs:records.length,whole_input_bytes:records.reduce((n,p)=>n+p.bytes,0),complete_whole_inputs:records,runtime:{workflow:376,python:57,bytes:71974116,cold:366,cold_python:49,cold_bytes:71614320,final_source:352,retained:68,checkout:378},build_scope:W.build_scope,budget:W.budget,global_call_bindings:globals_checked,source_reconstruction:reconstruction,qualification:W.qualification,scope:"Complete source/manifest/call interface/dependency/original limit review only. No Python/HIA program or workflow executed; no numerical/protocol/memory population added; no qualification transferred. All96 export logical bodies and whole82 final source/14 merged clients reconstructed and checked; historical physical JSON integer facts remain original raw bytes, not reserialized as verified facts. Actual compiler/linker and timing acceptance remain pending."};
}
