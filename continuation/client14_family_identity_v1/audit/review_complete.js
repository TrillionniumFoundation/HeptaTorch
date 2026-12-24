"use strict";
function reviewFamilyIdentityRepair(H,F,I){
 const rows=new Map(),reads=new Map();let count=0;
 function check(ok,label){if(!ok)throw Error(label);count++;rows.set(label,(rows.get(label)||0)+1);}
 function same(a,b){if(a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(typeof a!==typeof b)return false;if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return a===b;}
 const clone=x=>JSON.parse(JSON.stringify(x));
 function get(p){const raw=F instanceof Map?(F.get(p.blob_sha)??F.get(p.path)):(F[p.blob_sha]??F[p.path]);check(typeof raw==="string","whole body available "+p.path+" "+p.blob_sha);const got=H.identity(raw);check(["blob_sha","bytes","sha256"].every(k=>got[k]===p[k]),"whole three identities "+p.path+" "+p.blob_sha);reads.set(p.blob_sha,{...p});return raw;}
 const json=p=>JSON.parse(get(p));
 function safe(x){if(typeof x==="number")check(Number.isSafeInteger(x),"edited JSON exact safe integer");else if(x&&typeof x==="object")Object.values(x).forEach(safe);}
 function patch(value,ops,reverse){value=clone(value);for(const e of reverse?[...ops].reverse():ops){const ks=e.path.split("/").slice(1).map(s=>s.replace(/~1/g,"/").replace(/~0/g,"~"));check(ks.length>0,"exact non-root JSON pointer");let at=value;for(const k of ks.slice(0,-1))at=at[k];const k=ks[ks.length-1],op=reverse?(e.op==="remove"?"add":e.op==="add"?"remove":"replace"):e.op,before=reverse?e.after:e.before,after=reverse?e.before:e.after;if(op!=="add")check(same(at[k],before),"exact JSON previous value "+e.path);if(op==="remove")delete at[k];else at[k]=clone(after);}return value;}
 function defs(raw){const found=[...raw.matchAll(/^(?:(?:async )?def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)];const result={};for(let i=0;i<found.length;i++){const n=found[i][1];check(!Object.prototype.hasOwnProperty.call(result,n),"unique top-level complete definition "+n);result[n]=raw.slice(found[i].index,i+1<found.length?found[i+1].index:raw.length);}return result;}
 const D=json(I.derivation);check(D.schema==="heptatorch.client14-family-identity.complete-derivations.v1"&&D.routes.length===22,"exact22 complete route contract");
 const routes=[],byBefore=new Map(),byAfter=new Map(),changedBodies=new Map();let literalGroups=0,literalOccurrences=0,jsonOperations=0,preservedDefinitions=0;
 for(const r of D.routes){
  const before=get(r.before),after=get(r.after);byBefore.set(r.before.path,r);byAfter.set(r.after.path,r);changedBodies.set(r.after.path,after);
  if(r.kind==="complete-literals"){
   let value=before;for(const e of r.edits){check(e.before!==e.after&&e.before.length>0&&value.split(e.before).length-1===e.occurrences,"exact forward literal population "+r.before.path);value=value.split(e.before).join(e.after);literalGroups++;literalOccurrences+=e.occurrences;}
   check(value===after,"whole forward literal equality "+r.before.path);value=after;
   for(const e of [...r.edits].reverse()){check(value.split(e.after).length-1===e.occurrences,"exact inverse literal population "+r.before.path);value=value.split(e.after).join(e.before);}
   check(value===before,"whole inverse literal equality "+r.before.path);
   if(r.before.path.endsWith(".py")){const a=defs(before),b=defs(after);check(same(Object.keys(a),Object.keys(b)),"all original top-level definition names retained "+r.before.path);for(const n of Object.keys(a)){check(a[n]===b[n],"whole original definition unchanged "+r.before.path+"::"+n);preservedDefinitions++;}}
  }else{
   check(r.kind==="complete-json","fixed JSON route kind");const a=JSON.parse(before),b=JSON.parse(after);safe(a);safe(b);
   check(JSON.stringify(a,null,2)+"\n"===before&&JSON.stringify(b,null,2)+"\n"===after,"complete JSON lexical roundtrips "+r.before.path);
   check(JSON.stringify(patch(a,r.operations,false),null,2)+"\n"===after,"whole forward JSON bytes "+r.before.path);
   check(JSON.stringify(patch(b,r.operations,true),null,2)+"\n"===before,"whole inverse JSON bytes "+r.before.path);
   jsonOperations+=r.operations.length;
  }
  routes.push({before:r.before,after:r.after,kind:r.kind,groups:r.edits?.length??r.operations.length,complete_forward:true,complete_inverse:true});
 }
 check(literalGroups===46&&literalOccurrences===88&&jsonOperations===818,"complete fixed derivation populations46/88/818");
 const oldE=json(I.original.expanded_input),newE=json(I.current.expanded_input),oldP=json(oldE.composition),newP=json(newE.composition);
 const planRoute=byBefore.get(oldE.composition.path);
 check(planRoute.operations.length===1&&same(planRoute.operations[0],{op:"remove",path:"/families/comparison/delta/before",before:null}),"only semantic change is one publication-only descriptor key");
 check(same(oldE.common,newE.common)&&same(oldE.parent_controls,newE.parent_controls)&&same(oldE.source_files,newE.source_files)&&same(oldE.families,newE.families)&&same(oldE.candidate_sources,newE.candidate_sources)&&same(oldE.source_requirements,newE.source_requirements),"complete original common14/families/controls/client endpoints retained");
 const actualGuard='A.need(A.same(current["common"], I["common"])\n               and A.same(current["parent_controls"], I["parent_controls"])\n               and A.same(current["source_files"], I["source_files"])\n               and A.same(current["delta"], plan["families"][family]["delta"]),\n               "all families use the same complete original14 and utility")';
 check(get(oldE.program).includes(actualGuard)&&get(newE.program).includes(actualGuard),"entire original four-conjunct actual guard retained byte-for-byte");
 const common=get(oldE.common);
 check(common.includes('if type(a) is not type(b):\n        return False')&&common.includes('a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)'),"actual original exact-type/full-key comparison retained");
 function predicates(current,E,P,n){return {common:same(current.common,E.common),parent_controls:same(current.parent_controls,E.parent_controls),source_files:same(current.source_files,E.source_files),delta:same(current.delta,P.families[n].delta)};}
 const causal=[],controls=[];
 for(const n of ["scalar","unary","comparison"]){const current=json(oldE.families[n]);const before=predicates(current,oldE,oldP,n),after=predicates(current,newE,newP,n);check(same(oldE.families[n],oldP.families[n].input)&&same(newE.families[n],newP.families[n].input),"complete original family input descriptor retained "+n);check(before.common&&before.parent_controls&&before.source_files,"original first three predicates actually equal "+n);check(before.delta===(n!=="comparison"),"exact original failing fourth predicate "+n);check(Object.values(after).every(x=>x===true),"corrected complete four-predicate JSON model "+n);causal.push({family:n,original:before,successor:after});controls.push({name:n+" exact complete successor binding",kind:"hosted JSON contract model",result:"PASS"});}
 const comp=json(oldE.families.comparison);
 const mutants=[
 ["restore publication before:null",p=>{p.families.comparison.delta.before=null;}],
 ["unexpected descriptor key",p=>{p.families.comparison.delta.extra=0;}],
 ["remove path",p=>{delete p.families.comparison.delta.path;}],
 ["wrong path",p=>{p.families.comparison.delta.path+=".wrong";}],
 ["wrong Git identity",p=>{p.families.comparison.delta.blob_sha="0".repeat(40);}],
 ["wrong SHA256",p=>{p.families.comparison.delta.sha256="0".repeat(64);}],
 ["wrong length",p=>{p.families.comparison.delta.bytes++;}],
 ["string length",p=>{p.families.comparison.delta.bytes=String(p.families.comparison.delta.bytes);}],
 ["boolean length",p=>{p.families.comparison.delta.bytes=true;}],
 ["missing hash",p=>{delete p.families.comparison.delta.sha256;}]
 ];
 for(const [name,mutate]of mutants){const p=clone(newP);mutate(p);check(!Object.values(predicates(comp,newE,p,"comparison")).every(Boolean),"original strict guard model rejects "+name);controls.push({name,kind:"hosted JSON contract refusal model",result:"REFUSED"});}
 for(const k of ["common","parent_controls","source_files"]){const c=clone(comp);c[k]={...c[k],extra:null};check(!Object.values(predicates(c,newE,newP,"comparison")).every(Boolean),"original strict full-key guard model rejects "+k+" mutation");controls.push({name:k+" extra key",kind:"hosted JSON contract refusal model",result:"REFUSED"});}
 const oldM=json(I.original.metadata_input),M=json(I.current.metadata_input),MD=json(M.delta);
 check(same(M.parent_input,I.current.expanded_input)&&same(M.parent_program,newE.program)&&same(MD.parent_input,M.parent_input),"current metadata producer/input/delta all bind exact corrected expanded source");
 for(const k of ["common","source_files","candidate","controls","original_HIA_contract","source_requirements","admission"])check(same(oldM[k],M[k]),"metadata field unchanged "+k);
 const oldMD=json(oldM.delta);
 for(const k of Object.keys(oldMD).filter(k=>k!=="parent_input"))check(same(oldMD[k],MD[k]),"whole original metadata delta field retained "+k);
 const T=json(I.current.truth_input),oldT=json(I.original.truth_input),TD=json(T.delta);
 check(same(T.metadata_input,I.current.metadata_input)&&same(T.metadata_program,M.program)&&same(TD.metadata_input,T.metadata_input)&&same(TD.metadata_delta,M.delta),"truth exact current metadata and complete derivation bindings");
 for(const k of ["common","source_files","current_client","candidate","truth_input","truth_common","original_truth_suite","current_truth_suite","truth_derivation","suite_derivation","historical_truth_SOURCE","source_requirements","execution"])check(same(oldT[k],T[k]),"complete truth source scope unchanged "+k);
 const oldTD=json(oldT.delta);for(const k of Object.keys(oldTD).filter(k=>!["metadata_input","metadata_delta"].includes(k)))check(same(oldTD[k],TD[k]),"whole original truth transplant retained "+k);
 const W=json(I.current.matrix_input),oldW=json(I.original.matrix_input);
 check(same(W.client_source.program,M.program)&&same(W.client_source.input,I.current.metadata_input),"matrix actual client source points to exact corrected metadata producer");
 for(const k of Object.keys(oldW).filter(k=>!["programs","families","client_source","files","file_count","python_count","full_file_bytes","reference_fixed_dependencies"].includes(k)))check(same(oldW[k],W[k]),"complete original matrix scope retained "+k);
 for(const k of Object.keys(oldW.client_source).filter(k=>!["program","input"].includes(k)))check(same(oldW.client_source[k],W.client_source[k]),"matrix source requirement unchanged "+k);

 const RC=I.reference_preparation_closure,added=RC.added;
 const oldDeps=clone(W.reference_fixed_dependencies);delete oldDeps.layout_custody;
 check(same(oldDeps,oldW.reference_fixed_dependencies)&&same(W.reference_fixed_dependencies.layout_custody,added),"original reference dependencies retained and exact dynamic custody role added");
 check(!oldW.files.some(p=>p.path===added.path)&&W.files.some(p=>same(p,added)),"formerly missing unchanged dynamic module now in complete current runtime");
 const beforeRuntime=oldW.files.map(p=>{const r=byBefore.get(p.path);return r?r.after:p;}).sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
 check(same(W.files.filter(p=>p.path!==added.path),beforeRuntime),"all original170 runtime entries retained through exact identity mapping");
 for(const edge of RC.edges){
  const caller=get(edge.caller);
  check(caller.includes(edge.complete_fragment),"whole retained actual dependency site "+edge.name);
  for(const callee of edge.callees)check(W.files.some(p=>same(p,callee)),"complete fixed transitive preparation dependency "+edge.name+" -> "+callee.path);
 }
 const custodySource=get(added),mainAt=custodySource.indexOf("\ndef main():");
 check(mainAt>0&&custodySource.includes('if __name__ == "__main__":\n    main()'),"dynamic custody module retains ordinary non-main import boundary");
 check(!/^\s*(?:import torch|from torch\b)/m.test(custodySource.slice(0,mainAt)),"selected custody-module import has no Torch import before main");
 const custodyDefs=defs(custodySource);
 for(const name of ["need","file_identity","installed_members"])check(typeof custodyDefs[name]==="string"&&custodyDefs[name].startsWith("def "+name+"("),"entire selected custody helper present "+name);
 check(custodyDefs.installed_members.includes('observed[name] = file_identity(path)')&&custodyDefs.installed_members.includes('need(len(observed) == 12567'),"original full installed-member reader preserved unchanged");
 check(same(W.programs.prepare_reference,oldW.programs.prepare_reference),"entire original reference preparation shell retained");
 const U=json(W.families.unary.native_input),S=json(W.families.scalar.native_input),A=json(W.families.arithmetic.native_input);
 check(same(S.metadata_admission.input,I.current.metadata_input)&&same(S.metadata_admission.program,M.program)&&same(S.metadata_admission.delta,M.delta),"scalar exact current metadata admission");
 check(same(U.metadata_client_source,I.current.metadata_input)&&same(U.client_admission.source_input,I.current.metadata_input)&&same(U.client_admission.source_producer,M.program),"unary exact current metadata admission");
 check(same(A.metadata_admission,S.metadata_admission)&&same(A.complete_client_admission_program,S.worker),"arithmetic exact complete scalar admission implementation");
 for(const n of oldW.family_order){
  const before=oldW.families[n],after=W.families[n];check(same(before.reference,after.reference),"entire original actual Torch reference contract unchanged "+n);
  for(const k of Object.keys(before.native).filter(k=>k!=="worker"))check(same(before.native[k],after.native[k]),"native family numerical/Owner/readback interface retained "+n+" "+k);
  const NI=json(after.native_input);check(same(NI.worker??NI.programs.native_worker,after.native.worker),"whole current worker/input binding "+n);
 }
 check(same(oldW.families.comparison,W.families.comparison),"comparison native implementation and input untouched");
 function checkConstant(raw,name,p){const match=raw.match(new RegExp("\\b"+name+" = (\\{[\\s\\S]*?\\n\\})"));check(!!match,"whole explicit constant "+name);check(same(JSON.parse(match[1]),p),"exact full four-field code constant "+name);}
 const sr=get(S.worker),ur=get(U.programs.native_worker),ar=get(A.worker);
 checkConstant(sr,"METADATA_INPUT",I.current.metadata_input);checkConstant(sr,"METADATA_PROGRAM",M.program);checkConstant(sr,"METADATA_DELTA",M.delta);
 checkConstant(ur,"METADATA_INPUT",I.current.metadata_input);checkConstant(ar,"SCALAR_ADMISSION_WORKER",S.worker);
 const registry=[];
 function census(label,value,field,counts){const list=value[field],paths=list.map(p=>p.path);check(same(paths,[...new Set(paths)].sort()),"complete ordered unique runtime registry "+label);check(list.length===value[counts[0]]&&list.filter(p=>p.path.endsWith(".py")).length===value[counts[1]]&&list.reduce((n,p)=>n+p.bytes,0)===value[counts[2]],"exact complete runtime census "+label);for(const p of list)check(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"strict four-field runtime descriptor "+label+" "+p.path);registry.push(...list);return {label,files:list.length,Python:list.filter(p=>p.path.endsWith(".py")).length,bytes:list.reduce((n,p)=>n+p.bytes,0)};}
 const censuses=[census("matrix",W,"files",["file_count","python_count","full_file_bytes"]),census("truth",T,"files",["complete_input_files","complete_python_files","full_file_bytes"]),census("scalar",S,"files",["file_count","python_count","whole_file_bytes"]),census("unary",U,"fixed_checkout_files",["fixed_checkout_file_count","fixed_checkout_Python_count","fixed_checkout_bytes"]),census("arithmetic",A,"files",["file_count","python_count","whole_file_bytes"])];
 check(same(censuses.map(x=>[x.files,x.Python,x.bytes]),[[171,107,8738213],[102,69,4440303],[58,46,3314879],[67,48,4963772],[63,49,3481150]]),"all exact current dependency budgets");
 const union=new Map();for(const p of registry){if(union.has(p.path))check(same(union.get(p.path),p),"same shared complete runtime identity "+p.path);union.set(p.path,p);}
 check(same([...union.keys()].sort(),I.runtime_union.map(p=>p.path)),"exact union of runtime closures");const skipped=I.unchanged_large_identity_only;
 check(skipped.length===1&&same(skipped[0],oldW.files.find(p=>p.path===skipped[0].path))&&same(skipped[0],W.files.find(p=>p.path===skipped[0].path)),"unchanged wheel catalogue identity-only scope explicit");
 let readRuntime=0,runtimeBytes=0;
 for(const p of I.runtime_union){check(same(union.get(p.path),p),"declared complete runtime identity "+p.path);if(skipped.some(s=>same(s,p)))continue;const raw=get(p);readRuntime++;runtimeBytes+=p.bytes;check(D.routes.every(r=>r.before.path===r.after.path||!raw.includes(r.before.path)),"complete runtime body has no stale replaced paths "+p.path);}
 function sparse(raw){return [...raw.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]+\n)+)/gm)].map(m=>m[1].trim().split("\n").map(s=>s.trim().slice(1)));}
 const mw=get(I.current.matrix_workflow),tw=get(I.current.truth_workflow),omw=get(I.original.matrix_workflow),otw=get(I.original.truth_workflow);
 const ms=sparse(mw),oms=sparse(omw),ts=sparse(tw),ots=sparse(otw);
 const expectedMatrix=[...W.files.map(p=>p.path),I.current.matrix_input.path,I.current.matrix_workflow.path].sort();
 const emitter=ots[0].find(p=>p.endsWith("/source-workflow-v1/emit_source.py"));
 const expectedTruth=[...T.files.map(p=>p.path),I.current.truth_input.path,I.current.truth_workflow.path,emitter].sort();
 check(ms.length===4&&same(ms[0],expectedMatrix)&&same(ms[2],expectedMatrix)&&ms[0].length===173,"both matrix jobs use exact173 current checkout paths");
 check(same(ms[1],oms[1])&&same(ms[3],oms[3])&&ms[1].length===68&&ms[3].length===68,"both exact68 retained source checkouts unchanged");
 check(ts.length===1&&same(ts[0],expectedTruth)&&ts[0].length===105,"truth exact105 current checkout paths");
 check((mw.match(/--input-sha256 /g)||[]).length===4&&mw.split(I.current.matrix_input.sha256).length-1===4,"four actual matrix producer/emitter argv bind complete current input");
 check(tw.includes("--input-sha256 "+I.current.truth_input.sha256)&&tw.includes(I.current.truth_input.sha256+"  "+I.current.truth_input.path)&&tw.includes(T.program.sha256+"  "+T.program.path),"truth complete SHA check and real CLI agree");
 check((mw.match(/^      - name:/gm)||[]).length===(omw.match(/^      - name:/gm)||[]).length&&(tw.match(/^      - name:/gm)||[]).length===(otw.match(/^      - name:/gm)||[]).length,"all existing workflow steps retained");
 check(tw.includes("timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -S -B")&&tw.includes("timeout-minutes: 20")&&tw.includes("cancel-in-progress: false"),"truth original isolation/600+30/20min/concurrency policy retained");
 const e=I.actual_evidence;
 const stderrCanonical=get(e.canonical_stderr),stderrTruth=get(e.truth_stderr);
 for(const [name,raw]of [["canonical",stderrCanonical],["truth",stderrTruth]])check(raw.includes('i64_expanded_public_import_v1/apply_client.py", line 148')&&raw.includes("ValueError: all families use the same complete original14 and utility"),"whole actual original same failure retained "+name);
 const actualMatrix=json(e.canonical_workflow),actualTruth=json(e.truth_report),actualImport=json(e.canonical_import);
 check(actualMatrix.status==="FAIL_ACTUAL_EXPANDED_I64_WORKFLOW_PRESERVED"&&actualTruth.status==="FAIL_ACTUAL_EXPANDED_TRUTH_CLIENT_SOURCE","both original actual failure statuses preserved");
 check(actualImport.status==="PASS_COMPLETE_CLIENT14_CANONICAL_IMPORT_SOURCE_ONLY"&&actualImport.actual_CPython===true&&same([actualImport.total,actualImport.positive,actualImport.original_refusals,actualImport.negative],[18,2,2,14]),"canonical import boundary actually succeeded before identity failure");
 check(actualImport.actual_HIA===false&&actualImport.actual_Torch===false&&actualImport.native_numeric_qualification===false,"historical import SOURCE has no numerical authority");
 return {schema:"heptatorch.client14-family-identity.complete-hosted-review.v1",status:"PASS_COMPLETE_BYTE_DERIVATIONS_AND_FIXED_CALLER_BINDINGS_ONLY",checks:count,complete_routes:routes,literal_groups:literalGroups,literal_occurrences:literalOccurrences,JSON_operations:jsonOperations,complete_original_definitions_unchanged:preservedDefinitions,original_actual_failures:e,exact_causal_predicates:causal,hosted_contract_controls:controls,dependency_censuses:censuses,complete_reference_preparation_closure:RC,whole_runtime_files:readRuntime,whole_runtime_bytes:runtimeBytes,unchanged_large_catalogue_identity_only:skipped,all_current_runtime_paths_free_of_stale_replaced_paths:true,read_inputs:[...reads.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:1),predicates:[...rows].map(([predicate,occurrences])=>({predicate,occurrences})),limits:{hosted_JSON_contract_model:true,actual_CPython:false,actual_HIA:false,actual_Torch:false,new_SOURCE_success:false,native_qualification:false,full_PyTorch_qualification:false,original_actual_failures_relabelled:false,whole_wheel_catalogue_read_in_this_review:false}};
}

function replayFamilyIdentityRepair(H,F,inputPin,inputRaw){
 const got=H.identity(inputRaw);
 if(!["blob_sha","bytes","sha256"].every(k=>got[k]===inputPin[k]))throw Error("whole fixed review input identity");
 const I=JSON.parse(inputRaw);
 if(I.schema!=="heptatorch.client14-family-identity.hosted-review-input.v1")throw Error("fixed complete review input schema");
 return reviewFamilyIdentityRepair(H,F,I);
}
