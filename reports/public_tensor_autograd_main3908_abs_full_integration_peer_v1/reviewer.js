function reviewCompleteAbsIntegration(input,U,UTF8,G) {
"use strict";
const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/";
const W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
const checks=[],identities=[],edits=[],findings=[];
function need(ok,label,detail){if(!ok){const e=new Error("ABS_COMPLETE_SOURCE_PEER: "+label);e.source_detail=detail;throw e;}checks.push({label,status:"PASS",...(detail===undefined?{}:{detail})});}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function pin(raw){return {blob_sha:G.gitBlob(UTF8.encode(raw)),...U.identity(raw)};}
function bare(p){return {bytes:p.bytes,sha256:p.sha256};}
function bind(raw,expected,label){need(typeof raw==="string",label+": complete text");const got=pin(raw);need(got.blob_sha===expected.blob_sha&&got.bytes===expected.bytes&&got.sha256===expected.sha256,label+": whole Git/UTF8 bytes/SHA",got);identities.push({label,...got});return got;}
function exact(a,b,label){need(a===b,label,typeof a==="string"?{bytes:UTF8.encode(a).length}:undefined);}
function unchangedKeys(old,now,allowed,label){need(Object.keys(old).every(k=>k in now),label+": no lost keys");for(const k of Object.keys(now))if(!allowed.includes(k))need(same(old[k],now[k]),label+": "+k+" exact");}
function fn(raw,name){const re=new RegExp("^def "+name+"\\(","gm"),ms=Array.from(raw.matchAll(re));need(ms.length===1,"unique module function "+name);const start=ms[0].index,tailAt=raw.indexOf("\n",start)+1,tail=raw.slice(tailAt),m=/^\S/m.exec(tail);return raw.slice(start,m?tailAt+m.index:raw.length).replace(/\n+$/,"")+"\n";}
function fragment(raw,first,last,label){const a=raw.indexOf(first),b=raw.indexOf(last,a+first.length);need(a>=0&&b>a&&raw.indexOf(first,a+1)===-1,label+": unique exact span");return raw.slice(a,b);}
function includes(raw,text,label){need(raw.includes(text),label);}
function uniqueLine(raw,prefix,label){const rows=raw.split("\n").filter(s=>s.startsWith(prefix));need(rows.length===1,label+": one complete line");return rows[0];}
function tokensArray(raw,key){const header='  "'+key+'": [';const h=raw.indexOf(header);need(h>=0&&raw.indexOf(header,h+1)<0,"unique raw array "+key);let i=h+header.length,items=[];while(true){while(/\s/.test(raw[i]))i++;if(raw[i]==="]")return items;const start=i;let depth=0,str=false,esc=false;for(;i<raw.length;i++){const c=raw[i];if(str){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')str=false;continue;}if(c==='"'){str=true;continue;}if(c==="{"||c==="[")depth++;else if(c==="}"||c==="]"){if(depth===0)break;depth--;}if(depth===0&&(c===","||c==="]"))break;}need(i<raw.length,"complete raw array item "+key);const item=raw.slice(start,i).trim();need(item.length>0,"nonempty raw array item "+key);items.push(item);if(raw[i]===","){i++;continue;}need(raw[i]==="]","complete array close "+key);return items;}}
const I=JSON.parse(input.inputMap),ready=JSON.parse(input.ready),roster=JSON.parse(input.roster),before=input.before,after=input.after;
need(ready.required_parent_publication==="d2483b26bc80905706ffb50e7162298ec818d5f7","exact published warning parent");
need(ready.required_neg_publication==="536caffa5d1ca10e1e19f432e3444b4488d64042","exact published Neg parent");
need(Object.keys(I.complete_production_sources).length===25,"complete 25 production paths");
need(same(Object.keys(after).sort(),Object.keys(I.complete_production_sources).sort()),"all and only 25 whole afterimages");
for(const [p,v]of Object.entries(I.complete_production_sources))bind(after[p],v,"after:"+p);
for(const [p,v]of Object.entries(I.complete_parent_sources))if(p!==N+"source-derivations.json")bind(before[p],v,"before:"+p);
bind(input.phaseA,I.complete_expected_phase_A_result,"complete phase A derivation record");
bind(input.metadataManifest,I.complete_metadata_derivations_storage,"metadata ledger manifest");
need(same(U.identity(input.metadata),JSON.parse(input.metadataManifest).whole),"complete metadata ledger whole identity");
const A=JSON.parse(input.phaseA),M=JSON.parse(input.metadata);

need(Object.keys(A.complete_file_derivations).length===15&&Object.keys(M.complete_file_derivations).length===8,"15 code and eight metadata beforeimage records");
const all={...A.complete_file_derivations,...M.complete_file_derivations};
need(Object.keys(all).length===23,"all 23 modified existing paths distinct");
let editCount=0;
for(const [p,d]of Object.entries(all)){
 const now=after[p];let old=before[p];
 if(p===N+"source-derivations.json"){
  old=now;
  for(const e of [...d.complete_edits].reverse()){need(old.slice(e.offset,e.offset+e.after.length)===e.after,"lineage whole inverse coordinate "+e.label);old=old.slice(0,e.offset)+e.before+old.slice(e.offset+e.after.length);}
  bind(old,I.complete_parent_sources[p],"original full lineage recovered by exact inverse");before[p]=old;
 }
 need(same(U.identity(old),d.parent_identity)&&same(U.identity(now),d.current_identity),"full derivation identities:"+p);
 if("complete_parent"in d){exact(d.complete_parent,old,"independent complete beforeimage:"+p);exact(d.complete_current,now,"independent complete afterimage:"+p);}
 let value=old;
 for(const [i,e]of d.complete_edits.entries()){
  need(Number.isSafeInteger(e.offset)&&e.offset>=0&&typeof e.before==="string"&&typeof e.after==="string","typed source edit:"+p+":"+i);
  need(value.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward coordinate:"+p+":"+i);
  value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);
  edits.push({path:p,index:i,label:e.label,UTF16_offset:e.offset,before:U.identity(e.before),after:U.identity(e.after)});editCount++;
 }
 exact(value,now,"whole forward:"+p);
 for(const [i,e]of [...d.complete_edits].reverse().entries()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"exact reverse coordinate:"+p+":"+i);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
 exact(value,old,"whole reverse:"+p);
}
need(editCount===58,"all 58 edits forward and inverse");
const newPaths=Object.keys(after).filter(p=>!(p in I.complete_parent_sources)).sort();
need(same(newPaths,[T+"abs_source.py",N+"abs-extension.json"].sort()),"only two newly introduced production files");
for(const [p,s]of Object.entries(A.files))exact(s,after[p],"phase A complete current file:"+p);
need(Object.keys(A.files).length===17,"all 17 phase A outputs bound");
for(const key of ["native_executed","Torch_executed","CPython_executed","refs_written"])need(A[key]===false,"author code derivation preserves source-only:"+key);
const fixtureRaw=after[T+"autograd-fixtures.json"],parentFixtureRaw=before[T+"autograd-fixtures.json"];
exact(fixtureRaw,after[R+"fixtures.json"],"same complete native/reference fixture");
exact(parentFixtureRaw,before[R+"fixtures.json"],"same complete parent native/reference fixture");
const fixture=JSON.parse(fixtureRaw),parentFixture=JSON.parse(parentFixtureRaw);
const oldCases=tokensArray(parentFixtureRaw,"cases"),newCases=tokensArray(fixtureRaw,"cases");
need(oldCases.length===40&&newCases.length===48,"40 original plus eight appended raw case objects");
for(let i=0;i<40;i++)exact(newCases[i],oldCases[i],"all original number/string tokens unchanged in case "+i);
const oldHosts=tokensArray(parentFixtureRaw,"host_rejections"),newHosts=tokensArray(fixtureRaw,"host_rejections");
need(oldHosts.length===18&&newHosts.length===20,"18 original plus two host-only refusals");
for(let i=0;i<18;i++)exact(newHosts[i],oldHosts[i],"original host-only boundary "+i+" raw equality");
unchangedKeys(parentFixture,fixture,["cases","host_rejections","absolute_value_extension"],"all original fixture metadata");
const actions=fixture.cases.flatMap(c=>c.actions),added=fixture.cases.slice(40).flatMap(c=>c.actions);
const captures=actions.filter(a=>a.expected!==undefined&&a.expected!==null).length+2;
need(captures===334&&added.filter(a=>a.expected!==undefined&&a.expected!==null).length===57,"332 fixture captures plus two preserved lifetime captures; 57 appended");
const gradActions=actions.filter(a=>a.op==="grad");
const refusals=actions.filter(a=>a.native_status!==undefined);
need(actions.length===608&&added.length===100,"complete 608 actions and 100 appended actions");
need(gradActions.length===113&&added.filter(a=>a.op==="grad").length===18,"all 113 real gradient reads include 18 new reads");
need(same(refusals.map(a=>a.native_status),[5,2,5,2,2,10]),"six original specific native statuses unchanged");
need(same(refusals,parentFixture.cases.flatMap(c=>c.actions).filter(a=>a.native_status!==undefined)),"complete six refusal action objects retained");
need(fixture.host_rejections.slice(-2).every(x=>x.type==="RuntimeError")&&same(fixture.host_rejections.slice(-2).map(x=>x.name),["closed_abs_method","closed_abs_operator"]),"two new closed-abs host boundaries");
bind(input.baseline,I.complete_baseline,"complete unchanged eight-case baseline");
need(JSON.parse(input.baseline).cases.length===8,"all original eight baseline fixtures");

const ref=JSON.parse(after[R+"source-contract.json"]),oldRef=JSON.parse(before[R+"source-contract.json"]);
const pkg=JSON.parse(after[N+"package-contract.json"]),oldPkg=JSON.parse(before[N+"package-contract.json"]);
const c=JSON.parse(after[N+"contract.json"]),oldC=JSON.parse(before[N+"contract.json"]);
const profilePath=N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json";
const profile=JSON.parse(after[profilePath]),oldProfile=JSON.parse(before[profilePath]);
const fxid=U.identity(fixtureRaw),refid=U.identity(after[R+"source-contract.json"]);
need(same(ref.fixture,fxid)&&same(c.autograd_fixture,fxid),"native and reference contracts bind complete fixture");
need(same(c.reference_contract,refid)&&same(c.planned_reference.reference_contract,refid),"complete reference contract in both native consumers");
need(same(c.source_derivations,U.identity(after[N+"source-derivations.json"])),"whole reconstructed lineage bound by native contract");
need(same(ref.finite_population,{cases:48,actions:608,captures:334,semantic_refusals:6,native_host_only_boundaries:20}),"reference planned population exactly derives from complete fixture");
need(c.planned_finite_application.autograd_cases_per_side===48&&c.planned_finite_application.fixture_actions_per_side===608&&c.planned_finite_application.public_captures_per_side===334&&c.planned_finite_application.host_only_rejections_per_side===20,"native per-image population matches complete fixture");
need(c.planned_finite_application.appended_cases_per_side===32&&c.planned_original_baseline.math_fixtures_per_side===8,"all original16 plus32 appended; baseline8 separate");
need(c.planned_reference.complete_cases===48&&c.planned_reference.complete_actions===608&&c.planned_reference.complete_captures===334,"full reference population in final join");
unchangedKeys(oldRef,ref,["fixture","complete_reference_files","finite_population","absolute_value_extension"],"reference fixed Torch/process/numeric/warning contracts");
unchangedKeys(oldPkg,pkg,["installed_package","planned_captures_per_image","application_gate_status","planned_total_cases","planned_total_actions","absolute_value_extension"],"package original obligations");
unchangedKeys(oldC,c,["production_files","installed_package","planned_finite_application","autograd_fixture","reference_contract","source_derivations","planned_reference","canonical_publication_scope","negation_extension","local_gradient_warning_observation","absolute_value_extension"],"main source/Owner/resources/native/dtype/original gates");
for(const [p,v]of Object.entries(c.production_files)){
 if(p in after)need(same(v,U.identity(after[p])),"whole production contract pin:"+p);
 else need(same(v,oldC.production_files[p]),"unchanged production contract pin:"+p);
}
need(Object.keys(c.production_files).length===Object.keys(oldC.production_files).length+2,"production contract adds only abs source and extension");
for(const [p,v]of Object.entries(ref.complete_reference_files)){
 const s=after[p]??before[p];need(typeof s==="string","whole reference file available:"+p);
 need(same(v,U.identity(s)),"entire reference file pin:"+p);
}
need(same(Object.keys(ref.complete_reference_files),Object.keys(oldRef.complete_reference_files)),"complete reference six-file population preserved");
need(same(Object.keys(pkg.installed_package),Object.keys(oldPkg.installed_package))&&Object.keys(pkg.installed_package).length===pkg.installed_files&&pkg.installed_files===11,"all eleven installed package paths");
for(const [rel,p]of Object.entries(pkg.installed_package)){
 const path=N+"package/"+rel;
 need(same(p,c.installed_package[rel])&&same(p,c.production_files[path]),"installed/package/main contract agree:"+rel);
 if(path in after)need(same(p,U.identity(after[path])),"whole changed installed file:"+rel);
 else need(same(p,oldPkg.installed_package[rel]),"all original helper identity unchanged:"+rel);
}
need(pkg.planned_total_cases===48&&pkg.planned_total_actions===608&&pkg.planned_captures_per_image===334,"installed package planned48/608/334");
need(same(c.local_gradient_warning_observation.policy,oldC.local_gradient_warning_observation.policy)&&same(c.local_gradient_warning_observation.source_controls,oldC.local_gradient_warning_observation.source_controls),"unchanged complete warning policy and control identity");
unchangedKeys(oldC.local_gradient_warning_observation,c.local_gradient_warning_observation,["reference_contract"],"warning scope retains historical40 identity and original failed run");
need(same(c.local_gradient_warning_observation.reference_contract,refid),"warning consumer pins complete new reference contract");
need(c.local_gradient_warning_observation.policy.original_default_filter_printed_warnings===1&&c.local_gradient_warning_observation.policy.original_failed_reference_qualification_preserved===true,"original one-print failure preserved, not reclassified");

for(const p of [R+"reference.py",R+"read.py"]){
 exact(fragment(before[p],"GRADIENT_ACCESS_SCHEMA = ","def verify_gradient_access","old warning constants"),fragment(after[p],"GRADIENT_ACCESS_SCHEMA = ","def verify_gradient_access","new warning constants"),"whole warning schema/message/policy unchanged:"+p);
 exact(fn(before[p],"verify_gradient_access"),fn(after[p],"verify_gradient_access"),"complete exact warning admission function unchanged:"+p);
 exact(fn(before[p],"expected_binary"),fn(after[p],"expected_binary"),"signed zero helper retains exact raw expected bits:"+p);
}
exact(fn(before[R+"reference.py"],"observed_gradient"),fn(after[R+"reference.py"],"observed_gradient"),"complete original local real-grad capture and filter restoration");
exact(fn(before[R+"read.py"],"read_gradient_access"),fn(after[R+"read.py"],"read_gradient_access"),"complete original warning/lifetime provenance reader");
exact(fn(after[R+"reference.py"],"verify_gradient_access"),fn(after[R+"read.py"],"verify_gradient_access"),"observer and pure reader use identical full warning predicate");
for(const p of [T+"observe.py",T+"readback.py"])exact(fn(before[p],"expected_binary"),fn(after[p],"expected_binary"),"native expected binary32 zero signs unchanged:"+p);
const warning=before[R+"warning_controls.py"];
bind(warning,I.complete_parent_sources[R+"warning_controls.py"],"unchanged complete warning controls");
need(U.identity(warning).bytes===14030&&same(U.identity(warning),ref.complete_reference_files[R+"warning_controls.py"]),"all 14030 original warning-control bytes");
const commonPin=U.identity(after[R+"common.py"]).sha256;
for(const p of [R+"reference.py",R+"read.py",R+"run.py"])includes(after[p],commonPin,"exact whole common pin in "+p);
exact(before[R+"run.py"].replace(U.identity(before[R+"common.py"]).sha256,commonPin),after[R+"run.py"],"entire supervisor, interpreter, stdout/stderr custody and budgets differ only by common pin");
const observationBranch='elif op == "abs":';
for(const p of [T+"observe.py",R+"reference.py"])includes(after[p],observationBranch,"explicit real abs operation:"+p);
includes(after[R+"reference.py"],'value = (abs(objects[action["input"]]) if action["method"] == "operator"\n                         else objects[action["input"]].abs())',"both abs methods use fixed Torch public API");
includes(after[T+"readback.py"],'record = cursor.take((3, 26, roles[action["input"]]), label)',"wire reader consumes actual public3/op26 and same input handle");
includes(after[T+"readback.py"],'len(captures) == len(expected_raw_captures) == 334',"all334 native full captures");
includes(after[R+"read.py"],'len(captures) == report["complete_captures"] == 334',"all334 reference full captures");
includes(after[T+"qualify.py"],'current["actual_complete_math_cases"] == 96 and current["actual_fixture_actions"] == 1216',"actual both-image case/actions census in admission");
includes(after[T+"qualify.py"],'current["actual_public_observations"] == 668 and current["actual_native_refusals"] == 12',"actual both-image complete captures and original refusals");
includes(after[T+"qualify.py"],'original_baseline_cases=16, autograd_cases=96, original_reference_predicates=11',"final output preserves distinct baseline and all eleven Torch predicates");
for(const p of [T+"source_lineage.py",T+"neg_source.py"]){
 const names=[...before[p].matchAll(/^def ([a-zA-Z_][a-zA-Z0-9_]*)\(/gm)].map(m=>m[1]).filter(n=>n!=="bind");
 for(const n of names)exact(fn(before[p],n),fn(after[p],n),"whole historical helper unchanged:"+p+":"+n);
}
includes(after[T+"source_lineage.py"],'c.need(sites == 326 and getw["current_body"] == getw["original_body"],',"all326 substitutions and whole original getw body kept");
includes(after[T+"source_lineage.py"],'*, negation=None, absolute=None):',"explicit source lineage layer interface");
for(const p of [T+"check.py",T+"getw_source_controls.py"]){
 const s=after[p],a=s.indexOf("absolute = abs_guard.bind("),b=s.indexOf("negation = neg_guard.bind(");
 need(a>=0&&b>a,"actual complete abs layer precedes Neg layer:"+p);
 includes(s,"absolute=absolute)","exact verified abs object passed to historical layers:"+p);
 includes(s,"negation=negation, absolute=absolute)","exact two layer arguments supplied to full lineage:"+p);
}
const gc=after[T+"getw_source_controls.py"];
const rejectNames=[...gc.matchAll(/^\s+reject\("([^"]+)"/gm)].map(m=>m[1]);
const oldRejectNames=[...before[T+"getw_source_controls.py"].matchAll(/^\s+reject\("([^"]+)"/gm)].map(m=>m[1]);
need(rejectNames.length===9&&same(rejectNames,oldRejectNames),"all nine original named getw refusals retained");
includes(gc,'name="original_selected_lookup_reproduces_KeyError"',"original real missing-selected-provider failure preserved");
includes(gc,'name="complete_actual_fixed_lineage_accepts"',"complete provider positive source branch retained");
includes(gc,'sum(len(item["replacements"]) for item in inverse) == 325',"specific single missing326 site refusal stays targeted");
need((gc.match(/negation=negation, absolute=absolute\)/g)||[]).length===2,"both positive and325-negative getw binding receive exact layers");

const lineage=JSON.parse(after[N+"source-derivations.json"]),oldLineage=JSON.parse(before[N+"source-derivations.json"]);
exact(lineage.complete_parent_source_derivations,oldLineage.complete_parent_source_derivations,"entire historical21 derivations and journal composition retained");
need(same(U.identity(lineage.complete_parent_source_derivations),lineage.parent_source_derivations_identity),"historical entire source lineage identity");
need(lineage.complete_parent_source_derivations.includes('"complete_journal_composition"'),"historical full journal object remains inside original raw");
unchangedKeys(oldLineage,lineage,["current3908_integration","negation_extension","absolute_value_extension"],"whole original lineage and warning history");
unchangedKeys(oldLineage.current3908_integration,lineage.current3908_integration,["complete_file_rebindings"],"current3908 old core/ABI/matmul/full fixture obligations");
const oldRows=oldLineage.current3908_integration.complete_file_rebindings,newRows=lineage.current3908_integration.complete_file_rebindings;
need(Object.keys(oldRows).length===21&&same(Object.keys(oldRows),Object.keys(newRows)),"all21 original history names and order retained");
const history=[];
for(const [historicalPath,row]of Object.entries(newRows)){
 const old=oldRows[historicalPath],p=row.path;
 exact(row.complete_parent,old.complete_parent,"history whole first ancestor:"+historicalPath);
 need(same(row.parent_identity,old.parent_identity)&&same(U.identity(row.complete_parent),row.parent_identity),"history complete ancestor hash:"+historicalPath);
 need(same(U.identity(row.complete_current),row.current_identity),"history complete new body hash:"+p);
 let value=row.complete_parent;
 for(const [i,e]of row.complete_edits.entries()){need(value.slice(e.offset,e.offset+e.before.length)===e.before,"history exact forward:"+p+":"+i);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}
 exact(value,row.complete_current,"history whole final forward:"+p);
 for(const [i,e]of [...row.complete_edits].reverse().entries()){need(value.slice(e.offset,e.offset+e.after.length)===e.after,"history exact reverse:"+p+":"+i);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
 exact(value,row.complete_parent,"history whole reverse:"+p);
 const changed=row.complete_current!==old.complete_current;
 if(changed){
  need(p in after&&p in before&&p in A.complete_file_derivations,"changed history is a complete current production path:"+p);
  exact(old.complete_current,before[p],"history starts at independently read warning beforeimage:"+p);
  exact(row.complete_current,after[p],"history ends at independently read abs afterimage:"+p);
  need(same(row.complete_edits.slice(0,old.complete_edits.length),old.complete_edits),"complete old edit prefix preserved:"+p);
  need(same(row.complete_edits.slice(old.complete_edits.length),A.complete_file_derivations[p].complete_edits),"exact added edit sequence matches current full derivation:"+p);
 }else need(same(row,old),"entire unaffected history record:"+p);
 history.push({historical_path:historicalPath,current_path:p,changed,parent:row.parent_identity,current:row.current_identity,old_edit_count:old.complete_edits.length,new_edit_count:row.complete_edits.length});
}
need(history.filter(x=>x.changed).length===12,"exact twelve changed and nine unchanged history rows");
need(same(lineage.absolute_value_extension.exact_warning_parent_lineage,U.identity(before[N+"source-derivations.json"])),"abs history binds entire warning parent");
need(lineage.absolute_value_extension.explicit_verified_beforeimages===true&&lineage.absolute_value_extension.changed_current_history_rows===12,"explicit complete layer source scope");
need(same(lineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation),"whole prior warning observations and source pins unmodified");
need(same(lineage.negation_extension.previous_source_checker,oldLineage.negation_extension.source_checker)&&same(lineage.negation_extension.source_checker,U.identity(after[T+"neg_source.py"])),"old and new complete Neg checker identities are separate");

function pinsLine(raw){const matches=[...raw.matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2]));need(matches.length===1,"single full autograd source-pin dictionary");return {whole:matches[0][0],map:JSON.parse(matches[0][2])};}
const wp=pinsLine(before[W]),wn=pinsLine(after[W]);
exact(after[W].replace(wn.whole,wp.whole),before[W],"entire46-step workflow reverse except exact source-pin dictionary");
need(Object.keys(wp.map).length===46&&Object.keys(wn.map).length===48,"main workflow source bindings46 to48 only");
need(same(Object.keys(wn.map).filter(p=>!(p in wp.map)).sort(),newPaths),"workflow adds exactly two abs source paths");
for(const [p,v]of Object.entries(wn.map)){
 if(p in after)need(same(v,U.identity(after[p])),"actual workflow complete new file pin:"+p);
 else need(same(v,wp.map[p]),"actual workflow complete original pin:"+p);
}
const vprefix="          variants = ",vsOld=uniqueLine(before[S],vprefix,"old warning variants"),vsNew=uniqueLine(after[S],vprefix,"new warning variants");
const vo=JSON.parse(vsOld.slice(vprefix.length)),vn=JSON.parse(vsNew.slice(vprefix.length));
exact(after[S].replace(vsNew,vsOld),before[S],"entire three-step warning workflow changes only source dictionary");
need(same(Object.keys(vo),Object.keys(vn))&&Object.keys(vn).length===2,"same two complete reference variants");
need(same(vo.main3777,vn.main3777),"entire original3777 warning variant untouched");
unchangedKeys(vo.main3908,vn.main3908,["pins"],"same current3908 warning commands/namespace");
need(same(Object.keys(vo.main3908.pins),Object.keys(vn.main3908.pins)),"same complete warning source population");
for(const [p,v]of Object.entries(vn.main3908.pins)){
 const path=p.startsWith(R)?p:R+p,raw=after[path]??before[path];
 need(typeof raw==="string"&&same(v,U.identity(raw)),"warning source whole pin:"+path);
}
const mainSteps=after[W].split("\n").filter(s=>/^      - name: /.test(s));
const oldMainSteps=before[W].split("\n").filter(s=>/^      - name: /.test(s));
const warningSteps=after[S].split("\n").filter(s=>/^      - name: /.test(s));
need(mainSteps.length===46&&same(mainSteps,oldMainSteps),"all46 actual unchanged main job steps");
need(warningSteps.length===3&&same(warningSteps,before[S].split("\n").filter(s=>/^      - name: /.test(s))),"all three actual unchanged warning steps");
need(after[W].includes("always()")&&before[W].includes("always()"),"original unconditional complete failure archival unchanged");
bind(input.componentReady,I.complete_component_ready,"existing full component ready");
bind(input.componentRoster,I.complete_component_roster,"existing component evidence roster");
bind(input.warningParentReady,I.complete_warning_parent_ready,"published warning afterimages ready");
const component=JSON.parse(input.componentReady),warningParent=JSON.parse(input.warningParentReady);
bind(input.componentSource,component.complete_selected_HIA_source,"original component selected full HIA source");
const extension=JSON.parse(after[N+"abs-extension.json"]);
need(same(extension.complete_current_HIA_source,JSON.parse(input.componentSource)),"full embedded HIA evidence exactly equals original component source");
need(extension.complete_current_HIA_source.complete_selected_functions.length===92,"all92 original complete selected HIA bodies retained");
need(extension.complete_current_HIA_source.complete_selected_module_origins.length===21,"all21 whole module origins retained");
need(same(extension.source,c.source)&&same(extension.native,c.native)&&same(extension.Owner,c.Owner),"source/native/Owner exact original identities retained");
need(same(extension.current_API_identity,U.identity(after[N+"package/heptatorch/tensors.py"]))&&same(extension.current_profile_identity,U.identity(after[profilePath]))&&same(extension.current_fixture_identity,fxid),"extension binds all complete actual production afterimages");
for(const row of component.component_afterimages){need(same(row.after,I.complete_production_sources[row.path])&&same(row.before,I.complete_parent_sources[row.path]),"same fully reviewed component before/after:"+row.path);}
for(const row of warningParent.complete_production_files)if(row.path in I.complete_parent_sources)need(row.blob_sha===I.complete_parent_sources[row.path].blob_sha&&same(bare(row),bare(I.complete_parent_sources[row.path])),"exact officially published warning afterimage is integration before:"+row.path);
need(extension.domain.abs_output_becomes_matmul_operand===false&&extension.domain.abs_output_becomes_retain_grad_target===false&&extension.domain.Python_numerical_or_gradient_fallback===false,"no new matmul/retain ownership domain and no Python math fallback");
const installer=Object.values(newRows).find(r=>r.path===N+"install.py").complete_current;
includes(installer,'len(installed) == 11 and not set(installed) & set(before)',"unchanged actual installer accepts exact eleven current files");
need(same(U.identity(installer),c.production_files[N+"install.py"]),"full original installer body matches complete current contract");
need(same(roster.files.filter(r=>r.role==="production").map(r=>r.path).sort(),Object.keys(after).sort()),"publication production roster includes all and only25");
need(roster.files.length===63&&roster.files.filter(r=>r.role==="production").length===25,"63 publication entries preserve25 production plus38 evidence");
for(const row of roster.files.filter(r=>r.role==="production"))need(same({blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256},I.complete_production_sources[row.path]),"whole final publication pin:"+row.path);

for(const p of [N+"contract.json",R+"source-contract.json",N+"package-contract.json"]){
 const o=JSON.parse(after[p]);need(o.full_frontend_qualified===false&&o.canonical_default_changed===false&&o.global_coverage_counts_changed===false,"no actual or global qualification promotion:"+p);
}
for(const flag of ["CPython_executed","native_executed","Torch_executed","archive_decoded","workflow_dispatched","refs_written","numeric_qualified","full_frontend_qualified"])need(ready[flag]===false,"author Ready explicit SOURCE-only:"+flag);
const scope={
 independent_complete_integration_source_review:true,
 production_files:25,modified_existing_paths:23,new_paths:2,exact_source_edits:58,
 full_current_history_rows:21,changed_history_rows:12,unchanged_history_rows:9,
 complete_current_lineage:pin(after[N+"source-derivations.json"]),
 original_warning_lineage:pin(before[N+"source-derivations.json"]),
 lineage_reconstructed_from_9_fixed_fragments:true,metadata_ledger_reconstructed_from_8_fixed_fragments:true,
 direct_large_lineage_fetch:false,complete_original40_fixture_tokens_preserved:true,
 original_baseline_cases:8,current_cases_per_image:48,fixture_actions_per_image:608,captures_per_image:334,
 gradient_actions_per_image:113,original_native_refusals_per_image:6,host_refusals_per_image:20,
 current_full_frame_and_binary32_comparators_preserved:true,original_resource_and_Owner_obligations_preserved:true,
 exact_warning_functions_and_controls_preserved:true,warning_controls:U.identity(warning),
 original_failed_reference_not_reclassified:true,complete_getw326_predicate_and11_controls_preserved:true,
 unchanged_main_workflow_steps:46,unchanged_warning_workflow_steps:3,changed_workflow_logic:false,
 original_component_source_reused_without_repeating_native_math_or_old588:true,
 complete_transitive_HIA_dependency_closure_reproved:false,
 native_executed:false,Torch_executed:false,CPython_executed:false,archive_decoded:false,
 actual_job_logs_read:false,actual_payload_read:false,refs_written:false,
 current_numeric_qualification:false,current_frontend_qualification:false
};
return {schema:"heptatorch.public.abs-complete-integration-independent-source-peer.v1",
 status:"PASS_COMPLETE_ABS_INTEGRATION_SOURCE_ONLY",scope,confirmed_production_defects:findings,
 check_count:checks.length,complete_checks:checks,complete_whole_source_identities:identities,
 complete_58_edit_coordinates_and_fragment_identities:edits,
 complete_21_historical_source_row_bindings:history,
 complete_main_step_names:mainSteps.map(s=>s.slice("      - name: ".length)),
 complete_warning_step_names:warningSteps.map(s=>s.slice("      - name: ".length)),
 required_actual_gate:"Fresh CPython source controls, full native/reference observations and final qualification remain required; no such execution was performed by this peer."};
}