async function reviewSharedUABatchMaterializer(IO, H) {
const ENTRY_INPUT={"path":"continuation/main64_shared_ua_source_cold_v1/binding-v1/review-input.json","blob_sha":"186254e9212c2b9a07772e01ad70b24f15f11b9d","bytes":9009,"sha256":"b2e83e35bba852a70dc1f6b8d8ad56ff2b61e0fe3d6e3c639268e9c8034ca9e7"};
const EXTRA={"definition_parser":{"path":"continuation/main_f32_current86_pool_rank4_v1/review_source.js","blob_sha":"89b4c0281376a77a4e8b98659b19db34934304fe","bytes":34127,"sha256":"4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"},"original_materializer":{"path":"continuation/main64_object_layout_observation_v1/source-binding-v1/materialize_source.py","blob_sha":"8fd82d370e39fbde8b0c017e5bbfa3466d01c230","bytes":23114,"sha256":"b77e4efae2b04af857da8eb279845039a17cd056e69afeab2d9485e388be525f"},"original_Q":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/qualify_two_cold.py","blob_sha":"e21d3993a09a9bbd9452b3072a9cc262a25960fc","bytes":36988,"sha256":"aebaa277db4761ccf980f8d586eed2fed1a80e17eba7d8ecc512876509f0ca8c"},"original_utilities":{"path":"continuation/integrated_root_seed_profile_v1/build.py","blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"},"check_sources_helper":{"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"},"ready":{"path":"continuation/main64_shared_ua_source_cold_v1/binding-v1/READY-bound-source.json","blob_sha":"572ae29be75dafea3f58c02216b6ab211ff7fb4c","bytes":325486,"sha256":"ef272c228bf2ebbc0b93763a8decff89a28b86a9561cac8fc9f31438ad0837de"}};

let checks = 0;
const need = (v, message) => { checks += 1; if (!v) throw new Error(message); };
const normalized = x => Array.isArray(x) ? x.map(normalized) :
  x && typeof x === "object" ? Object.fromEntries(Object.keys(x).sort().map(k => [k, normalized(x[k])])) : x;
const eq = (a,b) => JSON.stringify(normalized(a)) === JSON.stringify(normalized(b));
const same = (a,b,message) => need(eq(a,b), message);
const copy = v => JSON.parse(JSON.stringify(v));
const id3 = p => ({blob_sha:p.blob_sha, bytes:p.bytes, sha256:p.sha256});
const pin4 = p => ({path:p.path, ...id3(p)});
const encode = v => JSON.stringify(v,null,2)+"\n";
const sortPins = a => a.sort((a,b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
const records = [], raws = {}, values = {};
async function whole(role,pin) {
  need(pin && Object.keys(pin).sort().join(",") === "blob_sha,bytes,path,sha256", role+" exact pin fields");
  need(typeof pin.path === "string" && !pin.path.startsWith("/") && pin.path.split("/").every(x => x && x !== "." && x !== ".."), role+" relative path");
  need(Number.isSafeInteger(pin.bytes) && pin.bytes >= 0 && pin.bytes < (1<<20), role+" bounded whole input");
  const raw = await IO.read(pin);
  need(typeof raw === "string", role+" whole UTF8 text");
  same(H.identity(raw),id3(pin),role+" whole three identities");
  raws[role]=raw;
  if(pin.path.endsWith(".json")) values[role]=JSON.parse(raw);
  records.push({role,...pin4(pin)});
  return raw;
}
const RI=JSON.parse(await whole("review_input",ENTRY_INPUT));
same(RI.schema,"heptatorch.shared-ua-batch-materializer.binding-review-input.v1","fixed review-input schema");
const requests=[
 ["binding_derivation",RI.derivation],["preparation_generator",RI.preparation_generator],
 ["actual_generator",RI.actual_generator],
 ...Object.entries(RI.preimages).map(([k,p])=>["before_"+k,p]),
 ...Object.entries(RI.outputs).map(([k,p])=>["after_"+k,p]),
 ...Object.entries(RI.actual_source).map(([k,p])=>["source_"+k,p]),
 ...Object.entries(EXTRA).map(([k,p])=>["extra_"+k,p])
];
for(let start=0;start<requests.length;start+=6){
  const result=await Promise.allSettled(requests.slice(start,start+6).map(([r,p])=>whole(r,p)));
  for(const r of result){if(r.status==="rejected")throw r.reason;}
}
const D=values.binding_derivation, d=D.derived;
same(D.generator_selector_derivation,RI.generator_selector_derivation,"whole selector derivation fixed");
same(D.preparation_generator,RI.preparation_generator,"preparation program pin");
same(D.actual_generator,RI.actual_generator,"actual program pin");
same(d.original_preimages,RI.preimages,"all original preimages fixed");
same(d.actual_source,RI.actual_source_without_manifest,"all SOURCE authority pins");
same(d.actual_manifest,RI.actual_source.manifest,"full SOURCE manifest pin");
const selector=RI.generator_selector_derivation;
same([selector.before,selector.after,selector.count],
 ["python_count:SI.python_count","python_count:SI.python_files",1],"sole authoring selector correction");
need(raws.preparation_generator.split(selector.before).length-1 === 1,"selector unique before");
need(raws.actual_generator.split(selector.after).length-1 === 1,"selector unique after");
need(raws.preparation_generator.replace(selector.before,selector.after) === raws.actual_generator,"generator whole forward");
need(raws.actual_generator.replace(selector.after,selector.before) === raws.preparation_generator,"generator whole inverse");
const parseDefinitions = Function(raws.extra_definition_parser+";return completePythonDefinitions")();
const defs = role => parseDefinitions(raws[role]);
const def = (role,name) => {
 const found=defs(role).filter(x=>x.name===name);need(found.length===1,role+" one whole definition "+name);return found[0].body;
};
const include = (role,name,text) => need(def(role,name).includes(text),role+" "+name+" exact interface clause");
const count = (role,name,text,wanted) => need(def(role,name).split(text).length-1===wanted,role+" "+name+" clause count");
function args(role,name){
 const body=def(role,name);
 const re=new RegExp("(?:^|\\n)[ \\t]*def "+name.split(".").pop()+"\\(([\\s\\S]*?)\\):");
 const match=body.match(re);need(match!==null,role+" "+name+" full header");
 return match[1].split(",").map(x=>x.trim()).filter(Boolean);
}
function jsonConstant(raw,name) {
 const pattern=new RegExp("^"+name+" = ([\\s\\S]*?)(?=\\n[A-Z][A-Z_0-9]* = |\\n\\ndef |\\n\\n@)","m");
 const match=raw.match(pattern);need(match!==null,"constant exists "+name);
 return JSON.parse(match[1].trim());
}
function tupleConstant(raw,name) {
 const match=raw.match(new RegExp("^"+name+" = \\(([\\s\\S]*?)\\)","m"));
 need(match!==null,"tuple exists "+name);
 return JSON.parse("["+match[1].trim().replace(/,\s*$/,"")+"]");
}
function stageConstant(raw){
 const m=raw.match(/^STAGE_ROWS = \(\n([\s\S]*?)\n\)\nBASE_CONV = /m);
 need(m!==null,"complete stage tuple");
 return JSON.parse("["+m[1].trim().replace(/,\s*$/,"")+"]");
}
const programDiff=[];
for(const [kind,oldRole,newRole,changed] of [
 ["batch","before_batch_program","after_batch_program",["require_bound","bind","assemble_value"]],
 ["materializer","before_materializer_program","after_materializer_program",["require_bound","bind","source_contract","parent_source","calculate","run_source","read_source"]]
]){
 const pd=d.programs[kind];
 same(pd.before,RI.preimages[kind+"_program"],kind+" original pin");
 same(pd.after,RI.outputs[kind+"_program"],kind+" actual pin");
 let v=raws[oldRole];
 for(const edit of pd.edits){
  need(typeof edit.before==="string" && edit.before.length>0 && typeof edit.after==="string" && edit.after.length>0 && Number.isSafeInteger(edit.count) && edit.count>0,kind+" complete literal");
  need(v.split(edit.before).length-1===edit.count,kind+" forward unique multiplicity "+edit.label);
  v=v.split(edit.before).join(edit.after);
 }
 need(v===raws[newRole],kind+" complete forward byte equality");
 for(const edit of pd.edits.slice().reverse()){
  need(v.split(edit.after).length-1===edit.count,kind+" inverse exact multiplicity "+edit.label);
  v=v.split(edit.after).join(edit.before);
 }
 need(v===raws[oldRole],kind+" complete inverse byte equality");
 const before=defs(oldRole), after=defs(newRole);
 same(before.map(x=>x.name),after.map(x=>x.name),kind+" full definition inventory");
 const altered=before.filter((x,i)=>x.body!==after[i].body).map(x=>x.name);
 same(altered,changed,kind+" exact changed definition set");
 const facts={preserved:[],changed:[],all_definitions:before.length};
 before.forEach((x,i)=>{
  const row={name:x.name,before:H.identity(x.body),after:H.identity(after[i].body)};
  facts[x.body===after[i].body?"preserved":"changed"].push(row);
 });
 same(facts,pd.definitions,kind+" complete claimed function map");
 programDiff.push({kind,original:pd.before,actual:pd.after,literal_groups:pd.edits.length,
  literal_occurrences:pd.edits.reduce((n,e)=>n+e.count,0),whole_forward_equal:true,
  whole_inverse_equal:true,...facts});
}
same(programDiff.map(x=>[x.literal_groups,x.literal_occurrences,x.all_definitions]),[[15,15,18],[21,27,15]],"exact program edit census");
function fieldAt(o,path){return path.slice(0,-1).reduce((x,k)=>x[k],o);}
const inputDiff=[];
for(const kind of ["batch","materializer","object"]){
 const original=values["before_"+kind+"_input"], actual=values["after_"+kind+"_input"];
 const delta=d.inputs[kind];
 same(delta.before,RI.preimages[kind+"_input"],kind+" input preimage");
 same(delta.after,RI.outputs[kind+"_input"],kind+" actual input");
 const forward=copy(original),reverse=copy(actual),fields=delta.difference.fields,files=delta.difference.files;
 for(const e of fields){
  need(Array.isArray(e.path)&&e.path.length>0,kind+" complete field path");
  const o=fieldAt(forward,e.path),k=e.path[e.path.length-1];
  same(o[k],e.before,kind+" old field "+e.path.join("."));
  o[k]=copy(e.after);
 }
 if(files){
  const map=new Map(forward.files.map(p=>[p.path,p]));
  for(const p of files.removed){same(map.get(p.path),p,kind+" removed whole pin");map.delete(p.path);}
  need(files.replaced.length===0,kind+" no same-path replacement");
  for(const p of files.added){need(!map.has(p.path),kind+" new explicit path");map.set(p.path,p);}
  forward.files=sortPins([...map.values()].map(pin4));
  const aMap=new Map(actual.files.map(p=>[p.path,p]));
  for(const p of files.unchanged){
   same(original.files.find(q=>q.path===p.path),p,kind+" unchanged original identity");
   same(aMap.get(p.path),p,kind+" unchanged actual identity");
  }
 }
 same(forward,actual,kind+" entire input forward values");
 for(const e of fields.slice().reverse()){
  const o=fieldAt(reverse,e.path),k=e.path[e.path.length-1];
  same(o[k],e.after,kind+" inverse field "+e.path.join("."));o[k]=copy(e.before);
 }
 if(files){
  const map=new Map(reverse.files.map(p=>[p.path,p]));
  for(const p of files.added){same(map.get(p.path),p,kind+" inverse remove pin");map.delete(p.path);}
  for(const p of files.removed){need(!map.has(p.path),kind+" inverse restore explicit path");map.set(p.path,p);}
  const formats=new Map([...files.unchanged,...files.removed].map(p=>[p.path,p]));
  reverse.files=sortPins([...map.values()].map(p=>{
   same(p,formats.get(p.path),kind+" complete original descriptor representation");
   return copy(formats.get(p.path));
  }));
 }
 same(reverse,original,kind+" entire input inverse values");
 need(encode(forward)===raws["after_"+kind+"_input"],kind+" forward complete encoded bytes");
 need(encode(reverse)===raws["before_"+kind+"_input"],kind+" inverse complete encoded bytes");
 inputDiff.push({kind,fields:fields.map(e=>e.path),whole_forward_equal:true,whole_inverse_equal:true,
  files:files?{removed:files.removed,added:files.added,unchanged_count:files.unchanged.length,replaced_count:0}:null});
}

const BI0=values.before_batch_input, BI=values.after_batch_input;
const MI0=values.before_materializer_input, MI=values.after_materializer_input;
const M00=values.before_original_materializer_input, OI0=values.before_object_input, OI=values.after_object_input;
const SI=values.source_input, SD=values.source_derivation, SR=values.source_ready, SM=values.source_manifest;
const actualAuthority=RI.actual_source_without_manifest;
const BUILDER="tools/current_runtime/build.py", SOURCE="tools/current_runtime/source/";
const MANIFEST=SOURCE+"manifest.json", RUNTIME=SOURCE+"runtime.hepta";
const expectedNames=["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round","shared-ua-entry"];
const expectedBase=["main-recovery","source","client","adamw","fourteen","conv"];
same(stageConstant(raws.after_batch_program),BI.stage_rows,"whole Python stage tuple equals entire input");
same(stageConstant(raws.before_batch_program),BI0.stage_rows,"whole old stage tuple equals original input");
same(BI.stage_rows.slice(0,8),BI0.stage_rows,"all eight original rows unchanged and ordered");
same(BI.stage_rows.map(r=>r.name),expectedNames,"nine ordered physical SOURCE roots");
same(tupleConstant(raws.after_batch_program,"NAMES"),expectedNames,"actual Batch root tuple");
same(tupleConstant(raws.after_materializer_program,"STAGE_NAMES"),expectedNames,"actual M root tuple");
same(tupleConstant(raws.after_batch_program,"BASE_DIRS"),expectedBase,"actual six base roots");
same(tupleConstant(raws.after_materializer_program,"BASE_DIRS"),expectedBase,"actual M six base roots");
same(BI.base_conv,BI0.base_conv,"unchanged complete Conv binding");
same(jsonConstant(raws.after_batch_program,"BASE_CONV"),BI.base_conv,"actual full Conv tuple");
same(BI.stage_rows[8],{
 name:"shared-ua-entry",program:actualAuthority.program,input:actualAuthority.input,ready:actualAuthority.ready,
 profile:SI.profile,read_status:"PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"
},"actual SOURCE ninth row");
same(SI.parent_program,BI.stage_rows[7].program,"true SOURCE parent is retained closed-round row");
same(SI.parent_input,BI.stage_rows[7].input,"true SOURCE parent input");
same(SI.parent_ready,BI.stage_rows[7].ready,"true SOURCE parent READY");
for(const [constant,key] of [["PARENT","program"],["PARENT_INPUT","input"],["PARENT_READY","ready"]])
 same(jsonConstant(raws.source_program,constant),BI.stage_rows[7][key],"actual SOURCE header "+constant);
same(jsonConstant(raws.source_program,"PROFILE"),BI.stage_rows[8].profile,"true SOURCE profile");
const rowRequests=BI.stage_rows.slice(0,8).map((r,i)=>["stage_program_"+i,r.program]);
rowRequests.push(["base_conv_program",BI.base_conv.program]);
for(let start=0;start<rowRequests.length;start+=6){
 const result=await Promise.allSettled(rowRequests.slice(start,start+6).map(([r,p])=>whole(r,p)));
 for(const r of result){if(r.status==="rejected")throw r.reason;}
}
const stageSignatures=[];
for(let i=0;i<9;i++){
 const role=i===8?"source_program":"stage_program_"+i,row=BI.stage_rows[i];
 const read=args(role,"read_source"),run=args(role,"run_source");
 need(read.length===13+i && run.length===13+i,"actual stage positional arity "+i);
 same(read,run,"actual run/read positional order "+i);
 same(jsonConstant(raws[role],"PROFILE"),row.profile,"actual stage profile "+i);
 same(jsonConstant(raws[role],"PARENT"),i?BI.stage_rows[i-1].program:BI.base_conv.program,"actual adjacent parent program "+i);
 same(jsonConstant(raws[role],"PARENT_INPUT"),i?BI.stage_rows[i-1].input:BI.base_conv.input,"actual adjacent parent input "+i);
 include(role,"read_source",row.read_status);
 stageSignatures.push({index:i,name:row.name,program:row.program,run_and_read_parameters:read,argument_count:read.length});
}
need(args("base_conv_program","read_source").length===12,"original full Conv SOURCE twelve arguments");
same(d.stage_arguments,stageSignatures.map(r=>r.argument_count),"all actual stage argument counts");
same(d.stage_order,expectedNames,"derivation ordered stage table");
same(args("after_batch_program","bind"),["repository","input_path","input_sha256"],"Batch three-argument bind");
same(args("after_batch_program","run_source"),["bound","scope","output"],"Batch three-argument run");
same(args("after_batch_program","read_source"),["bound","scope","output"],"Batch three-argument read");
include("after_batch_program","bind","return root, R, I, input_fact, tuple(stages)");
include("after_batch_program","bind","current_binding[2] is R");
include("after_batch_program","bind","S, current_binding = current_binding[1], current_binding[3]");
include("source_program","bind","R = closed_round_binding[2]");
include("source_program","bind","return root, P, R, closed_round_binding, I, input_fact");
same(args("after_materializer_program","bind"),["repository","input_path","input_sha256","retained_root"],"M four-argument bind");
const mArgs=["repository","old_M","old_binding","batch","batch_binding","O","I","input_fact","parent_output","output"];
same(args("after_materializer_program","run_source"),mArgs,"M actual ten-argument run");
same(args("after_materializer_program","read_source"),mArgs,"M actual ten-argument read");
include("after_materializer_program","bind","return repository, old_M, old_binding, batch, batch_binding, O, I, custody.files[str(input_path)]");
include("after_materializer_program","bind","len(old_binding) == 5");
include("after_materializer_program","bind","len(old_binding[2]) == 15");
include("after_materializer_program","bind","len(batch_binding[4]) == 9");
include("after_materializer_program","bind","batch_binding[4][8]");
include("after_materializer_program","source_contract","batch_binding[4][8][2][4]");
same(jsonConstant(raws.after_materializer_program,"KNOWN"),MI.fixed,"M whole fixed old roles");
same(MI.fixed,MI0.fixed,"all unchanged M0/O bindings");
same(jsonConstant(raws.after_materializer_program,"BATCH"),MI.batch,"M actual Batch roles");
same(MI.batch,{program:RI.outputs.batch_program,input:RI.outputs.batch_input},"M exact new Batch P/I");
same(jsonConstant(raws.after_materializer_program,"FINAL_SOURCE"),actualAuthority,"M entire true final SOURCE authority");
same(MI.final_source,actualAuthority,"M input actual final roles");
same(jsonConstant(raws.after_materializer_program,"ORIGINAL_OBJECT_INPUT"),RI.outputs.object_input,"M true O input constant");
same(MI.original_object_input,RI.outputs.object_input,"M true O input field");
same(jsonConstant(raws.after_materializer_program,"PROFILE"),MI.profile,"M explicit profile");
same(jsonConstant(raws.after_materializer_program,"SCHEMA"),MI.schema,"M actual input schema");
same(jsonConstant(raws.after_batch_program,"PROFILE"),BI.profile,"Batch explicit profile");
same(jsonConstant(raws.after_batch_program,"SCHEMA"),BI.schema,"Batch actual input schema");
function union(lists){
 const map=new Map();
 for(const raw of lists.flat()){
  need(raw && typeof raw.path==="string" && Number.isSafeInteger(raw.bytes) && raw.bytes>=0,"complete runtime descriptor");
  same(Object.keys(raw).sort(),["blob_sha","bytes","path","sha256"],"runtime identity has all four fields");
  need(/^[a-f0-9]{40}$/.test(raw.blob_sha)&&/^[a-f0-9]{64}$/.test(raw.sha256),"runtime identity syntax");
  need(!map.has(raw.path)||eq(map.get(raw.path),raw),"one exact identity per runtime path");
  map.set(raw.path,pin4(raw));
 }
 return sortPins([...map.values()]);
}
function censusFiles(files){return {file_count:files.length,python_count:files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:files.reduce((a,p)=>a+p.bytes,0)};}
const rebuiltBI=copy(BI0);
rebuiltBI.profile="main64-existing-nine-source-stages-v1";
rebuiltBI.program=RI.outputs.batch_program;
rebuiltBI.stage_rows=[...BI0.stage_rows,BI.stage_rows[8]];
rebuiltBI.files=union([SI.files,rebuiltBI.stage_rows.flatMap(r=>[r.program,r.input,r.ready]),Object.values(rebuiltBI.base_conv),[rebuiltBI.program]]);
Object.assign(rebuiltBI,censusFiles(rebuiltBI.files));
same(rebuiltBI,BI,"independent complete BI reconstruction");
need(encode(rebuiltBI)===raws.after_batch_input,"independent BI encoded bytes");
same(censusFiles(BI.files),{file_count:848,python_count:114,full_file_bytes:101758006},"actual BI manifest census");
const rebuiltOI=copy(OI0);
Object.assign(rebuiltOI,{source_input:actualAuthority.input,source_derivation:actualAuthority.derivation,
 source_ready:actualAuthority.ready,source82:SI.source82,manifest_runtime:SM.runtime});
same(rebuiltOI,OI,"independent complete OI reconstruction");
need(encode(rebuiltOI)===raws.after_object_input,"independent OI encoded bytes");
const rebuiltMI=copy(MI0);
Object.assign(rebuiltMI,{profile:"main64-shared-ua-observing-source-v1",source_profile:SI.profile,
 program:RI.outputs.materializer_program,batch:{program:RI.outputs.batch_program,input:RI.outputs.batch_input},
 final_source:actualAuthority,original_object_input:RI.outputs.object_input,
 source82_before:SI.source82,source82_after:copy(SI.source82),
 source_runtime:SI.source_runtime,manifest_runtime:SM.runtime,final_census:SD.after_counts});
rebuiltMI.source82_after[BUILDER]=M00.source82_after[BUILDER];
rebuiltMI.files=union([M00.files,BI.files,Object.values(rebuiltMI.fixed),Object.values(rebuiltMI.batch),
 Object.values(rebuiltMI.final_source),[rebuiltMI.original_object_input,rebuiltMI.program]]);
Object.assign(rebuiltMI,censusFiles(rebuiltMI.files));
same(rebuiltMI,MI,"independent complete MI reconstruction");
need(encode(rebuiltMI)===raws.after_materializer_input,"independent MI encoded bytes");
same(censusFiles(MI.files),{file_count:873,python_count:128,full_file_bytes:103196331},"actual MI manifest census");
same(SI.python_files,113,"true SOURCE python_files selector");
need(!Object.hasOwn(SI,"python_count"),"no invented SOURCE python_count alias");
same(SI.files.filter(p=>p.path.endsWith(".py")).length,SI.python_files,"SOURCE Python descriptor census");
same(SI.files.length,843,"SOURCE descriptor count only");
const sourceEmpty=SI.files.filter(p=>p.bytes===0);
same(sourceEmpty.length,2,"both original empty binary files retained");
for(const p of sourceEmpty){
 same(BI.files.find(q=>q.path===p.path),p,"zero-byte SOURCE in BI");
 same(MI.files.find(q=>q.path===p.path),p,"zero-byte SOURCE in MI");
}
same(MI.client14,MI0.client14,"all fourteen actual client descriptors unchanged");
same(MI.client14,M00.client14,"all fourteen merged clients remain original Conv clients");
same(MI.client14,SI.client14,"all fourteen true SOURCE clients");
same(MI.source82_before,SD.source82_after,"true source82 before observing");
same(OI.source82,MI.source82_before,"O authority actual source82, not observing");
same(Object.keys(MI.source82_before).sort(),Object.keys(MI.source82_after).sort(),"entire82 path set");
same(Object.keys(MI.source82_before).length,82,"all82 SOURCE descriptors");
same(Object.keys(MI.source82_before).filter(k=>!eq(MI.source82_before[k],MI.source82_after[k])),[BUILDER],"only the fixed complete builder changes");
same(MI.source82_before[BUILDER],M00.source82_before[BUILDER],"original builder75f bytes");
same(MI.source82_after[BUILDER],M00.source82_after[BUILDER],"observing builder05c bytes");
for(const key of ["original14_limits","compiler","linker","retained_files","retained_commit","retained_tree"])
 same(MI[key],MI0[key],"unchanged original metadata "+key);
need(Object.keys(MI.original14_limits).length===14,"all original fourteen limits");
need(Object.keys(MI.retained_files).length===68,"all original retained68 descriptors");
same(BI.original14_limits,MI.original14_limits,"same complete limits across B/M");
same(OI.original14_limits,MI.original14_limits,"same complete limits in OI");
same(SI.original14_limits,MI.original14_limits,"same complete limits in actual SOURCE");
same(SD.original14_limits,MI.original14_limits,"same complete limits in actual derivation");
same(SR.original14_limits,MI.original14_limits,"same complete limits in actual SOURCE READY");
same(SR.program,actualAuthority.program,"SOURCE READY actual program");
same(SR.input,actualAuthority.input,"SOURCE READY actual input");
same(SR.derivation,actualAuthority.derivation,"SOURCE READY actual derivation");
same(SI.program,actualAuthority.program,"actual SOURCE input program");
same(SI.derivation,actualAuthority.derivation,"actual SOURCE input derivation");
same(SD.program,actualAuthority.program,"actual derivation program");
for(const x of [SI.source_runtime,SD.after_runtime,SR.after_runtime,MI.source_runtime,MI.source82_before[RUNTIME],MI.source82_after[RUNTIME]])
 same(x,id3(SI.source_runtime),"complete runtime identity across all boundaries");
same(MI.manifest_runtime,SM.runtime,"actual full manifest runtime record");
same(MI.final_census,SD.after_counts,"actual census from complete derivation");
same(MI.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068},"actual4397 descriptor census");
same(MI.final_census_paths,RI.final_census_paths,"explicit full census paths");
for(const key of ["functions","blocks","instructions","units","external_calls"]){
 same(MI.final_census_paths[key],["after_counts",key],"exact real census source "+key);
 same(MI.final_census_paths[key].reduce((v,k)=>v[k],SD),MI.final_census[key],"real nested census value "+key);
}
same(MI.manifest_runtime,{blocks:44504,functions:4397,instructions:207471,path:"runtime.hepta",sha256:MI.source_runtime.sha256},"manifest is bound to actual aggregate and census");
same(SM.units.length,64,"complete manifest64 descriptors");
same(MI.qualification,MI0.qualification,"all M execution qualification flags preserved false");
same(BI.qualification,BI0.qualification,"all Batch qualification flags preserved false");
same(OI.qualification_transferred,false,"no O qualification transfer");

const C=values.before_original_contract;
same(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52},"original4211/52 fixed contract");
same(Object.keys(C.after_source70).length,70,"complete original70 source descriptors");
same(Object.keys(C.products).length,56,"complete original56 product descriptors");
const UNIT_PREFIX=SOURCE+"units/";
function deriveDomain(source82){
 const originals={};
 for(const [path,source] of Object.entries(C.after_source70)){
  if(!path.startsWith(UNIT_PREFIX))continue;
  const name=path.slice(UNIT_PREFIX.length,-6);
  need(path===UNIT_PREFIX+name+".hepta" && /^[A-Za-z_][A-Za-z0-9_]*$/.test(name),"original exact unit name");
  need(C.products[name+".o"]!==undefined,"every original unit has its old object");
  originals[name]={source_path:path,source,object:C.products[name+".o"]};
 }
 need(Object.keys(originals).length===52,"all original52 units");
 same(Object.keys(C.products).sort(),[...Object.keys(originals).map(n=>n+".o"),"heptatorch","link.request.bin","manifest.json","runtime.hepta"].sort(),"original product bijection");
 same(Object.keys(source82).filter(p=>!p.startsWith(UNIT_PREFIX)).sort(),
 Object.keys(C.after_source70).filter(p=>!p.startsWith(UNIT_PREFIX)).sort(),"all original18 non-unit paths");
 const rows=SM.units.map(unit=>{
  same(Object.keys(unit).sort(),["name","path","sha256"],"complete unit descriptor fields");
  need(unit.path==="units/"+unit.name+".hepta","exact unit physical path");
  const path=SOURCE+unit.path;
  need(source82[path]!==undefined,"all manifest units in actual82");
  same(source82[path].sha256,unit.sha256,"whole unit hash matches manifest");
  return {name:unit.name,source_path:path,source:source82[path]};
 });
 same(rows.map(r=>r.source_path).sort(),Object.keys(source82).filter(p=>p.startsWith(UNIT_PREFIX)).sort(),"all and only64 physical unit paths");
 need(new Set(rows.map(r=>r.name)).size===64,"no duplicate unit names");
 const unchanged={},changed={},added={};
 for(const row of rows){
  const prior=originals[row.name];
  if(!prior){added[row.name]={source_path:row.source_path,source:row.source,original_object_expectation:null};continue;}
  same(prior.source_path,row.source_path,"original unit retains its physical path");
  if(eq({bytes:row.source.bytes,sha256:row.source.sha256},prior.source)){
   unchanged[row.name]={source_path:row.source_path,source:row.source,object:prior.object};
  }else{
   changed[row.name]={source_path:row.source_path,source:row.source,original_source:prior.source,
    historical_original_object:prior.object,original_object_expectation:null};
  }
 }
 same([...Object.keys(unchanged),...Object.keys(changed)].sort(),Object.keys(originals).sort(),"all52 gates retained");
 const changedUnits=rows.filter(r=>!Object.hasOwn(unchanged,r.name)).map(r=>r.name);
 return {
  manifest_unit_order:rows.map(r=>r.name),all_original_source52:originals,
  unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,
  original_object_names:rows.filter(r=>Object.hasOwn(unchanged,r.name)).map(r=>r.name),
  changed_units:changedUnits,
  counts:{original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,
   changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,
   without_original_object_equality:changedUnits.length,omitted_original_units:0},
  all_eligible_original_object_gates_retained:true,
  original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,
  new_object_sizes_inferred:false,native_image_size_inferred:false,
  compiled_objects_observed:false,qualification_transferred:false
 };
}
const domain=deriveDomain(MI.source82_before), observingDomain=deriveDomain(MI.source82_after);
same(domain,observingDomain,"complete52 domain unchanged by sole builder substitution");
same(domain,SD.original_object_domain_after,"entire independent domain equals true SOURCE derivation");
same(domain,d.descriptor_original_object_domain,"entire independent domain equals new binding derivation");
same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,
 changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"exact full52 partition counts");
same(C.limits,MI.original14_limits,"original C all14 limits remain exact");
same(C.compiler,MI.compiler,"original C complete compiler identity");
same(C.linker,MI.linker,"original C complete linker identity");
same(OI.program,RI.preimages.object_program,"unchanged full O program");
same(OI.original_contract,RI.preimages.original_contract,"unchanged full original C");
same(d.original_object_program_unchanged,RI.preimages.object_program,"binding declares exactly original O");
same(d.physical_original_object_domain_execution,false,"descriptor derivation is not physical admission");

const gateRecords=[];
function gate(role,name,text,meaning){
 include(role,name,text);gateRecords.push({role,name,meaning,complete_definition:H.identity(def(role,name))});
}
gate("after_batch_program","bind","sys.version_info[:2] == (3, 12) and sys.flags.isolated","real isolated CPython3.12");
gate("after_batch_program","bind","and sys.flags.no_site and sys.dont_write_bytecode","real no-site/no-bytecode flags");
gate("after_batch_program","bind","and not sys.flags.optimize","assertions not disabled");
gate("after_batch_program","deadline","old_timer == (0.0, 0.0)","no displaced parent timer");
gate("after_batch_program","deadline","if expired or time.monotonic() - began >= CAP_SECONDS:","permanent deadline failure after caught signal");
gate("after_batch_program","deadline","signal.setitimer(signal.ITIMER_REAL, *old_timer)","original timer fully restored");
gate("after_batch_program","main","with deadline():","binding and whole run/read are within unchanged process cap");
gate("after_batch_program","main","# Success is emitted only after the permanent global deadline gate has completed.","success after deadline context only");
same(jsonConstant(raws.after_batch_program,"CAP_SECONDS"),600,"unchanged actual global batch cap");
same(BI.process_seconds,600,"unchanged declared global batch cap");
same(d.global_process_seconds,600,"derivation global cap");
same(d.actual_batch_runtime_measured,false,"no new600-second duration claim");
gate("after_batch_program","stage_arguments","BASE_DIRS + NAMES[:index]","all actual prior physical stage directories retained");
gate("after_batch_program","stage_arguments","return (*bound[4][index][2], *previous, paths[NAMES[index]])","six-slot stage plus ordered prior paths plus separate output");
gate("after_batch_program","run_source","require(R.same(produced, readback),","entire stage run result equals independent readback");
gate("after_batch_program","run_source","independent_batch_report_recomputed=False","SAVED result is not independent read");
gate("after_batch_program","read_source","independent_batch_report_recomputed=True","read recomputes whole report");
gate("after_batch_program","checked_read",'raw == R.encode(report["value"])',"full report bytes, value and original custody");
gate("after_batch_program","run_source","except BaseException as error:","original failure branch catches all, retains and rethrows");
gate("after_batch_program","run_source",'R.write_new(output / "FAILURE.json", R.encode(failure))',"complete original failure evidence");
gate("after_batch_program","run_source","Original failure preservation also failed:","secondary retention failure does not replace primary exception");
gate("after_materializer_program","bind","sys.flags.no_site and sys.dont_write_bytecode","same actual strict flags in M");
gate("after_materializer_program","bind","len(I[\"retained_files\"]) == 68","unchanged retained68 gate");
gate("after_materializer_program","bind","batch.CAP_SECONDS == 600","same real Batch process cap admitted");
gate("after_materializer_program","parent_source","Q.source_state(*old[:13], parent_output, *old[13:])","unchanged original Conv read with16 actual arguments");
same(args("extra_original_Q","source_state").length,16,"original Q.source_state exact arity");
gate("extra_original_Q","bootstrap","return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, str(interpreter), chain","original Q returns15 slots");
gate("extra_original_materializer","bind","return repository, Q, old, I, custody.files[str(input_path)]","original M0 returns5 real slots");
gate("after_materializer_program","parent_source",'parent_output / "source-cascade", 8)',"independent actual ninth SOURCE read");
gate("after_materializer_program","parent_source",'batch_read["independent_batch_report_recomputed"] is True',"SAVED batch is explicitly rejected");
gate("after_materializer_program","parent_source",'("shared-ua-entry", final_read)',"whole actual ninth REPORT retained");
gate("after_materializer_program","parent_source",'source = parent_output / "shared-ua-entry/source82"',"actual authoritative final physical SOURCE root");
gate("after_materializer_program","parent_source",'client = parent_output / "shared-ua-entry/client14"',"actual complete client14 root");
gate("after_materializer_program","calculate","A = old[14][3][3][1]","unchanged real helper object through original binding");
count("after_materializer_program","calculate"," = A.check_sources(",2);
gate("extra_check_sources_helper","check_sources","return raw, units, summary, external","actual helper four-return contract");
gate("after_materializer_program","calculate","B0, R, original_root, originals)","first physical whole builder/source gate");
gate("after_materializer_program","calculate","B1, R, source, observing)","second physical whole builder/source gate");
gate("after_materializer_program","calculate","P.same(summary0, summary1) and P.same(units0, units1)","whole64 body and ABI equality, not counts alone");
gate("after_materializer_program","calculate","identity(raw1) == I[\"source_runtime\"]","whole aggregate identity required");
gate("after_materializer_program","calculate","observing[name] == originals[name]","all81 actual non-builder bodies equal");
gate("after_materializer_program","calculate",'originals[MANIFEST] == observing[MANIFEST]',"manifest whole bytes equal");
gate("after_materializer_program","calculate","custody, repository, original_root,","O physical admission on true final source root");
gate("after_materializer_program","calculate",'admission["candidate_root"] == str(original_root)',"O cannot be relabelled to observer");
gate("after_materializer_program","calculate",'admission["physical_source82_whole_read"] is True',"all actual82 physical reads required");
gate("after_materializer_program","calculate",'admission["physical_unit64_whole_read"] is True',"all actual64 physical unit reads required");
gate("after_materializer_program","calculate",'admission["cold_processes_required_per_build"] == 65',"original65 processes requirement preserved");
gate("after_materializer_program","calculate",'admission["whole_products_required_per_build"] == 68',"original68 products requirement preserved");
gate("after_materializer_program","calculate",'admission["two_independent_cold_builds_required"] is True',"two independent cold requirement preserved");
gate("after_materializer_program","calculate",'P.same(domain, admission["domain"])',"complete O domain equality after justified physical transfer");
gate("after_materializer_program","calculate",'helper_invoked_on_observing_root=False',"no substitute pure O admission on observing root");
gate("before_object_program","admit_original_object_domain",'raw = custody.read(candidate / relative_path, pin3(expected))',"original O whole three-identity physical reads");
gate("before_object_program","admit_original_object_domain",'regular_tree(candidate) == set(spec["source82"])',"original O exact physical inventory");
gate("before_object_program","derive_domain",'set(original) <= names',"no omitted original unit gates");
gate("before_object_program","admit_original_object_domain",'"source_semantic_gates_reexecuted_by_this_helper": False',"O descriptors do not replace full SOURCE read");
count("after_materializer_program","run_source","old_M.before_cold(Q, parent_output)",3);
count("after_materializer_program","calculate","old_M.before_cold(",0);
count("after_materializer_program","read_source","old_M.before_cold(",0);
gate("extra_original_materializer","before_cold",'tuple(Q.STAGES) == ("cold-a", "cold-b")',"both original cold roots absent before admission");
gate("extra_original_materializer","before_cold",'not any((parent_output / "processes").glob(label + ".*"))',"no prior cold receipts or streams");
gate("after_materializer_program","run_source","P.put(output / REPORT, P.encode(value))","entire SOURCE admission persisted before either cold");
gate("after_materializer_program","read_source","saved == P.encode(complete)","entire admission byte/value independent recomputation");
gate("after_materializer_program","run_source","complete_calculated_admission_if_available=value","full available admission retained on failure");
gate("after_materializer_program","run_source","original_link_exit_or_streams_substituted=False","no original link exit or stream substitution");
gate("extra_original_utilities","put","check.read(path, identity(raw))","writeback uses original default custody bound");
gate("extra_original_utilities","Custody.read","limit=32 << 20","actual default writeback bound32MiB");
gate("extra_original_utilities","put_report","check.read(path, identity(raw), REPORT_LIMIT)","separate explicit report writer bound");
need(raws.extra_original_utilities.includes("REPORT_LIMIT = 64 << 20"),"original separate report limit64MiB");
gate("after_materializer_program","read_source","limit=64 << 20","M later read64 does not widen initial32 write");
const ready=values.extra_ready;
same(ready.program,RI.outputs.materializer_program,"final READY M");
same(ready.input,RI.outputs.materializer_input,"final READY MI");
same(ready.batch_program,RI.outputs.batch_program,"final READY B");
same(ready.batch_input,RI.outputs.batch_input,"final READY BI");
same(ready.original_object_program,RI.preimages.object_program,"final READY O");
same(ready.original_object_input,RI.outputs.object_input,"final READY OI");
same(ready.actual_source,RI.actual_source,"final READY true SOURCE authorities including full manifest");
same(ready.derivation,RI.derivation,"final READY complete derivation");
same(ready.original14_limits,MI.original14_limits,"final READY original limits");
same(ready.after_runtime,SI.source_runtime,"final READY actual runtime");
same(ready.source_counts,SI.source_counts,"final READY actual SOURCE counts");
same(ready.interfaces.batch.stage_arities,stageSignatures.map(x=>x.argument_count),"final READY real stage signatures");
same(ready.interfaces.batch.rows,BI.stage_rows,"final READY complete original/new stage bindings");
same(ready.interfaces.batch.global_process_seconds,600,"final READY cap");
same([ready.interfaces.batch.bind_slots,ready.interfaces.batch.run_read_arity,
 ready.interfaces.materializer.bind_slots,ready.interfaces.materializer.run_read_arity,
 ready.interfaces.materializer.final_stage_index],[5,3,8,10,8],"final READY actual binding slots and index");
same(ready.interfaces.object_domain.counts,domain.counts,"final READY complete52 partition census");
same(ready.independent_peer.status,"PENDING_AT_SEAL","author READY did not preclaim this independent peer");
same(ready.qualification.actual_CPython_execution,false,"author no CPython execution");
same(ready.qualification.actual_cold_build,false,"author no cold execution");
same(ready.qualification.actual_native_execution,false,"author no native execution");
same(ready.qualification.actual_runtime_measured,false,"author no timing claim");
const convReadArgs=args("base_conv_program","read_source");
const readList=records.slice().sort((a,b)=>a.role<b.role?-1:a.role>b.role?1:0);
const uniq=new Map(readList.map(x=>[x.blob_sha,x]));
return {
 schema:"heptatorch.shared-ua-batch-materializer.peer-source33.v1",
 status:"PASS_LIMITED_INDEPENDENT_BINDING_INTERFACE_REVIEW_NO_DEFINITE_BLOCKER",
 reviewed_ready:EXTRA.ready,review_input:ENTRY_INPUT,complete_derivation:RI.derivation,
 actual_outputs:RI.outputs,
 reviewer_independence:{
  reviewer:"source33_branch_recovery",
  prior_authorship:["shared-UA4397 physical SOURCE producer and authored SOURCE derivation","earlier observing Q and outer interfaces"],
  independent_scope:"native_activation's new Batch/M/O binding, complete program/input delta, ordinary Python interfaces and descriptor domains",
  independent_SOURCE_semantics_or_full_runtime_claim:false
 },
 verification:{checks,whole_reads:readList.length,whole_read_bytes:readList.reduce((n,p)=>n+p.bytes,0),
  unique_blob_count:uniq.size,unique_blob_bytes:[...uniq.values()].reduce((n,p)=>n+p.bytes,0),
  whole_inputs:readList,author_entry_replayed:false,ancestor_closed_entry_replayed:false,
  Python_executed:false,native_executed:false,Actions_accessed:false,refs_written:false},
 whole_program_forward_inverse:programDiff,whole_input_forward_inverse:inputDiff,
 independently_reconstructed_inputs:{
  complete_encoded_bytes_equal:true,batch:RI.outputs.batch_input,materializer:RI.outputs.materializer_input,object:RI.outputs.object_input,
  batch_runtime:censusFiles(BI.files),materializer_runtime:censusFiles(MI.files),SOURCE_runtime_descriptor_count:843,
  original_empty_descriptors:sourceEmpty,all_declared_runtime_bodies_read:false,
  retired_wrapper_paths_preserved_as_full_preimages:d.old_wrapper_preimages_retained_as_provenance_only
 },
 real_interfaces:{
  stage_parameters:stageSignatures,original_Conv_read_parameters:convReadArgs,
  Batch_bind_slots:5,Batch_run_read_arity:3,M_bind_slots:8,M_run_read_parameters:mArgs,M_final_stage_index:8,
  true_SOURCE_bind_slots:6,true_SOURCE_run_read_arity:21,
  original_eight_rows_whole_preserved:true,appended_stage_root:"shared-ua-entry",
  whole_original_Conv_Q_source_state_retained:true,two_actual_A_check_sources_retained:true,
  true_source82_before_observing:MI.source82_before,observing_builder_only_change:BUILDER,
  all81_nonbuilder_whole_equality_required:true,all64_units_and_ABIs_equality_required:true,all14_client_descriptors_unchanged:true
 },
 original_object_descriptor_domain:{
  physical_admission_performed_in_this_review:false,complete_independently_derived_domain:domain,
  true_authority_input:RI.outputs.object_input,
  observing_transfer_requires_actual81_manifest64_and_complete_domain_equality:true,
  original_O_program_unmodified:true,all52_eligible_gates_retained:true,
  retained68_descriptors_exact:true,original14_limits_exact:true
 },
 checked_source_clauses:gateRecords,
 timing_and_capacity:{
  Batch_process_cap_seconds:600,original_deadline_full_body_preserved:true,
  ninth_stage_inside_same_cap:true,actual_nine_stage_duration_measured:false,
  M_first_admission_writer:"original P.put; writeback Custody.read default32MiB",
  M_initial_admission_effective_bound_bytes:33554432,M_later_read_bound_bytes:67108864,
  separate_original_Q_outer_P_put_report_bound_bytes:67108864,
  actual_M_report_bytes_known:false,actual_report_capacity_fit_proven:false,
  original_time_limits_enlarged:false,full_reports_or_fields_dropped:false
 },
 boundaries:[
  "All results are limited static/interface and complete descriptor checks; no physical SOURCE82, retained checkout, compiler/linker or native execution is claimed.",
  "The original SOURCE author and root full-SOURCE reviews are separate closed work; none was rerun by this peer.",
  "The 848/873 dependency sets were independently reconstructed in full as descriptors; their roughly100MiB bodies were not reread here.",
  "The original O52 contract and full maps are checked. Actual physical O admission remains required before the first cold.",
  "Both original65-process/68-product cold gates and all original14 limits are retained as interface requirements, not measured results.",
  "Nine-stage600-second runtime and complete M admission32MiB fit remain pending. No upper bound or report field was relaxed.",
  "Later Q/outer/PF/YAML successors are outside this review."
 ],
 unresolved_definite_interface_blockers:[],qualification_transferred:false
};
}

