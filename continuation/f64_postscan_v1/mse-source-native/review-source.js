
function parseMseUnit(raw) {
 const name=/[A-Za-z_][A-Za-z0-9_]*/;
 const h=/^hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z0-9_]*)\n/.exec(raw);if(!h)throw Error("unit header");
 let at=h[0].length; const e=/^exports\(([^\n]*)\)\n/.exec(raw.slice(at));if(!e)throw Error("unit exports");at+=e[0].length;
 const out={header:h[1],exports:e[1].split(","),definitions:{},signatures:{},imports:{},calls:{},blocks:(raw.match(/^block /gm)||[]).length,instructions:(raw.match(/ = /g)||[]).length};
 if(new Set(out.exports).size!==out.exports.length)throw Error("duplicate exports");
 while(at<raw.length) {
  const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z0-9_]*\))\n/.exec(raw.slice(at));
  if(!m||out.signatures[m[1]])throw Error("function envelope "+at);
  const parameters=m[2]?m[2].split(",").map(x=>{const q=/^[A-Za-z_][A-Za-z0-9_]*:([A-Za-z_][A-Za-z0-9_]*)$/.exec(x);if(!q)throw Error("typed parameter");return q[1];}):[];
  const results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
  if(new Set(effects).size!==effects.length||parameters.length>16||results.length>3)throw Error("signature limits");
  const sig={parameters,results,effects:effects.sort()};out.signatures[m[1]]=sig;
  if(m[5]==="external()"){out.imports[m[1]]=sig;at+=m[0].length;continue;}
  const end=raw.indexOf("\nend\n",at+m[0].length);if(end<0)throw Error("unterminated body");
  const body=raw.slice(at,end+5),calls=[...body.matchAll(/ = call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}/g)].map(z=>z[1]);
  if(calls.length!==(body.match(/ = call\(/g)||[]).length)throw Error("whole call count");
  const blocks=(body.match(/^block /gm)||[]).length;if(blocks<1||blocks>256)throw Error("function block limit");
  out.definitions[m[1]]=body;out.calls[m[1]]=calls;at=end+5;
 }
 if(out.exports.some(n=>!out.definitions[n]))throw Error("missing exported body");
 for(const [f,calls]of Object.entries(out.calls))if(calls.some(n=>!out.signatures[n]))throw Error("undeclared call "+f);
 return out;
}

