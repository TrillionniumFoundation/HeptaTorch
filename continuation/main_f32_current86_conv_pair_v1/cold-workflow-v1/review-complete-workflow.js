async function reviewMain4396TwoCold(IO,H) {
"use strict";
const FIXED_D={"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/complete-workflow-derivation.json","blob_sha":"b347ce89a5c282e10d3671d530bf8098693d289d","bytes":679623,"sha256":"70923c79e2bca4ff766ba6f20890d6bb849d633c61af25d2e5c9f13471a14ea3"},parseDefs=(function pydefs(raw){const out={};const rows=[...raw.matchAll(/^(?:def ([A-Za-z_]\w*)\(|class [A-Za-z_]\w*|[A-Za-z_]\w*\s*=|if __name__\s*==)/gm)];for(let i=0;i<rows.length;i++)if(rows[i][1])out[rows[i][1]]=raw.slice(rows[i].index,i+1<rows.length?rows[i+1].index:raw.length);return out;});
const checks=[],records=[],cache=new Map(),ids=new Map(),rawByBlob=new Map(),fetches=new Map();
function ok(x,s){if(!x)throw Error(s);checks.push(s);}
function stable(v){return Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;}
function same(a,b){return JSON.stringify(stable(a))===JSON.stringify(stable(b));}
function pin3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function id(s){if(!ids.has(s))ids.set(s,H.identity(s));const v=ids.get(s);rawByBlob.set(v.blob_sha,s);return v;}
async function fetchRaw(p){if(rawByBlob.has(p.blob_sha))return rawByBlob.get(p.blob_sha);if(!fetches.has(p.blob_sha))fetches.set(p.blob_sha,(async()=>{const got=await IO.read(p),s=typeof got==="string"?got:got.raw;if(typeof s!=="string"||!same(id(s),pin3(p)))throw Error("full input identity "+p.path);return s;})());return await fetches.get(p.blob_sha);}
function accept(p,v){const s=typeof v==="string"?v:v.raw;ok(typeof s==="string","whole UTF8 "+p.path);ok(same(id(s),pin3(p)),"whole three identities "+p.path);const k=p.path+"\0"+p.blob_sha;if(!cache.has(k)){cache.set(k,s);records.push({...p});}return s;}
async function read(p){const k=p.path+"\0"+p.blob_sha;return cache.has(k)?accept(p,cache.get(k)):accept(p,await fetchRaw(p));}
async function reads(ps){for(let n=0;n<ps.length;n+=8){const bs=ps.slice(n,n+8),rs=await Promise.allSettled(bs.map(p=>cache.has(p.path+"\0"+p.blob_sha)?Promise.resolve(cache.get(p.path+"\0"+p.blob_sha)):fetchRaw(p)));for(let i=0;i<bs.length;i++){if(rs[i].status!=="fulfilled")throw Error("whole read "+bs[i].path+": "+String(rs[i].reason));accept(bs[i],rs[i].value);}}}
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
ok(D.schema==="heptatorch.main4396-two-cold.complete-workflow-derivation.v1","fixed complete4396 derivation");
await reads([...Object.values(D.execution),D.component_derivation,...Object.values(D.original),...Object.values(D.fixed_sources),D.source_ready,...Object.values(D.console.post_capture).filter(p=>p&&typeof p==="object"&&p.path)]);
const parent=await Function(body(D.original.review_entry))()({read:fetchRaw},{...H,identity:id});
const parentSerialized=JSON.stringify(parent,null,2)+"\n";
ok(parent.checks===6099&&parent.whole_inputs===455&&parent.whole_input_bytes===91327613&&parent.status==="PASS_COMPLETE_STATIC_REPLAY_ONLY","complete original6099/455/91327613 entry really rerun");
ok(parentSerialized===body(D.original.complete_review)&&same(id(parentSerialized),pin3(D.original.complete_review)),"entire original sealed finding byte-identical");
for(const p of parent.complete_whole_inputs)accept(p,await fetchRaw(p));
const E=D.execution,W=JSON.parse(body(E.workflow_input)),I=JSON.parse(body(E.cold_input)),CD=JSON.parse(body(D.component_derivation)),oldW=JSON.parse(body(D.original.workflow_input)),oldI=JSON.parse(body(D.original.cold_input));
ok(W.schema==="heptatorch.main4396-two-cold.workflow-input.v1"&&I.schema==="heptatorch.main4396-two-cold.input.v1","exact new schemas");
roster(W.files,"workflow427");roster(I.files,"cold413");
for(const[v,num,py,bytes]of[[I,413,58,73743143],[W,427,70,74174239]])ok(v.file_count===num&&v.files.length===num&&v.python_count===py&&v.files.filter(p=>p.path.endsWith(".py")).length===py&&v.full_file_bytes===bytes&&v.files.reduce((n,p)=>n+p.bytes,0)===bytes,"whole runtime census "+num+"/"+py+"/"+bytes);
subset(oldI.files,I.files,"all original366 cold files");subset(oldW.files,W.files,"all original376 workflow files");subset(I.files,W.files,"all current413 cold files");
await reads(W.files);
ok(same(patchFields(oldI,CD.whole_input_field_edits,false,"I forward"),I)&&same(patchFields(I,CD.whole_input_field_edits,true,"I inverse"),oldI),"whole I forward and inverse");
ok(same(patchFields(oldW,D.whole_workflow_input_field_edits,false,"W forward"),W)&&same(patchFields(W,D.whole_workflow_input_field_edits,true,"W inverse"),oldW),"whole W forward and inverse");
ok(CD.whole_input_field_edits.length===14&&D.whole_workflow_input_field_edits.length===23,"exact14 and23 JSON field groups");
ok(same(CD.program,E.cold)&&same(CD.input,E.cold_input)&&same(CD.runtime.current_input,E.cold_input)&&same(CD.runtime.original_input,D.original.cold_input)&&CD.runtime.current_count===413&&CD.runtime.original_count===366&&CD.runtime.full_file_bytes===73743143,"complete component input contract");
const VI=JSON.parse(body(D.fixed_sources.conv_input)),FI=JSON.parse(body(D.fixed_sources.forward_input)),AI=JSON.parse(body(D.fixed_sources.adamw_input)),CI=JSON.parse(body(D.fixed_sources.client_input)),SI=JSON.parse(body(D.fixed_sources.source_input)),PI=JSON.parse(body(D.fixed_sources.retained_parent_input)),C=JSON.parse(body(D.fixed_sources.original_contract));
for(const[v,num]of[[VI,397],[FI,352],[AI,303],[CI,245],[SI,227]]){ok(v.files.length===num&&v.file_count===num,"whole producer population "+num);subset(v.files,I.files,"all producer files "+num);}
ok(VI.python_files===48&&VI.full_file_bytes===72671117&&VI.files.reduce((n,p)=>n+p.bytes,0)===72671117,"actual397/48/72671117 source declaration");
ok(same(W.retained_files,I.retained_files)&&same(I.retained_files,PI.retained_files)&&same(W.retained_files,oldW.retained_files)&&W.retained_files.length===68,"all original68 retained files unchanged");
ok(I.retained_commit===PI.retained_commit&&I.retained_commit===W.retained_commit&&I.retained_commit==="fbacd3681ba12533e41ee1aba2cfc664490a526b"&&I.retained_tree===PI.retained_tree&&I.retained_tree===W.retained_tree,"original exact retained commit/tree");
await reads(W.retained_files);
const Q=body(E.cold),F=body(E.workflow),PF=body(E.preflight),O=body(E.parent_supervisor),EM=body(E.emitter),Y=body(E.yaml),P=body(D.fixed_sources.utility),S=body(D.fixed_sources.supervisor),VU=body(D.fixed_sources.conv_program),FU=body(D.fixed_sources.forward_program),AU=body(D.fixed_sources.adamw_program),CU=body(D.fixed_sources.client_program),SU=body(D.fixed_sources.source),oldQ=body(D.original.cold);
const qf=parseDefs(Q),ff=parseDefs(F),pf=parseDefs(P),vu=parseDefs(VU),fu=parseDefs(FU),au=parseDefs(AU),cu=parseDefs(CU),su=parseDefs(SU),sf=parseDefs(S),of=parseDefs(O),oldQf=parseDefs(oldQ);
ok(rep(oldQ,CD.whole_program_literal_edits,false,"Q forward")===Q&&rep(Q,CD.whole_program_literal_edits,true,"Q inverse")===oldQ,"whole Q forward and inverse");
ok(CD.whole_program_literal_edits.length===18&&Object.keys(qf).length===15,"18 complete cold literal groups and15 definitions");
for(const row of CD.complete_function_preservation){const before=oldQf[row.name],after=qf[row.name];ok(same(id(before),row.before)&&same(id(after),row.after)&&row.byte_equal===(before===after),"whole function declared "+row.name);}
for(const name of["require","identity","initial_read","module","elf_header","output_tree"])ok(qf[name]===oldQf[name],"unchanged complete helper "+name);
for(const row of D.exact_derivations){ok(rep(body(row.before),row.edits,false,row.name+" forward")===body(row.after),"whole program forward "+row.name);ok(rep(body(row.after),row.edits,true,row.name+" inverse")===body(row.before),"whole program inverse "+row.name);}
for(const row of D.unchanged_whole_programs)ok(body(row.before)===body(row.after),"whole unmodified program "+row.name);
ok(same(D.exact_derivations.map(row=>row.edits.length),[18,3,9]),"18+3+9 complete controller/preflight/YAML edits");
for(const row of D.prepublication_draft_interface_corrections.whole_before_images_recoverable_by_exact_inverse){const raw=rep(body(row.final),[row.whole_literal],true,"unexecuted draft inverse "+row.name);ok(same(id(raw),pin3(row.draft)),"whole unexecuted draft before-image identity "+row.name);}
const bindings={UTILITY:"utility",SOURCE_PROGRAM:"source",SOURCE_INPUT:"source_input",CLIENT_PROGRAM:"client_program",CLIENT_INPUT:"client_input",ADAMW_PROGRAM:"adamw_program",ADAMW_INPUT:"adamw_input",FORWARD_PROGRAM:"forward_program",FORWARD_INPUT:"forward_input",CONV_PROGRAM:"conv_program",CONV_INPUT:"conv_input",RETAINED_PARENT_INPUT:"retained_parent_input"};
for(const[name,key]of Object.entries(bindings))ok(same(constant(Q,name),D.fixed_sources[key]),"actual cold fixed constant "+name);
ok(same(constant(Q,"PREVIOUS_COLD"),D.original.cold)&&same(constant(Q,"PREVIOUS_INPUT"),D.original.cold_input),"actual unchanged4395 program and input");
for(const[name,pin]of[["UTILITY",D.fixed_sources.utility],["COLD",E.cold],["COLD_INPUT",E.cold_input]])ok(same(constant(F,name),pin),"actual controller fixed constant "+name);
for(const[key,pin]of Object.entries(W.programs))ok(W.files.some(v=>same(v,pin)),"whole program role "+key);
for(const[key,pin]of Object.entries(W.inputs))ok(W.files.some(v=>same(v,pin)),"whole input role "+key);
for(const key of["client_program","client_input","adamw_program","adamw_input","forward_program","forward_input","conv_program","conv_input"])ok(same(I[key],D.fixed_sources[key]),"exact nested field "+key);
ok(same(VI.parent_program,FI.program)&&same(VI.parent_input,D.fixed_sources.forward_input)&&same(FI.parent_program,AI.program)&&same(FI.parent_input,D.fixed_sources.adamw_input)&&same(AI.parent_program,CI.program)&&same(AI.parent_input,D.fixed_sources.client_input),"complete real parent producer chain");
inc(qf.bootstrap,["dict(os.environ) == BASE3","sys.flags.no_site == 1",'platform.machine() == "x86_64"','compile(body, str(path), "exec", dont_inherit=True, optimize=0)',"len(forward_binding) == 6","len(adamw_binding) == 6","len(client_binding) == 7","len(conv_binding) == 6","len(conv_binding[3]) == 6","P.same(conv_binding[3][4], forward_binding[4])",'BI["schema"] == "heptatorch.main4395-two-cold.input.v1"','BI["profile"] == forward_binding[4]["profile"]','B = module(bodies[PREVIOUS_COLD["path"]]','V = module(bodies[CONV_PROGRAM["path"]]','chain = (F, forward_binding, V, conv_binding, B, BI)',"whole397 Conv runtime"],"complete new bootstrap");
ok(vu.bind.includes("return root, F, R, fourteen_binding, I, input_fact"),"actual six-slot Conv bind");
ok(/^def read_source\(root, F, R, fourteen_binding, I, input_fact, recovery_output,\n                source_output, client_output, adamw_output, fourteen_output, output\):/.test(vu.read_source),"actual twelve-position Conv reader");
inc(vu.construct,["F.read_source(*fourteen_binding, recovery_output, source_output,","client_output, adamw_output, fourteen_output)"],"whole4395 producer reader");
inc(fu.construct,["A.read_source(*adamw_binding, recovery_output, source_output,","client_output, adamw_output)"],"whole AdamW reader");
inc(au.construct,["C.read_client(*client_binding, recovery_output, source_output, client_output)"],"whole client reader");
inc(cu.construct,["U.read_source(root, R, UI, upin, recovery_output, source_output)"],"whole4393 reader");
inc(su.construct,["R.read_recovery"],"whole original recovery reader");
inc(qf.source_state,["original = B.source_state(repository, retained_root, P, S, U, R, BI, SI, source_fact,","PI, C, custody, bodies, output, interpreter,","(F, forward_binding))",'V.read_source(*conv_binding, output / "main-recovery", output / "source",','output / "client", output / "adamw", output / "fourteen",','output / "conv")','P.same(value["parent_fourteen_forward_source_readback"],','original["complete_current_SOURCE"])',"complete_original4395_SOURCE_state=original","complete_current_SOURCE=final",'source = output / "conv/source82"','value["source_checks"]["external_calls"] == 24247','summary["functions"] == summary["complete_core_bodies_matched"] == 4396'],"actual original17-argument and current12-argument SOURCE interfaces");
ok(/^def source_state\(repository, retained_root, P, S, U, R, I, SI, source_fact,\n                 PI, C, custody, bodies, output, interpreter, chain\):/.test(oldQf.source_state),"whole original17-slot reader signature");
for(const key of["parent_fourteen_forward_source_readback","source82_count","client14_count","source82_changed","source82_unchanged","all14_clients_whole_unchanged","source_runtime","source_checks","whole_client14"])ok(vu.calculate.includes('"'+key+'"'),"actual producer result field "+key);
const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
ok(same(I.limits,limits)&&same(PI.limits,limits)&&same(C.limits,limits)&&same(VI.original14_limits,limits)&&same(FI.original14_limits,limits)&&same(AI.original14_limits,limits)&&same(D.unchanged_limits,limits),"all14 exact original limits");
ok(same(I.compiler,PI.compiler)&&same(I.compiler,C.compiler)&&same(I.linker,PI.linker)&&same(I.linker,C.linker),"complete original compiler/linker pins");
const globals_checked={cold:globals(Q,"cold"),workflow:globals(F,"workflow")};
for(const name of[...new Set([...Q.matchAll(/\bA\.([A-Za-z_]\w*)/g)].map(m=>m[1]))])ok(new RegExp("\\b"+name+"=").test(pf.api),"actual P.api member "+name);
for(const name of[...new Set([...(Q+"\n"+F).matchAll(/\bP\.([A-Za-z_]\w*)\(/g)].map(m=>m[1]))])ok(!!pf[name]||new RegExp("^class "+name+"[(:]","m").test(P),"actual P global binding "+name);
for(const[src,v,label]of[[Q,I,"I"],[F,W,"W"],[PF,W,"W"]])for(const key of[...new Set([...src.matchAll(new RegExp("\\b"+label+"\\[\\\"([^\\\"]+)\\\"\\]","g"))].map(m=>m[1]))])ok(Object.hasOwn(v,key),"literal consumed input field "+label+"."+key);
for(const[src,label]of[[F,"controller"],[PF,"preflight"]])for(const m of src.matchAll(/\bW\["([A-Za-z_]\w*)"\]\s*==\s*("(?:[^"\\]|\\.)*"|[0-9]+(?:\s*<<\s*[0-9]+)?)(?=\s|[),])/g)){const shift=m[2].match(/^([0-9]+)\s*<<\s*([0-9]+)$/),expected=shift?Number(shift[1])*2**Number(shift[2]):JSON.parse(m[2]);ok(W[m[1]]===expected,"actual fixed W scalar "+label+"."+m[1]);}
inc(PF,['W["profile"] == "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"'],"current profile preflight guard");

const VD=JSON.parse(body(D.fixed_sources.conv_derivation)),FD=JSON.parse(body(FI.derivation)),M=JSON.parse(body(D.fixed_sources.manifest));
ok(same(FD.source82_after,VD.source82_before)&&same(VD.source82_after,VI.source82)&&same(FD.client14,VD.client14)&&same(VD.client14,VI.client14),"complete source82/client14 predecessor and successor");
ok(same(FD.after_runtime,VD.before_runtime)&&same(VD.after_runtime,VI.source_runtime)&&same(W.source_runtime,VI.source_runtime),"entire aggregate identity chain");
function wholeByIdentity(pin,label){const raw=rawByBlob.get(pin.blob_sha);ok(typeof raw==="string"&&same(id(raw),pin3(pin)),"whole reconstructed body "+label);return raw;}
const current4395=wholeByIdentity(FI.source_runtime,"complete parent4395 aggregate");
ok(same(parent.source_reconstruction.final4395,FI.source_runtime),"original executed entry reconstructed exact4395");
function wholeReplace(raw,a,b,label){ok(a!==b&&a.length>0&&raw.split(a).length-1===1,"complete distinct replacement "+label);return raw.replace(a,b);}
const preBefore=body(VD.prerequisite.before),preAfter=body(VD.prerequisite.after),helper=body(VD.added_function.definition);
function forwardConv(raw,isUnit){
 let out=wholeReplace(raw,preBefore,preAfter,"one complete core prerequisite");
 for(const row of VD.changed_functions)out=wholeReplace(out,body(row.transform_before),body(row.after),"whole Conv "+row.name);
 ok(!out.includes(helper),"complete new helper absent");out+=helper;
 return isUnit?rep(out,VD.unit_header_operations,false,"whole unit prefix forward"):out;
}
function inverseConv(raw,isUnit){
 let out=isUnit?rep(raw,VD.unit_header_operations,true,"whole unit prefix inverse"):raw;
 ok(out.endsWith(helper),"complete appended helper suffix");out=out.slice(0,-helper.length);
 for(const row of [...VD.changed_functions].reverse())out=wholeReplace(out,body(row.after),body(row.transform_before),"whole inverse "+row.name);
 return wholeReplace(out,preAfter,preBefore,"whole prerequisite inverse");
}
const current4396=forwardConv(current4395,false);
ok(same(id(current4396),pin3(VI.source_runtime))&&VI.source_runtime.bytes===15389545,"entire15389545B4396 aggregate and three identities");
ok(inverseConv(current4396,false)===current4395,"whole aggregate inverse to4395");
const unitPath="tools/current_runtime/source/units/scan3920v1_19.hepta",manifestPath="tools/current_runtime/source/manifest.json";
const oldUnit=wholeByIdentity(FI.source82[unitPath],"complete4395 unit19"),newUnit=forwardConv(oldUnit,true);
ok(same(id(newUnit),pin3(VI.source82[unitPath]))&&newUnit===wholeByIdentity(VI.source82[unitPath],"independent immutable4396 unit19"),"complete unit19 independently identical");
ok(inverseConv(newUnit,true)===oldUnit,"whole unit19 inverse to4395");
const oldManifest=JSON.parse(wholeByIdentity(FI.source82[manifestPath],"complete old manifest")),derivedManifest=JSON.parse(JSON.stringify(oldManifest));
derivedManifest.name+=VD.manifest_name_suffix;derivedManifest.runtime.sha256=VI.source_runtime.sha256;
for(const key of["functions","blocks","instructions"])derivedManifest.runtime[key]=VD.after_counts[key];
for(const unit of derivedManifest.units)unit.sha256=VI.source82["tools/current_runtime/source/"+unit.path].sha256;
ok(same(derivedManifest,M)&&JSON.stringify(stable(derivedManifest),null,2)+"\n"===body(D.fixed_sources.manifest),"entire manifest exact-value and serialized derivation");
let changed82=0;for(const[name,pin]of Object.entries(VI.source82)){const a=wholeByIdentity(pin,"final82/"+name),b=wholeByIdentity(FI.source82[name],"parent82/"+name);if(a!==b)changed82++;}
for(const[name,pin]of Object.entries(VI.client14))ok(wholeByIdentity(pin,"client14/"+name)===wholeByIdentity(FI.client14[name],"oldclient14/"+name),"whole client unchanged "+name);
ok(Object.keys(VI.source82).length===82&&Object.keys(VI.client14).length===14&&Object.values(VI.client14).reduce((n,p)=>n+p.bytes,0)===344707&&changed82===3,"all82 source and14 client bodies with exactly3 changed sources");
inc(vu.construct,['A.whole_tree(R, fourteen_output / "source82", D["source82_before"])','A.whole_tree(R, fourteen_output / "client14", D["client14"])','after[rel] = A.replace_whole(after[rel], before_core, projected_core,',"after[rel] += helper","inverse == before[rel]"],"actual complete physical source and inverse");
inc(vu.verify_hia,['CFG.apply(old["definitions"][CORE], selected[0])','T.apply(projected, old["definitions"][FIRST], CFG)',"CGJ.arbitrary_prefix","T.prove_literal_zero_prefix","verify_typed_scope","J.verify_history","other nine CFG bodies are not applied to this candidate"],"actual original transform and typed checks");
inc(vu.calculate,['A.check_sources(B, R, fourteen_output / "source82", before)','A.check_sources(B, R, output / "source82", after)'],"actual whole source helper");
inc(au.check_sources,["B.check_sources"],"original full builder SOURCE checker really called");
inc(vu.read_source,["value = calculate(root, F, R, fourteen_binding","raw == R.encode(value) and R.same(R.decode(raw), value)"],"entire pure reader recalculates bytes/value");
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
const aggregate=parseHia(current4396,"aggregate4396");
ok(aggregate.counts.functions===4396&&aggregate.counts.blocks===44831&&aggregate.counts.instructions===208993,"full aggregate count4396/44831/208993");
ok(M.units.length===64&&new Set(M.units.map(u=>u.name)).size===64&&same(M.runtime,{path:"runtime.hepta",sha256:VI.source_runtime.sha256,functions:4396,blocks:44831,instructions:208993}),"final64 manifest and exact aggregate counts");
const units=[],owners=new Map(),exports=new Map(),graph={};let externalCalls=0;
for(const u of M.units){
 const path="tools/current_runtime/source/"+u.path,pin=VI.source82[path],raw=wholeByIdentity(pin,path),parsed=parseHia(raw,u.name),c=parsed.counts;
 ok(pin.sha256===u.sha256&&/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_][A-Za-z0-9_]*\n/.test(raw),"whole unit envelope/manifest identity "+u.name);
 ok(c.source_bytes<=limits.source_bytes&&c.signatures<=limits.functions&&c.blocks<=limits.blocks&&c.instructions<=limits.instructions,"all unchanged source capacities "+u.name);
 let localExternal=0;for(const text of Object.values(parsed.definitions)){
  const targets=[...text.matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(m=>m[1]);
  if(targets.length!==text.split(" = call(").length-1)throw Error(u.name+" call coverage");
  for(const name of targets){if(!Object.hasOwn(parsed.signatures,name))throw Error(u.name+" undeclared call "+name);if(Object.hasOwn(parsed.imports,name))localExternal++;}
 }
 const declared=VD.module_plan.complete_units.find(x=>x.name===u.name);
 ok(!!declared&&same(declared.identity,pin3(pin))&&same(declared.counts,c)&&declared.external_calls===localExternal,"complete original per-unit count and call contract "+u.name);
 externalCalls+=localExternal;
 const exportLine=raw.match(/^exports\(([^)]*)\)\n/m);if(!exportLine)throw Error(u.name+" exports");
 const names=exportLine[1]?exportLine[1].split(",").map(x=>x.trim()):[];
 for(const name of names){if(!parsed.definitions[name]||exports.has(name))throw Error(u.name+" export ownership "+name);exports.set(name,{unit:u.name,abi:parsed.signatures[name]});}
 if(!["rng03","owners"].includes(u.name))for(const [name,text]of Object.entries(parsed.definitions)){if(owners.has(name)||aggregate.definitions[name]!==text)throw Error(u.name+" complete aggregate ownership "+name);owners.set(name,u.name);}
 units.push({name:u.name,path,identity:pin3(pin),counts:c,external_calls:localExternal,parsed});
}
ok(externalCalls===24247&&owners.size===4396&&Object.keys(aggregate.definitions).every(n=>owners.has(n)),"all4396 exact owned bodies and24247 external call sites");
for(const unit of units){const deps=new Set();for(const[name,abi]of Object.entries(unit.parsed.imports)){const target=exports.get(name);if(!target||target.unit===unit.name||!same(abi,target.abi))throw Error(unit.name+" full import ABI "+name);deps.add(target.unit);}graph[unit.name]=[...deps].sort();ok(same(graph[unit.name],VD.module_plan.dependencies[unit.name]),"complete module dependency/ABI "+unit.name);}
const remaining=new Set(Object.keys(graph)),layers=[];while(remaining.size){const layer=[...remaining].filter(n=>graph[n].every(dep=>!remaining.has(dep)));if(!layer.length)throw Error("module DAG cycle");layers.push(layer);for(const name of layer)remaining.delete(name);}
ok(layers.flat().length===64,"all64 module DAG finite");
const unchanged={},changed=[];
for(const u of M.units){const path="tools/current_runtime/source/"+u.path,a=PI.original_source70[path],b=VI.source82[path];
 if(a&&a.bytes===b.bytes&&a.sha256===b.sha256){ok(!!C.products[u.name+".o"],"original exact object descriptor "+u.name);unchanged[u.name]={source_path:path,source:b,object:C.products[u.name+".o"]};}
 else changed.push({name:u.name,path,original_source:a??null,current_source:b});
}
ok(Object.keys(unchanged).length===25&&same(unchanged,I.unchanged_original_objects)&&same(unchanged,CD.original_objects.whole25)&&same(changed,CD.original_objects.remaining39),"independently recomputed whole25 old-object domains and39 remaining units");

const previousAggregate=parseHia(current4395,"whole parent4395"),changedNames=new Set(VD.changed_functions.map(row=>row.name)),newName=VD.added_function.name;
ok(Object.keys(previousAggregate.definitions).length===4395&&changedNames.size===2&&!Object.hasOwn(previousAggregate.definitions,newName),"complete4395 functions plus single helper");
for(const[name,raw]of Object.entries(previousAggregate.definitions)){const actual=aggregate.definitions[name],wanted=changedNames.has(name)?body(VD.changed_functions.find(row=>row.name===name).after):raw;if(actual!==wanted||!same(previousAggregate.signatures[name],aggregate.signatures[name])||raw.split("\n",1)[0]!==actual.split("\n",1)[0])throw Error("complete old function/ABI "+name);}
ok(aggregate.definitions[newName]===helper,"whole new helper definition");
ok(same(graph,parent.source_reconstruction.module_dependencies),"all64 original dependency edges unchanged");
const reconstruction={original96:parent.source_reconstruction.original96,original4395:pin3(FI.source_runtime),final4396:pin3(VI.source_runtime),entire_aggregate_and_unit_inverse:true,source82:VI.source82,client14:VI.client14,unit_facts:units.map(({parsed,...row})=>row),module_dependencies:graph,external_calls:externalCalls,all25_original_object_domains:unchanged,other39_units:changed};
ok(I.build_scope.functions===4396&&I.build_scope.blocks===44831&&I.build_scope.instructions===208993&&I.build_scope.units===64&&I.build_scope.external_calls===24247&&I.build_scope.merged_client14_bytes===344707&&W.build_scope.products_per_build===68&&W.build_scope.tool_processes_per_build===65&&W.build_scope.original_whole_unit_objects===25,"exact4396/64/65/68/25/24247 domains");
inc(qf.verify_cold,["B[\"limits\"], C[\"limits\"]","len(B[\"limits\"]) == 14","len(B[\"processes\"]) == 65","stdout_EOF","stderr_EOF","not p.get(\"timed_out\")","elf_header(A, image","C[\"products\"][name + \".o\"]","struct.pack(\"<3Q\", 64, 4, 0)","h[9] == 24","C[\"limits\"][\"stack_path_bytes\"]","source_report[\"external_call_sites\"]","len(products) == 68"],"actual complete ELF/build reader");
inc(qf.compare_builds,["== 25","== 68","== 64","== 24247","custody.read(Path(a[\"path\"]), a) == custody.read(Path(b[\"path\"]), b)"],"complete cross-build products");
ok(qf.elf_header===pf.elf_header,"original ELF helper bound locally whole");
inc(pf.recovery_terminals,["output / \"recovery\"","output / \"recovery/recovered\"","command, 900","RI[\"retained_restore_timeout_seconds\"]"],"original retained topology and caps");

const phaseCaps=[2040,600,600,600,600,600,600,600,600,600,600,600,330,330];
inc(qf.commands,['("retained", retained, 2040)','("main-recovery", recovered, 600)','("source", source + ["--mode", "run"], 600)','("source-read", source + ["--mode", "read"], 600)','("client", client + ["--mode", "run"], 600)','("client-read", client + ["--mode", "read"], 600)','("adamw", adamw + ["--mode", "run"], 600)','("adamw-read", adamw + ["--mode", "read"], 600)','("fourteen", forward + ["--mode", "run"], 600)','("fourteen-read", forward + ["--mode", "read"], 600)','("conv", conv + ["--mode", "run"], 600)','("conv-read", conv + ["--mode", "read"], 600)','compiler, linker, output / label), 330)','P.builder_argv(interpreter, output / "conv/source82"','conv = next_source(CONV_PROGRAM, CONV_INPUT, ("client", "adamw", "fourteen"), "conv")'],"all14 actual phases and original per-phase caps");
const reducedCommands=qf.commands.replace('    conv = next_source(CONV_PROGRAM, CONV_INPUT, ("client", "adamw", "fourteen"), "conv")\n',"").replace('            ("fourteen-read", forward + ["--mode", "read"], 600),\n            ("conv", conv + ["--mode", "run"], 600),\n            ("conv-read", conv + ["--mode", "read"], 600)] + [','            ("fourteen-read", forward + ["--mode", "read"], 600)] + [').replace('output / "conv/source82"','output / "fourteen/source82"');
ok(reducedCommands===oldQf.commands,"entire original commands unchanged except two new600 phases and final source root");
inc(qf.run,["(output / \"recovery\").mkdir()","P.run_process(P.api(), custody, S, argv,","receipt[\"value\"][\"exit_code\"] == 0","receipt[\"value\"][\"stderr_bytes\"] == 0","P.put_report(output / \"REPORT.json\", value)","return read_complete(bound, output)","P.put_report(output / \"FAILURE.json\", failure)","raise"],"real supervision and primary failure retention");
inc(qf.read_complete,["result = calculate(bound, output)","raw == P.encode(result) and P.same(P.decode(raw), result)"],"whole independent report bytes recomputed");
inc(qf.output_tree,["64 << 20","1 << 30","P.inventory(output)","REPORT.json","FAILURE.json"],"original bounded complete output tree");
inc(qf.calculate,["output / \"conv/source82\"","functions=4396, blocks=44831, instructions=208993, units=64","actual_external_relocations_per_build=24247","complete_merged_client14=True, complete_SOURCE_chain=True","linked_HIA_image_executed=False","numerical_qualification=False"],"complete actual report shape");
inc(ff.run_workflow,["for phase in (\"run\", \"read\"):","P.run_process(P.api(), custody, S, child_command(state, phase)","W[\"phase_seconds\"][phase]","complete_result(state, phase)","P.same(reports[0], reports[1])"],"independent stopped run/read");
inc(ff.supervise_workflow,["O.execute(argv, directory, 11162","P.stopped(P.api(), custody, O, directory, argv, 11162","returned[\"exit_code\"] == 0","value[\"status\"] == STATUS"],"original real-context outer supervision");
inc(sf.execute,["env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","start_new_session=True"],"original exactBASE3 child");
inc(of.execute,["env=source_parent_environment()","start_new_session=True","mirror_stdout=False"],"unchanged real-context parent");
inc(ff.setup,["context = {key: os.environ[key] for key in FIELDS}","GITHUB_REPOSITORY","GITHUB_JOB","RUNNER_OS","current-job.json",".git/HEAD","11162","227","189","2 << 20"],"strict actual job entry");
for(const k of W.actual_context.fields)ok(F.includes('"'+k+'"')&&PF.includes('"'+k+'"'),"actual field in both entries "+k);
ok(W.actual_context.fields.length===11&&W.actual_context.inner_environment.PATH==="os.defpath","all eleven real fields and separate child environment");
inc(ff.seal_common_report,["gzip.compress(raw, compresslevel=9, mtime=0)","gzip.decompress(actual) == raw","original_file_retained=True"],"whole report lossless inverse");
inc(ff.emit_workflow,["P.stopped(P.api(), custody, O","retain_failed_tool(state)","stop_error","E.emit_complete_or_index","modes.get(role) == \"complete\"","W[\"required_success_whole_roles\"]","raise stop_error"],"complete evidence and failed stop cannot pass");
inc(ff.retain_failed_tool,["last_failed_original_process","item[\"name\"] + \".stderr\"","item[\"name\"] + \".o\"","P.put(target, body)"],"complete failing compiler streams");

ok(W.emission_roles.length===508&&W.role_count===508&&new Set(W.emission_roles.map(r=>r.role)).size===508&&new Set(W.emission_roles.map(r=>r.path)).size===508,"all508 unique roles and paths");
const oldRoles=new Set(oldW.emission_roles.map(r=>r.role));
ok(same(W.emission_roles.filter(r=>oldRoles.has(r.role)),oldW.emission_roles)&&same(W.emission_roles.filter(r=>!oldRoles.has(r.role)),D.console.added_roles)&&D.console.added_roles.length===9,"all499 ordered old roles and9 added");
const oldPriorities=new Set(oldW.priority_roles);
ok(same(W.priority_roles.filter(r=>oldPriorities.has(r)),oldW.priority_roles)&&W.priority_roles.length===181&&same(W.priority_roles.filter(r=>!oldPriorities.has(r)),D.console.added_priorities)&&W.priority_roles.every(r=>W.emission_roles.some(x=>x.role===r)),"all177 ordered priorities plus4 new");
ok(W.required_success_whole_roles.length===23&&oldW.required_success_whole_roles.length===21&&oldW.required_success_whole_roles.every(r=>W.required_success_whole_roles.includes(r))&&W.required_success_whole_roles.every(r=>W.priority_roles.includes(r)),"all21 old plus2 new required whole stopped receipts");
ok(same(D.console.required_whole_roles,W.required_success_whole_roles)&&same(D.console.complete_rosters_bound_by_workflow_input,E.workflow_input),"whole console contract");
ok(W.console_bytes===2097152&&EM.includes("LIMIT=2*1024*1024")&&EM.includes('ROLE_PRIORITY.get(row["role"]'),"original single2MiB emission limit");
ok(same(W.post_capture,D.console.post_capture)&&W.post_capture.no_index_only_as_complete_body===true&&typeof body(W.post_capture.gzip_decoder)==="string"&&typeof body(W.post_capture.console_decoder)==="string","whole fixed gzip and console decoders");
const steps=Y.slice(Y.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean),mins=[...Y.matchAll(/timeout-minutes: (\d+)/g)].map(m=>Number(m[1]));
ok(steps.length===7&&same(mins,[227,10,10,1,5,189,5,5]),"exact job and seven step clocks");
ok(mins.slice(1).reduce((n,x)=>n+x,0)===225&&W.budget.total_step_minutes===225&&W.job_minutes===227,"225 allocated minutes within227 job");
ok(same(W.phase_seconds,{run:10262,read:600})&&W.controller_seconds===11162&&W.budget.run_phase_cap_sum_seconds===9300,"explicit enclosing clocks");
ok(phaseCaps.length===14&&phaseCaps.reduce((n,x)=>n+x,0)===9300&&9300+962===10262&&10262+600+300===11162,"original inner caps and explicit worker/controller allowances");
ok(W.budget.explicit_supervisor_wait_seconds_all_phases_conservative===14*31&&W.budget.remaining_run_validation_io_margin_after_explicit_waits_seconds===962-14*31&&962-14*31===528,"434 explicit waiting allowance and same528 unmeasured IO allowance");
ok(W.budget.outer_shell_timeout_seconds===11252&&W.budget.outer_shell_kill_after_seconds===30&&11252===11162+90&&11252+30<=189*60&&189*60-(11252+30)===58,"shell11252 plus30 and58 round-up within189");
ok(W.budget.execution_step_margin_seconds===189*60-11162&&W.budget.execution_step_margin_seconds===178,"explicit178 step allowance");
ok(W.phase_seconds.run-oldW.phase_seconds.run===1262&&W.controller_seconds-oldW.controller_seconds===1262&&W.budget.outer_shell_timeout_seconds-oldW.budget.outer_shell_timeout_seconds===1262&&1262===2*600+2*31,"only two new600 phases and two31 waiting allowances extend clocks");
ok(W.budget.actual_duration_pending===true&&W.budget.actual_runtime_pending===true&&same(D.budget,W.budget)&&same(CD.budget,W.budget),"whole budget equality and no observed timing claim");
const current=steps[0].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim()),expected=[...new Set(W.files.map(p=>p.path).concat([E.workflow_input.path,E.yaml.path]))].sort();
ok(current.length===429&&same(current,expected)&&same(current,D.runtime.current_checkout429),"entire429 current checkout");
const filters=Y.match(/    paths:\n([\s\S]*?)  workflow_dispatch:/)[1].trimEnd().split("\n").map(x=>x.trim().slice(3,-1));
ok(same(filters,current),"exact all-runtime push path filter");
const retained=steps[1].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim());
ok(retained.length===68&&same([...retained].sort(),W.retained_files.map(p=>p.path).sort()),"all68 retained checkout");
const oldY=body(D.original.yaml),oldSteps=oldY.slice(oldY.indexOf("      - name: ")).split(/(?=^      - name: )/m).filter(Boolean);
ok(steps[1]===oldSteps[1].replaceAll(".main4395-source-cold-retained",".main4396-source-cold-retained"),"whole retained step only changes local independent root");
const inline=Y.split("<<'MAIN4396_PREFLIGHT'\n")[1].split("          MAIN4396_PREFLIGHT\n")[0].split("\n").slice(0,-1).map(l=>l.slice(10)).join("\n")+"\n";
ok(inline===PF,"entire inline preflight equals exact fixed file");
ok(Y.split(W.programs.workflow.path+" --mode supervise").length===2&&Y.split(W.programs.workflow.path+" --mode emit").length===2&&Y.split(E.workflow_input.sha256).length-1===3,"actual modes and all3 full W SHA bindings");
inc(Y,["timeout --signal=TERM --kill-after=30s 11252s","timeout --signal=TERM --kill-after=30s 270s","contents: read","cancel-in-progress: false","runs-on: ubuntu-24.04","/usr/bin/python3.12 -I -S -B","include-hidden-files: true","compression-level: 0"],"real YAML contract");
ok(!Y.includes("continue-on-error")&&!Y.includes("skip ci")&&!Y.includes("secrets."),"no bypassed gates or secret expansion");
ok(same(W.qualification,{actual_CPython:false,actual_cold_build:false,linked_HIA_image_executed:false,numerical_qualification:false,Torch_executed:false,public_client_merge_complete:true,default_profile_promoted:false,historical_qualification_transferred:false}),"SOURCE-only merge and no historical execution transfer");
return{schema:"heptatorch.main4396-two-cold.complete-hosted-review.v1",status:"PASS_COMPLETE_STATIC_REPLAY_ONLY",derivation:FIXED_D,execution:E,checks:checks.length,complete_checks:checks,complete_parent_review:{entry:D.original.review_entry,finding:D.original.complete_review,serialized_identity:id(parentSerialized),checks:parent.checks,whole_inputs:parent.whole_inputs,whole_input_bytes:parent.whole_input_bytes,complete_replay_and_byte_equality:true},total_assertions_including_original_entry:checks.length+parent.checks,whole_inputs:records.length,whole_input_bytes:records.reduce((n,p)=>n+p.bytes,0),complete_whole_inputs:records,runtime:{workflow:427,python:70,bytes:74174239,cold:413,cold_python:58,cold_bytes:73743143,final_source:397,retained:68,checkout:429},build_scope:W.build_scope,budget:W.budget,global_call_bindings:globals_checked,source_reconstruction:reconstruction,qualification:W.qualification,scope:"The exact original4395 static entry is rerun and its entire finding is byte-identical. All current427 inputs and68 retained inputs are read whole. Original96 logical bodies and final82 sources/14 clients are reconstructed;4396 aggregate/unit are reversed completely. Historical physical JSON integers remain original raw bytes. This performs no CPython/HIA or Actions execution, adds no numerical/protocol/memory population, and transfers no prior acceptance. Physical compiler/linker, relocation, stopping and timing acceptance remain pending actual execution."};
}
