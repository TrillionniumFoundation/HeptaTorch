async function deriveTypedRootReleaseConsumers(I, readWhole, H) {
  const checks=[],inputs=[],complete=[];
  const canon=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(canon):Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])]))):v;
  const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
  const clone=v=>JSON.parse(JSON.stringify(v));
  function need(ok,label){if(!ok)throw Error(label);checks.push({name:label,passed:true});}
  function ident(raw){return H.identity(raw);}
  function pin(path,raw){return {path,...ident(raw)};}
  function strip(p){return Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]));}
  async function read(p){const raw=await readWhole(p);need(equal(ident(raw),strip(p)),"whole input "+p.path);inputs.push(p);return raw;}
  const B={},U={},N={};
  for(const [k,p] of Object.entries(I.before))B[k]=await read(p);
  for(const [k,p] of Object.entries(I.source))N[k]=await read(p);
  for(const [k,p] of Object.entries(I.unchanged))U[k]=await read(p);
  const F=JSON.parse(B.fixture),C=JSON.parse(N.component),S=JSON.parse(N.construction),
        CI=JSON.parse(N.constructor_input),oldS=JSON.parse(U.old_construction),oldC=JSON.parse(U.original_component),
        R=JSON.parse(B.runtime_component);
  need(I.schema==="heptatorch.typed-permute.root-release.consumer-cascade-input.v1","fixed cascade schema");
  need(F.schema==="heptatorch.typed-permute.noad.native-fixture-input.v1"&&F.status==="PENDING_ACTUAL_SOURCE_AND_NATIVE","unchanged finite fixture scope");
  need(equal(C.parent_component,I.unchanged.original_component),"complete original two-function component remains parent");
  const changed=["halfgraph2914_previous_tensor_row_release","sd_permute_tensor","to_command"];
  need(equal(C.changed_functions.map(x=>x.name),changed)&&C.added_functions.length===0&&C.moves.length===0,"three fixed replacements without additions or moves");
  need(equal(C.changed_functions.slice(1),oldC.changed_functions),"two original typed-permute whole edits unchanged");
  need(equal(S.component,I.source.component)&&S.checked===211793&&S.source_only===true,"fixed actual full64 SOURCE return retained without rerunning it");
  need(equal(S.main,{core_functions:4005,native_definitions:4033,global_exports:4016,all_calls:45301,external_calls:31740,objects:64}),"new complete main population");
  need(S.probe.all_calls===45309&&S.probe.external_calls===31747&&equal(S.probe.owner_probe,oldS.probe.owner_probe),"new probe count with original whole Owner");
  need(S.candidate_source.bytes===13331875&&S.candidate_source.sha256==="4513213bebff590f087530cfee5297a42f1c4e7ee4964f7931e528cbcf9257d5","new full aggregate identity");
  need(equal(S.original_function_bodies_changed,changed)&&S.original_function_bodies_unchanged===4002,"actual full-return changed and untouched inventories");
  need(equal(CI.component,I.source.component)&&equal(CI.base_source,F.base_source)&&CI.base_SOURCE_snapshot===F.base_SOURCE_snapshot,"constructor fixed baseline and new component");
  need(CI.candidate_units.length===3&&equal(CI.candidate_units.slice(1),F.candidate_units),"new unit49 plus both exact original candidate units");
  need(equal(CI.candidate_units[0].after,I.source.unit49)&&equal(ident(N.unit49),strip(CI.candidate_units[0].after)),"whole new unit49 source body verified");
  need(N.unit49.includes(C.changed_functions[0].after.source)&&N.unit49.split(C.changed_functions[0].after.source).length===2,"complete changed release body occurs once in whole unit49");
  need(equal(F.scope.changed_HIA_functions,oldC.changed_functions.map(x=>x.name))&&F.scope.main_calls===oldS.main.all_calls&&F.scope.probe_calls===oldS.probe.all_calls,"exact existing two-function fixture populations");
  need(S.main.all_calls-oldS.main.all_calls===2&&S.probe.all_calls-oldS.probe.all_calls===2&&S.main.external_calls===oldS.main.external_calls&&S.probe.external_calls===oldS.probe.external_calls,"only two local calls added, all external limits remain unchanged");
  const enc=v=>JSON.stringify(v,null,2)+"\n";
  need(enc(F)===B.fixture&&enc(R)===B.runtime_component,"original complete JSON encoding known exactly");
  const records={};
  function begin(role){return{role,before:I.before[role],source:B[role],edits:[]};}
  function literal(d,old,next,label,count=1){
    need(old.length>0&&old!==next,"nonempty distinct edit "+d.role+"/"+label);
    need(d.source.split(old).length-1===count,"exact literal population "+d.role+"/"+label);
    for(let i=0;i<count;i++){
      const at=d.source.indexOf(old),offset=H.utf8(d.source.slice(0,at)).length;
      d.edits.push({name:label+(count>1?"/"+i:""),offset_in_current_before_bytes:offset,before:old,after:next});
      d.source=d.source.slice(0,at)+next+d.source.slice(at+old.length);
    }
  }
  function atByte(s,b){let n=0;for(let i=0;i<=s.length;i++){if(n===b)return i;if(i===s.length)break;const c=s.charCodeAt(i);if(c>=0xd800&&c<=0xdbff){n+=4;i++;}else n+=c<128?1:c<2048?2:3;}throw Error("non UTF8 boundary");}
  function seal(d){
    let back=d.source;
    for(const e of [...d.edits].reverse()){const at=atByte(back,e.offset_in_current_before_bytes);need(back.slice(at,at+e.after.length)===e.after,"inverse actual span "+d.role+"/"+e.name);back=back.slice(0,at)+e.before+back.slice(at+e.after.length);}
    need(back===B[d.role],"entire inverse "+d.role);
    const row={role:d.role,before:{pin:d.before,source:B[d.role]},after:{pin:pin(d.before.path,d.source),source:d.source},complete_ordered_edits:d.edits,complete_restored:{identity:ident(back),source:back,byte_equal_before:true}};
    complete.push(row);records[d.role]=row;return row;
  }
  function wholeJsonEdit(d,next,label){
    const target=enc(next);
    let a=0;while(a<d.source.length&&a<target.length&&d.source[a]===target[a])a++;
    let b=0;while(b<d.source.length-a&&b<target.length-a&&d.source[d.source.length-1-b]===target[target.length-1-b])b++;
    literal(d,d.source.slice(a,d.source.length-b),target.slice(a,target.length-b),label);
    need(d.source===target,"entire JSON serialization "+d.role);
  }
  const p=begin("prepare");
  literal(p,'set(replacements) == {"sd_permute_tensor", "to_command"}','set(replacements) == {"halfgraph2914_previous_tensor_row_release", "sd_permute_tensor", "to_command"}',"exact three changed function names");
  literal(p,"two exact typed permute replacements, no added functions and no moves","three exact typed permute and root-release replacements, no added functions and no moves","exact scope message");
  literal(p,"all sixty-two other whole units remain exact","all sixty-one other whole units remain exact","unchanged whole units message");
  literal(p,"whole complete unit inverse for both typed permute edits","whole complete unit inverse for all three typed permute and root-release edits","three complete function inverses message");
  literal(p,"45299","45301","exact main source calls",3);
  literal(p,"45307","45309","exact probe source calls");
  const pp=seal(p).after.pin;
  const b=begin("build");
  literal(b,"all_calls=45299","all_calls=45301","actual main source graph");
  literal(b,"all_calls=45307","all_calls=45309","actual probe source graph");
  const bp=seal(b).after.pin;
  const a=begin("admission");
  const match=/^FIXED = json\.loads\(r'''([^\n]*)'''\)$/m.exec(a.source);
  need(!!match,"one complete admission FIXED declaration");
  const oldFixed=JSON.parse(match[1]),newFixed=clone(oldFixed);
  for(const [key,want] of Object.entries({candidate_component:F.candidate_component,source_construction:F.source_construction,prepare:F.programs.prepare,build:F.programs.build,candidate_source:oldS.candidate_source,main:oldS.main,probe:oldS.probe}))need(equal(oldFixed[key],want),"old actual admission role "+key);
  Object.assign(newFixed,{candidate_component:I.source.component,source_construction:I.source.construction,prepare:pp,build:bp,candidate_source:S.candidate_source,main:S.main,probe:S.probe});
  literal(a,match[0],"FIXED = json.loads(r'''"+JSON.stringify(newFixed)+"''')","entire fixed source and producer pins");
  literal(a,"all_source_call_sites=45299","all_source_call_sites=45301","new source call proof");
  const ap=seal(a).after.pin;
  const c=begin("candidate");
  const oldQual=JSON.stringify({bytes:I.before.admission.bytes,sha256:I.before.admission.sha256});
  const newQual=JSON.stringify({bytes:ap.bytes,sha256:ap.sha256});
  literal(c,oldQual,newQual,"whole newly pinned qualifier");
  literal(c,JSON.stringify({bytes:oldS.candidate_source.bytes,sha256:oldS.candidate_source.sha256}),JSON.stringify({bytes:S.candidate_source.bytes,sha256:S.candidate_source.sha256}),"new complete candidate source identity");
  literal(c,'self._proof["all_source_call_sites"] == 45299','self._proof["all_source_call_sites"] == 45301',"new exact proof count");
  const cp=seal(c).after.pin;
  need(R.before.source===U.base_runtime&&R.after.source===B.candidate&&equal(strip(R.before),strip(I.unchanged.base_runtime)),"complete original Runtime loading predecessor");
  need(R.changed_methods.length===1&&R.changed_methods[0]==="Runtime._load"&&R.whole_forward_inverse===true,"only original loading layer changed");
  let loadAfter=R.edit.after;
  for(const e of records.candidate.complete_ordered_edits){need(loadAfter.split(e.before).length===2,"candidate edit confined to complete _load "+e.name);loadAfter=loadAfter.replace(e.before,e.after);}
  const rr=clone(R);
  rr.after={...cp,source:records.candidate.after.source};
  rr.edit.after=loadAfter;rr.qualifier=ap;rr.source_construction=I.source.construction;
  const offset=rr.edit.offset,original=U.base_runtime;
  need(original.slice(offset,offset+rr.edit.before.length)===rr.edit.before&&original.slice(0,offset)+rr.edit.after+original.slice(offset+rr.edit.before.length)===records.candidate.after.source,"new complete original62d to candidate Runtime forward");
  need(records.candidate.after.source.slice(0,offset)+rr.edit.before+records.candidate.after.source.slice(offset+rr.edit.after.length)===original,"new complete candidate to original62d Runtime inverse");
  const rc=begin("runtime_component");wholeJsonEdit(rc,rr,"complete loading identity and same single method inverse");
  const rcp=seal(rc).after.pin;

  const ff=clone(F);
  Object.assign(ff,{candidate_source_publication:null,source_construction:I.source.construction,source_constructor:I.source.constructor,source_constructor_input:I.source.constructor_input,candidate_component:I.source.component,candidate_units:CI.candidate_units,candidate:cp,component:rcp,runtime_loading_component:rcp});
  Object.assign(ff.programs,{prepare:pp,build:bp,qualifier:ap,runtime_candidate:cp});
  Object.assign(ff.scope,{main_calls:S.main.all_calls,probe_calls:S.probe.all_calls,changed_HIA_functions:changed});
  const replacementPins=new Map([
    [F.programs.prepare.path,pp],[F.programs.build.path,bp],[F.programs.qualifier.path,ap],[F.candidate.path,cp],[F.runtime_loading_component.path,rcp],
    [F.source_construction.path,I.source.construction],[F.source_constructor.path,I.source.constructor],[F.source_constructor_input.path,I.source.constructor_input]
  ]);
  ff.files=F.files.map(x=>replacementPins.has(x.path)?replacementPins.get(x.path):x);
  ff.files.push(I.source.component,I.source.unit49);
  need(F.files.length===83&&ff.files.length===85&&new Set(ff.files.map(x=>x.path)).size===85,"85 exact physical execution inputs plus fixture");
  const files=new Map(ff.files.map(x=>[x.path,x]));
  for(const [oldPath,next] of replacementPins){need(F.files.filter(x=>x.path===oldPath).length===1,"unique original replaced file "+oldPath);need(equal(files.get(next.path),next),"exact new physical role "+next.path);}
  for(const p of [I.source.component,I.source.unit49,I.unchanged.original_component])need(equal(files.get(p.path),p),"new release and preserved original SOURCE component closure "+p.path);
  for(const [k,pin] of Object.entries(F.programs))if(!["prepare","build","qualifier","runtime_candidate"].includes(k))need(equal(ff.programs[k],pin),"unchanged original program role "+k);
  const allowed=new Set(["candidate_source_publication","source_construction","source_constructor","source_constructor_input","candidate_component","candidate_units","candidate","component","runtime_loading_component","programs","scope","files"]);
  for(const k of Object.keys(F))if(!allowed.has(k))need(equal(ff[k],F[k]),"whole unchanged fixture field "+k);
  for(const k of Object.keys(F.scope))if(!["main_calls","probe_calls","changed_HIA_functions"].includes(k))need(equal(ff.scope[k],F.scope[k]),"unchanged exact numerical scope "+k);
  const sp=/^PINS = json\.loads\(("(?:\\.|[^"\\])*")\)$/m.exec(U.source_checker);
  need(!!sp,"whole original26 checker explicit pin list");
  const sourcePins=JSON.parse(JSON.parse(sp[1]));
  need(sourcePins.length===10,"original26 ten physical inputs");
  for(const x of sourcePins){const y={...x};delete y.role;need(equal(files.get(y.path),y),"preserved original26 actual dependency "+x.role);}
  need(equal(sourcePins.find(x=>x.role==="component"),{role:"component",...I.unchanged.original_component}),"original26 remains original two-function component");
  need(ff.paired_cases===70&&ff.native_only_controls===15&&ff.empty_owner_proofs_per_cold_execution===16&&ff.full_comparisons_planned===140&&ff.per_child_timeout_seconds===600,"original finite actual population and supervisor deadlines");
  const f=begin("fixture");wholeJsonEdit(f,ff,"exact new source and loading identity closure");
  const fp=seal(f).after.pin;
  const w=begin("workflow");
  for(const k of ["source_construction","source_constructor","source_constructor_input"])
    literal(w,"      - "+F[k].path+"\n","      - "+ff[k].path+"\n","one actual source trigger "+k);
  const anchor="      - "+F.programs.source_controls.path+"\n";
  literal(w,anchor,"      - "+I.source.component.path+"\n"+"      - "+I.source.unit49.path+"\n"+anchor,"two new exact HIA runtime triggers");
  literal(w,"fixture="+JSON.stringify(I.before.fixture),"fixture="+JSON.stringify(fp),"complete fixed fixture tuple");
  literal(w,I.before.fixture.sha256,fp.sha256,"complete fixture hash",9);
  literal(w,F.programs.prepare.sha256,pp.sha256,"actual preparation source hash");
  literal(w,F.programs.build.sha256,bp.sha256,"actual build source hash");
  literal(w,'assert len(rows)==len({p["path"] for p in rows})==84','assert len(rows)==len({p["path"] for p in rows})==86',"both checkout complete input count");
  literal(w,"len(interface_fixture_raw) == "+I.before.fixture.bytes,"len(interface_fixture_raw) == "+fp.bytes,"whole archived fixture size");
  const wp=seal(w).after.pin;
  function steps(text){const a=[...text.matchAll(/^      - name: ([^\n]*)\n/gm)];return a.map((m,i)=>({name:m[1],source:text.slice(m.index,i+1<a.length?a[i+1].index:text.length)}));}
  const oldSteps=steps(B.workflow),newSteps=steps(w.source);
  need(oldSteps.length===newSteps.length&&newSteps.length===49,"all49 complete native workflow steps");
  const stepRows=[];
  for(let i=0;i<oldSteps.length;i++){need(oldSteps[i].name===newSteps[i].name,"unchanged native step name and order "+i);const same=oldSteps[i].source===newSteps[i].source;stepRows.push({ordinal:i+1,name:oldSteps[i].name,byte_identical:same,before:ident(oldSteps[i].source),after:ident(newSteps[i].source)});}
  need(stepRows.filter(x=>x.byte_identical).length===44,"44 complete workflow steps remain byte-identical");
  const pathList=text=>text.slice(text.indexOf("    paths:\n"),text.indexOf("  workflow_dispatch:")).split("\n").filter(l=>l.startsWith("      - ")).map(l=>l.slice(8));
  const oldPaths=pathList(B.workflow),newPaths=pathList(w.source);
  const expectedPaths=oldPaths.map(x=>[F.source_construction.path,F.source_constructor.path,F.source_constructor_input.path].includes(x)?replacementPins.get(x).path:x).concat([I.source.component.path,I.source.unit49.path]);
  need(equal([...newPaths].sort(),[...expectedPaths].sort())&&new Set(newPaths).size===newPaths.length,"only actual three path replacements and two new exact triggers");
  for(const p of ff.files)need(newPaths.includes(p.path),"actual complete dependency is an exact trigger "+p.path);
  for(const p of [pp,bp,ap,cp,rcp,fp])need(!w.source.includes(I.before[Object.keys(records).find(k=>records[k].after.pin.path===p.path)]?.sha256||"__NO_OLD_IDENTITY__"),"no stale changed workflow identity "+p.path);
  need(U.driver.includes('controls_pin=I["programs"]["source_controls"]')&&U.driver.includes('controls=adapter.module')&&U.driver.includes('len(controlled["checks"])==26'),"unchanged actual driver still executes original26");
  need(records.prepare.after.source.includes('replacements = {row["name"]:row for row in component["changed_functions"]}')&&records.prepare.after.source.includes('raw = bind(row["after"])')&&records.prepare.after.source.includes('candidate_definitions[name] == edit["after"]["source"].encode("utf-8")'),"new exact root-release body consumed by unchanged complete SOURCE reader path");
  need(records.prepare.after.source.includes('set(replacements) == {"halfgraph2914_previous_tensor_row_release", "sd_permute_tensor", "to_command"}')&&records.prepare.after.source.includes('len(inverses) == 64')&&records.prepare.after.source.includes('structural.check_function(name, body)')&&records.prepare.after.source.includes('typed.scoped_calls(modules)'),"new three-function preparation retains64 inverses and original typed SSA structure gates");
  need(records.admission.after.source.includes('typed_permute_application_qualified=False')&&records.candidate.after.source.includes('self._proof["typed_permute_application_qualified"] is False'),"application qualification remains false on all loading paths");
  need(!U.gate.includes("45299")&&!U.driver.includes("45299"),"unchanged gate and actual driver have no stale all-call literals");
  need(equal(ff.native_tools,F.native_tools)&&equal(ff.fixed_reference,F.fixed_reference)&&equal(ff.private_boundary,F.private_boundary)&&equal(ff.native_observer,F.native_observer),"original tools reference private boundary and Owner observation contracts");
  const production=complete.map(x=>x.after.pin);
  return {schema:"heptatorch.typed-permute.root-release.complete-consumer-cascade-return.v1",status:"PASS_COMPLETE_LITERAL_SOURCE_IDENTITY_CASCADE_ONLY",
    complete_inputs:inputs,complete_production:complete,production_files:production,
    complete_workflow_steps:stepRows,complete_before_fixture:I.before.fixture,complete_after_fixture:fp,
    source_layers:{original26:{program:I.unchanged.source_checker,component:I.unchanged.original_component,complete_fixed_inputs:sourcePins,logic_changed:false},
      new_full_SOURCE:{component:I.source.component,constructor:I.source.constructor,input:I.source.constructor_input,complete_return:I.source.construction,checked:S.checked,main:S.main,probe:S.probe,candidate_source:S.candidate_source,actual_execution_of_constructor_in_this_cascade:false}},
    original_actual_population:{paired_cases_per_cold:70,native_controls_per_cold:15,empty_proofs_per_cold:16,comparisons:140,per_child_timeout_seconds:600},
    complete_candidate_only_load_inverse:{before:I.unchanged.base_runtime,after:cp,component:rcp,qualifier:ap,whole_inverse:true,other_Runtime_Tensor_Session_Journal_unchanged:true},
    physical_inputs_per_checkout:ff.files.length+1,exact_trigger_paths:newPaths,
    candidate_source_publication:null,candidate_source_publication_note:"Pending Root atomic branch publication; the original 88b source-publication field remains in the exact before fixture and full inverse.",
    actual_Hosted_JavaScript:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,
    original_failures_modified:false,qualification_granted:false,ref_mutations:0,
    check_count:checks.length,complete_checks:checks};
}