function createMseSourceConsumerReview(U) {
 "use strict";
 const pair=p=>({bytes:p.bytes,sha256:p.sha256}), pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const sorted=v=>Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
 const sameValue=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
 const encode=v=>JSON.stringify(v,null,2)+"\n";
 const pyLiteral=s=>{let out="",quoted=false,escaped=false;for(let i=0;i<s.length;){const c=s[i];if(quoted){out+=c;i++;if(escaped)escaped=false;else if(c==="\\")escaped=true;else if(c==='"')quoted=false;continue;}if(c==='"'){quoted=true;out+=c;i++;continue;}const m=/^[A-Za-z_][A-Za-z0-9_]*/.exec(s.slice(i));if(m){const w=m[0];if(!["True","False","None"].includes(w))throw Error("unexpected Python literal token "+w);out+=({True:"true",False:"false",None:"null"})[w];i+=w.length;}else{out+=c;i++;}}if(quoted)throw Error("unterminated Python literal");return JSON.parse(out);};
 function constant(raw,name){const lines=raw.split("\n").filter(s=>s.startsWith(name+" = "));if(lines.length!==1)throw Error("one complete constant "+name);return pyLiteral(lines[0].slice(name.length+3));}
 function fn(raw,name){const at=raw.indexOf("\ndef "+name+"(");if(at<0)throw Error("missing top-level Python function "+name);const end=raw.indexOf("\ndef ",at+1);const main=raw.indexOf('\nif __name__',at+1);return raw.slice(at+1,Math.min(end<0?raw.length:end,main<0?raw.length:main));}
 function args(raw,name){const m=/^def [A-Za-z_][A-Za-z0-9_]*\(([\s\S]*?)\):/.exec(fn(raw,name));if(!m)throw Error("plain complete Python signature "+name);return m[1].replace(/\s+/g,"").split(",").filter(Boolean);}
 function sig(body){const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([A-Za-z_][A-Za-z0-9_]*\)\n/.exec(body);if(!m)throw Error("full HIA signature");return{name:m[1],ABI:{parameters:m[2]?m[2].split(",").map(p=>p.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4]?m[4].split(",").sort():[]}};}
 const normABI=a=>({parameters:a.parameters,results:a.results,effects:[...a.effects].sort()});
 async function review(phase,inputRaw,read){
  const I=JSON.parse(inputRaw),reads=[],cache=new Map(),checks=[];let assertions=0;
  function need(ok,label,save=false){assertions++;if(!ok)throw Error("SOURCE assertion "+assertions+": "+label);if(save)checks.push(label);}
  async function take(p,label){need(p&&typeof p.blob_sha==="string"&&typeof p.bytes==="number"&&typeof p.sha256==="string","complete input pin "+label);let raw=cache.get(p.blob_sha);if(raw===undefined){raw=await read(p,label);need(typeof raw==="string","complete original text callback "+label);need(sameValue(U.identity(raw),pin(p)),"whole callback identity "+label);cache.set(p.blob_sha,raw);reads.push({ordinal:reads.length,label,expected:p,actual:U.identity(raw)});}else need(sameValue(U.identity(raw),pin(p)),"reused complete immutable body "+label);return raw;}
  async function parts(p,label,oldStyle=false){const m=JSON.parse(await take(p,label+"/manifest")),rows=oldStyle?m.parts:m.complete_ordered_parts;need(Array.isArray(rows)&&rows.length>0,"complete ordered physical parts "+label);need(oldStyle?m.logical_whole_GET_permitted===false&&m.whole_blob_created===false:m.logical_aggregate_GET_permitted===false&&m.logical_aggregate_blob_created===false,"no logical aggregate GET "+label);let at=0,raw="";for(let i=0;i<rows.length;i++){const r=rows[i],s=await take(r,label+"/part/"+i);need((oldStyle?r.index:r.ordinal)===i&&r.start===at&&r.bytes===s.length&&s.length<=675000&&(oldStyle?r.end:r.end_exclusive)===at+s.length,"ordered whole ASCII part "+label+"/"+i);raw+=s;at+=s.length;}need(sameValue(U.identity(raw),pin(m.whole)),"complete joined bytes "+label,true);return{raw,value:JSON.parse(raw),manifest:m};}
  function edits(before,after,list,label){let value=before;const stages=[];for(let i=0;i<list.length;i++){const e=list[i];need(Number.isInteger(e.offset)&&e.offset>=0&&value.slice(e.offset,e.offset+e.before.length)===e.before,"forward literal coordinate "+label+"/"+i);const prior=U.identity(value);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);stages.push({ordinal:i,offset:e.offset,before:U.identity(e.before),after:U.identity(e.after),complete_before:prior,complete_after:U.identity(value)});}need(value===after,"whole forward "+label);for(const e of [...list].reverse()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"inverse literal coordinate "+label);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}need(value===before,"whole inverse "+label,true);return stages;}
  need(I.schema==="heptatorch.f64-mse.source-native-review-input.v1"&&["interfaces","plan"].includes(phase),"fixed finite SOURCE scope",true);
  const C=JSON.parse(await take(I.source_contract,"new-source-contract")),N=JSON.parse(await take(I.native_contract,"new-native-contract"));
  need(C.native_execution_enabled===false&&C.native_image===null&&N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.native_qualification===null&&N.actual_native_image===null,"all image qualifications remain independently pending",true);
  need(C.complete_counts.core_functions===3991&&C.complete_counts.native_definitions===4019&&C.complete_counts.global_exports===4002&&C.complete_counts.all_calls===44969&&C.complete_counts.external_calls===32313,"exact current main population",true);
  need(C.qualification_only_counts.native_definitions===4020&&C.qualification_only_counts.global_exports===4003&&C.qualification_only_counts.all_calls===44977&&C.qualification_only_counts.external_calls===32320,"exact distinct Owner/probe population",true);
  const R={schema:"heptatorch.f64-mse.hosted-finite-source-review.v1",phase,status:"PASS_HOSTED_SOURCE_ONLY",actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,qualification_granted:false,source_contract:I.source_contract,native_contract:I.native_contract};
  if(phase==="interfaces"){
   const production=JSON.parse(await take(I.production_roster,"production-roster"));
   need(production.production_count===32&&production.complete_production.length===32&&production.all_paths_new===true&&production.production_parent===I.production_parent,"all32 new production paths at fixed source parent",true);
   const byPath=new Map();for(const p of production.complete_production){need(p.before===null&&!byPath.has(p.path),"new path and unique name "+p.path);byPath.set(p.path,{pin:p,raw:await take(p,"production/"+p.path)});}
   const before=await parts(production.complete_beforeimage_evidence,"complete-beforeimages",true),B=before.value;
   need(B.ref===I.production_parent&&B.whole_directory_responses.length===4&&B.whole_directory_responses.every(r=>r.status==="fulfilled"),"four complete original directory responses at fixed ref",true);
   const dirs=B.whole_directory_responses.map(r=>r.value);
   const sourceEntries=JSON.parse(dirs[0].response.structuredContent.content),wfEntries=JSON.parse(dirs[3].response.structuredContent.content);
   need(eq(sourceEntries.map(x=>x.name),["source-candidate-interface.json","source-evidence-manifest.json","units"])&&wfEntries.length===477,"complete old direct tree populations",true);
   need(dirs[1].response.isError===true&&dirs[2].response.isError===true&&JSON.stringify(dirs[1]).includes("404")&&JSON.stringify(dirs[2]).includes("404"),"both new production namespaces have preserved complete404",true);
   need(!wfEntries.some(x=>x.path===I.workflow.path),"new workflow absent in whole477-entry directory",true);
   for(const p of production.complete_production){if(p.path.startsWith(dirs[0].path+"/"))need(!sourceEntries.some(x=>p.path===x.path||p.path.startsWith(x.path+"/")),"new SOURCE path absent "+p.path);else if(p.path.startsWith(".github/"))need(p.path===I.workflow.path,"one new workflow path");else need(p.path.startsWith(dirs[1].path+"/")||p.path.startsWith(dirs[2].path+"/"),"new path belongs to exact404 namespace");}
   const ledger=await parts(I.derivation_manifest,"complete-derivation");
   need(ledger.value.complete_rows.length===18&&ledger.value.old_production_paths_modified===false&&ledger.value.actual_CPython===false&&ledger.value.actual_native===false,"full18-file derivation scope",true);
   const inverses=[];
   for(const row of ledger.value.complete_rows){
    const p=row.path||row.after.path,oldPin=row.derived_from||row.source;
    const old=await take(oldPin,"derivation-parent/"+p),after=byPath.get(p);
    need(after&&row.production_before===null&&old===row.complete_before&&after.raw===row.complete_after,"whole immutable before/after bodies "+p);
    need(sameValue(pin(row.after),pin(after.pin)),"derivation actual after pin "+p);
    const stages=edits(old,after.raw,row.edits,p);
    inverses.push({path:p,parent:oldPin,after:after.pin,exact_edits:stages,whole_forward:true,whole_inverse:true});
   }
   const K=byPath.get(I.source_checker.path).raw,L=byPath.get(C.lineage.path).raw,LC=byPath.get(C.lineage_controls.path).raw,TC=byPath.get(C.typed_calls.path).raw;
   const pub=byPath.get(I.consumer_checker.path).raw,workflow=byPath.get(I.workflow.path).raw;
   need(sameValue(constant(K,"CONTRACT"),pair(I.source_contract))&&sameValue(constant(K,"SOURCE"),C.source),"complete Python SOURCE constants bind final contract/source",true);
   need(encode(sorted(C))===byPath.get(I.source_contract.path).raw,"exact Python sorted pretty+LF SOURCE contract encoding",true);
   for(const[k,v]of Object.entries({COMPONENT:C.authored_component,CANDIDATE:C.complete_candidate_functions,PARENT_CONTRACT:C.immediate_parent_contract,PARENT_CHECKER:C.immediate_parent_checker,PARENT_INTERFACE:C.parent3963_binding.parent_interface,PARENT_SOURCE:C.parent3963_binding.parent_source,PARENT_UNITS:JSON.parse(await take(C.immediate_parent_contract,"immutable-parent-contract")).complete_units}))need(sameValue(constant(L,k),v),"complete lineage literal binding "+k,true);
   const component=JSON.parse(await take(C.authored_component,"authored-whole-component")),candidate=await take(C.complete_candidate_functions,"complete34-HIA-bodies");
   const expected=[];
   for(const r of component.replacements){need(sameValue(U.identity(r.complete_before),r.before_identity)&&sameValue(U.identity(r.complete_after),r.after_identity),"component whole bodies "+r.name);const st=edits(r.complete_before,r.complete_after,r.edits,r.name);need(sameValue(sig(r.complete_before).ABI,sig(r.complete_after).ABI)&&sameValue(sig(r.complete_after).ABI,normABI(r.ABI)),"replacement canonical complete ABI "+r.name);expected.push({name:r.name,before:U.identity(r.complete_before),after:U.identity(r.complete_after),ABI:r.ABI,normalized_ABI:sig(r.complete_after).ABI,complete_edits:st,exact_edits:st.length,whole_forward:true,whole_inverse:true});}
   for(const r of component.additions){need(sameValue(U.identity(r.complete_body),r.identity)&&sameValue(sig(r.complete_body).ABI,normABI(r.ABI)),"complete added body/ABI "+r.name);expected.push({name:r.name,before:null,after:U.identity(r.complete_body),ABI:r.ABI,normalized_ABI:sig(r.complete_body).ABI,exact_edits:0,complete_edits:[],whole_forward:true,whole_inverse:true,placement:r.placement});}
   need(sameValue(expected,constant(L,"EXPECTED_FUNCTIONS"))&&expected.length===34&&expected.reduce((a,r)=>a+r.exact_edits,0)===8,"all34 generated Python literal proofs match complete actual8 edits",true);
   const moveMetadata={...component.moves[0]};delete moveMetadata.complete_body;
   need(sameValue(constant(L,"EXPECTED_MOVE"),moveMetadata)&&sameValue(U.identity(component.moves[0].complete_body),component.moves[0].identity),"unchanged full pullback move literal",true);
   const desiredHeader="hia-asm.v1 hepta.hia.program.v8 mse_f64_mean_queue_bridge_candidate_v1\n";
   const completeCandidate=desiredHeader+component.additions.slice(0,23).map(r=>r.complete_body).join("")+component.replacements.map(r=>r.complete_after).join("")+component.additions.slice(23).map(r=>r.complete_body).join("");
   need(candidate===completeCandidate,"entire physical34-body ordering",true);
   const signatures={
    source:{raw:K,values:{validate_contract:["C"],read_source_interface:["C","bind"],reconstruct_current_aggregate:["C","plan","builder","bind"],report_dependencies:["C","bind"],validate_complete_source_report:["value","C","bind"],compare_complete_source_reports:["left","right","C","bind"],read_saved_parts:["manifest","expected","count","logical_path","bind"],run:["output"]}},
    lineage:{raw:L,values:{load_parent:["binding","bind","source_module"],complete_inverse:["binding","parent_context","component_raw","candidate_raw","current_raw","current_plan_raw","current_units"],execute_parent:["binding","parent_context","inverse","output","bind","relative","attempt"],validate_three_layer_source_report:["value","binding","original","parent"],compare_complete_source_reports:["left","right","binding","original","parent"]}},
    controls:{raw:LC,values:{run:["layer","builder","component_raw","candidate_raw","parent_checker_raw"]}}};
   const nativeRoot=I.native_contract.path.slice(0,-"contract.json".length);
   const nr=n=>byPath.get(nativeRoot+n).raw;
   signatures.prepare={raw:nr("prepare.py"),values:{prepare:["spec","output","inputs"]}};
   signatures.build={raw:nr("build.py"),values:{source_admission:["spec","source","inputs"],inspect_build:["B","inspector","elf","spec","source","directory","inputs"]}};
   for(const[scope,x]of Object.entries(signatures))for(const[n,a]of Object.entries(x.values))need(eq(args(x.raw,n),a),"actual complete Python function signature "+scope+"."+n,true);
   need(TC.includes("need(len(done) == 4019")&&TC.includes("all3991+18+10 complete scoped functions"),"typed-call scope includes every current core and private support function",true);
   need(fn(K,"run").includes("L.complete_inverse(")&&fn(K,"run").indexOf("L.complete_inverse(")<fn(K,"run").indexOf("L.execute_parent("),"whole current inverse occurs before original parent execution",true);
   const xp=fn(L,"execute_parent");
   need(xp.includes("returned = original.run(directory)")&&xp.includes('need(returned is None and canonical,')&&xp.indexOf('attempt["complete_report"] = report')<xp.indexOf("original.validate_two_layer_source_report")&&xp.includes('attempt["original_exception"]')&&xp.includes('attempt["report_capture_secondary"]'),"original None return, full saved report before comparison and separate errors",true);
   need(xp.includes('for name, row in report["complete_inputs"].items():')&&xp.includes('row["physical"]')&&xp.includes("FIELDS"),"all original ancestor input identities and physical fields propagated",true);
   need(fn(L,"compare_complete_source_reports").includes('"original3963-report"')&&fn(L,"compare_complete_source_reports").includes('"original3960-report"')&&fn(L,"compare_input_maps").includes('set(a["physical"]) == set(b["physical"]) == set(FIELDS)'),"three complete report layers retain whole inputs across executions",true);
   need(!K.includes('C["aggregate_parts"]')&&!K.includes('C["aggregate_storage_manifest"]')&&!L.includes("subprocess"),"new source chain has no obsolete aggregate fallback or native subprocess",true);
   for(const[n,p]of Object.entries(N.local_inputs)){const path=nativeRoot+n;need(byPath.has(path)&&sameValue(pin(byPath.get(path).pin),pin(p)),"native contract complete local input "+n);}
   need(sameValue(N.source_contract,I.source_contract)&&sameValue(N.source_checker,I.source_checker)&&sameValue(N.candidate_source,C.source)&&sameValue(N.packing_strategy,C.packing_strategy),"native/source complete exact binding",true);
   need(N.strict_external_call_limit===32768&&sameValue(N.packing_limits,{functions:256,blocks:2560,instructions:8192})&&N.regression_population.cold_build_processes===130&&N.regression_population.additional_joint_preparation_processes===2&&N.regression_population.native_cases_per_cold_image===55&&N.regression_population.owned_entry_processes===17&&N.regression_population.complete_cross_execution_comparisons===82,"original actual cold/Owner/numerical populations and unchanged limits",true);
   need(fn(nr("build.py"),"source_admission").includes('q.get("schema") == "heptatorch.f64-mse.actual-source-qualification.v1"')&&fn(nr("build.py"),"source_admission").includes("source_checker.compare_complete_source_reports(")&&fn(nr("build.py"),"source_admission").includes('"complete_parent3963_source"')&&!fn(nr("build.py"),"source_admission").includes("complete_parent3991_source"),"own-image qualification rechecks complete all-layer source reports",true);
   for(const n of ["prepare.py","build.py","run.py","owned_entry.py","observer.py","native_gate.py","state_copy_reference.py","state_copy_join.py","elf.py"])need(nr(n).includes(N.local_inputs["common.py"].sha256),"complete common pin "+n);
   need(pub.includes('ast.parse(raw,filename=name)')&&pub.includes('compile(tree,name,"exec"')&&pub.includes('checker.report_dependencies(source,bind)')&&pub.includes("signature(parsed[scope],name,args)"),"future actual CPython consumer compile/AST/API checks are wired",true);
   const runMatch=/^        run: \|\n([\s\S]*?)(?=^      - name:)/m.exec(workflow);need(runMatch!==null,"one complete workflow run scalar");const run=runMatch[1].split("\n").map(l=>l.startsWith("          ")?l.slice(10):l).join("\n");
   need((workflow.match(/^      - name:/gm)||[]).length===3&&(workflow.match(/^        run: \|/gm)||[]).length===1&&run.length<=21000,"three-step workflow and complete run-scalar cap",true);
   need(workflow.includes("            /continuation/\n")&&workflow.includes("            /reports/\n")&&workflow.includes("ref: ${{ github.sha }}")&&workflow.includes("persist-credentials: false")&&workflow.includes("if: always()"),"current checkout includes all new physical ancestry and always preserves outputs",true);
   for(const p of [I.source_contract,I.source_checker,I.native_contract,I.consumer_checker])need(run.includes(p.sha256+"  "+p.path),"workflow whole current pin "+p.path);
   need((run.match(/python3\.12 -I -S -B /g)||[]).length===2&&!run.includes("native_gate.py"),"SOURCE-only actual CPython entries, no native dispatch",true);
   R.complete_file_inverses=inverses;R.complete_component_functions=expected;R.workflow={path:I.workflow.path,steps:3,run_scalars:[{bytes:run.length,identity:U.identity(run)}],actual_executed:false};R.beforeimage=before.manifest.whole;
  } else {
   const SI=JSON.parse(await take(C.source_interface,"Root-source-interface")),P=(await parts(C.complete_plan_manifest,"new-seven-part-plan")).value,PC=JSON.parse(await take(C.immediate_parent_contract,"complete-parent-contract")),OP=(await parts(PC.complete_plan_manifest,"parent-seven-part-plan")).value;
   need(SI.source_only===true&&SI.qualification_granted===false&&SI.actual_CPython===false&&SI.actual_native===false,"Root whole64 evidence is SOURCE only",true);
   const parentRows=new Map(PC.complete_units.map(p=>[p.name,p])),units=[],bodies={},homes={},providers={},unitRows=[];
   let allCalls=0,externalCalls=0,nativeDefs=0;
   for(let i=0;i<C.complete_units.length;i++){
    const p=C.complete_units[i],raw=await take(p,"current-unit/"+p.name),v=parseMseUnit(raw),targets=Object.values(v.calls).flat(),ext=targets.filter(n=>n in v.imports).length;
    need(Object.keys(v.definitions).length<=256&&Object.keys(v.signatures).length<=256&&v.blocks<=2560&&v.instructions<=8192&&raw.length<=1048576,"complete current unit actual hard limits "+p.name);
    for(const n of v.exports){need(!(n in providers),"unique provider "+n);providers[n]={unit:p.name,ABI:v.signatures[n]};}
    if(!["rng03","owners"].includes(p.name))for(const[n,b]of Object.entries(v.definitions)){need(!(n in bodies),"unique complete core definition "+n);bodies[n]=b;homes[n]=p.name;}
    const metric={name:p.name,pin:U.identity(raw),definitions:Object.keys(v.definitions).length,signatures:Object.keys(v.signatures).length,blocks:v.blocks,instructions:v.instructions,all_calls:targets.length,external_calls:ext};
    const row={name:p.name,source:p,definition_order:Object.keys(v.definitions),exports:v.exports,imports:Object.entries(v.imports).map(([name,ABI])=>({name,ABI})),metrics:metric};
    need(sameValue(row,P.unit_roster[i]),"every complete current unit field agrees with generated plan "+p.name,true);
    units.push({pin:p,raw,parsed:v});unitRows.push(row);allCalls+=targets.length;externalCalls+=ext;nativeDefs+=Object.keys(v.definitions).length;
   }
   need(allCalls===44969&&externalCalls===32313&&externalCalls<32768&&nativeDefs===4019&&Object.keys(providers).length===4002&&Object.keys(bodies).length===3991,"whole64 actual current populations",true);
   const unitIndex=new Map(C.complete_units.map((p,i)=>[p.name,i]));
   for(const u of units)for(const[n,a]of Object.entries(u.parsed.imports)){need(providers[n]&&sameValue(providers[n].ABI,a)&&unitIndex.get(providers[n].unit)<unitIndex.get(u.pin.name),"actual earlier provider and full ABI "+u.pin.name+"/"+n);}
   const order=SI.aggregate_storage.complete_definition_order,header=SI.aggregate_storage.complete_header;
   need(order.length===3991&&new Set(order).size===3991&&order.every(n=>n in bodies),"whole3991 source order and full body population",true);
   const aggregate=header+order.map(n=>bodies[n]).join("");
   need(sameValue(U.identity(aggregate),C.complete_source_identity),"complete current aggregate bytes reconstructed from all64 physical units",true);
   const done=new Set(),active=new Set(),topo=[],rng=new Set(units[0].parsed.exports);
   const callsFor=n=>[...bodies[n].matchAll(/ = call\([^\n]*\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}/g)].map(m=>m[1]);
   function visit(n){if(rng.has(n))return;need(n in bodies&&!active.has(n),"actual current DFS node "+n);if(done.has(n))return;active.add(n);for(const t of callsFor(n))visit(t);active.delete(n);done.add(n);topo.push(n);}
   for(const n of order)visit(n);
   need(eq(topo,SI.complete_topological_function_order)&&eq(topo,P.whole_current_topological_function_order),"full call-site-encounter DFS retains Root actual order",true);
   const generated={schema:"heptatorch.f64-mse.complete-source-plan.v1",source:SI.source,source_interface:C.source_interface,parent_source:SI.parent_source,parent_source_contract:SI.parent_source_contract,authored_component:SI.authored_component,canonical_component:SI.canonical_component,complete_counts:SI.complete_counts,qualification_calls:SI.owner_probe,whole_current_aggregate_definition_order:order,whole_current_topological_function_order:topo,placements:homes,unit_roster:unitRows,complete_provider_ABIs:Object.entries(providers).map(([name,r])=>({name,unit:r.unit,ABI:r.ABI})),limits:SI.limits,original_physical_unit_order:C.complete_units.map(p=>p.name),old_function_moves:1,actual_native:false,actual_objects_ELF_stack_pending:true};
   need(encode(generated)===encode(P)&&sameValue(U.identity(encode(generated)),C.complete_plan_identity),"entire4.38MB plan exactly regenerated from complete actual bodies",true);
   const component=JSON.parse(await take(C.authored_component,"complete-authored-component")),after=new Map(component.replacements.map(r=>[r.name,r.complete_after])),before=new Map(component.replacements.map(r=>[r.name,r.complete_before])),added=new Set(component.additions.map(r=>r.name));
   const oldBodies={},oldHomes={},inverseRows=[];let unchanged=0;
   for(const u of units){const op=parentRows.get(u.pin.name),oldRaw=await take(op,"parent-unit/"+u.pin.name),v=parseMseUnit(oldRaw);if(oldRaw===u.raw)unchanged++;
    if(!["rng03","owners"].includes(u.pin.name))for(const[n,b]of Object.entries(v.definitions)){need(!(n in oldBodies),"unique old core body "+n);oldBodies[n]=b;oldHomes[n]=u.pin.name;}
    inverseRows.push({name:u.pin.name,before:U.identity(oldRaw),after:U.identity(u.raw),old_definition_order:Object.keys(v.definitions),new_definition_order:Object.keys(u.parsed.definitions)});
   }
   need(unchanged===60&&Object.keys(oldBodies).length===3963,"all60 unchanged and4 actual changed complete units",true);
   const moved=[];
   for(const[n,b]of Object.entries(oldBodies)){need(b===(before.get(n)||b)&&bodies[n]===(after.get(n)||b),"whole original body or exact six replacements "+n);need(sameValue(sig(b).ABI,sig(bodies[n]).ABI),"full preserved original ABI "+n);if(oldHomes[n]!==homes[n])moved.push(n);}
   need(eq(moved,["cumsumad_f64_v1_pullback"])&&oldHomes[moved[0]]==="main_callforward_3908_v1_53"&&homes[moved[0]]==="main_callforward_3908_v1_49","one whole pullback move and no other original relocation",true);
   for(const r of component.additions)need(bodies[r.name]===r.complete_body&&homes[r.name]===r.placement.unit&&!oldBodies[r.name],"full new body and actual planned placement "+r.name);
   need(order.filter(n=>!oldBodies[n]).length===28&&added.size===28,"exact28 additions",true);
   const restored=header+OP.whole_current_aggregate_definition_order.map(n=>before.get(n)||bodies[n]).join("");
   need(sameValue(U.identity(restored),PC.complete_source_identity)&&restored===header+OP.whole_current_aggregate_definition_order.map(n=>oldBodies[n]).join(""),"entire13.10MB old aggregate reverse from actual current bodies",true);
   need(header+order.map(n=>after.get(n)||oldBodies[n]||bodies[n]).join("")===aggregate,"entire current aggregate forward inverse",true);
   for(const u of units){const op=parentRows.get(u.pin.name),oldRaw=cache.get(op.blob_sha),v=parseMseUnit(oldRaw),oldSuffix=Object.values(v.definitions).join(""),newSuffix=Object.values(u.parsed.definitions).join("");need(oldRaw.endsWith(oldSuffix)&&u.raw.endsWith(newSuffix),"complete unit envelope split "+u.pin.name);const oldPrefix=oldRaw.slice(0,-oldSuffix.length),newPrefix=u.raw.slice(0,-newSuffix.length);
    if(!["rng03","owners"].includes(u.pin.name)){need(oldPrefix+Object.keys(v.definitions).map(n=>before.get(n)||bodies[n]).join("")===oldRaw&&newPrefix+Object.keys(u.parsed.definitions).map(n=>after.get(n)||oldBodies[n]||bodies[n]).join("")===u.raw,"whole unit bidirectional inverse "+u.pin.name,true);}else need(oldRaw===u.raw,"original complete support/private bodies preserved "+u.pin.name,true);
   }
   R.complete_current_units=unitRows;R.complete_unit_inverses=inverseRows;R.generated_complete_plan=U.identity(encode(generated));R.current_aggregate=U.identity(aggregate);R.restored_parent_aggregate=U.identity(restored);R.complete_function_counts={old:3963,current:3991,unchanged_old:3957,replaced:6,added:28,moved:1};R.graph_scope="Actual unit/body/ABI/order and complete plan reconstruction; no compiler, ELF, native or Torch execution.";
  }
  R.assertions=assertions;R.complete_named_checks=checks;R.complete_read_roster=reads;R.whole_sources=reads.length;R.whole_source_bytes=reads.reduce((s,r)=>s+r.actual.bytes,0);return R;
 }
 async function replay(inputRaw,read,save){
  if(typeof save!=="function")throw Error("complete original return saver is required");
  const I=JSON.parse(inputRaw),fixed=await read(I.fixed_input,"replay/fixed-input");if(!sameValue(U.identity(fixed),pin(I.fixed_input)))throw Error("fixed input identity");
  const outputs=[];
  for(const p of I.phases){
   const expected=await read(p.expected,"replay/complete-expected/"+p.phase);if(!sameValue(U.identity(expected),pin(p.expected)))throw Error("expected whole identity");
   let value,raw;try{value=await review(p.phase,fixed,read);raw=encode(value);}catch(e){await save({phase:p.phase,status:"SOURCE_REVIEW_RAISED",complete_exception:{name:e?.name,message:e?.message,stack:e?.stack},actual_native:false});throw e;}
   await save({phase:p.phase,status:"COMPLETE_ORIGINAL_RETURN_CAPTURED_BEFORE_EQUALITY",complete_original_return:value,complete_original_raw:raw,identity:U.identity(raw),actual_native:false});
   if(raw!==expected)throw Error("whole SOURCE result differs for "+p.phase);
   outputs.push({phase:p.phase,result:U.identity(raw),complete_return_saved_before_equality:true,whole_bytes_equal:true,assertions:value.assertions,whole_sources:value.whole_sources});
  }
  return{schema:"heptatorch.f64-mse.complete-finite-replay.v1",status:"PASS_COMPLETE_SAVED_SOURCE_RESULTS_EQUAL",complete_phases:outputs,actual_CPython:false,actual_native:false,actual_Torch:false,qualification_granted:false};
 }
 return {review,replay};
}
