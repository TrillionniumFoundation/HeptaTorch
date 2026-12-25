function createSharedUABatchMaterializerDeriver(H, planRaw) {
"use strict";
const PLAN_PIN = {"path":"continuation/main64_shared_ua_source_cold_v1/preparation-v1/interface-and-derivation-plan.json","blob_sha":"f218eb4d6e7fa993074a639aa824eadb7adc1f80","bytes":36473,"sha256":"e70195effc69a43cd97923f6f83337546cceed16f344664f0de8f0471007c779"};
const EXPECTED_ROLES = ["batch_program","batch_input","materializer_program","materializer_input","object_program","object_input","original_materializer_input","original_contract"];
const ID_KEYS = ["blob_sha","bytes","sha256"];
const SOURCE = "tools/current_runtime/source/";
const RUNTIME = SOURCE+"runtime.hepta", MANIFEST=SOURCE+"manifest.json";
const UNIT_PREFIX=SOURCE+"units/", BUILDER="tools/current_runtime/build.py";
const CENSUS=["functions","blocks","instructions","units","external_calls"];
let checks=[];
function require(ok,label){if(!ok)throw Error(label);checks.push(label);}
function canonical(x){
 if(x===null||typeof x==="string"||typeof x==="boolean")return JSON.stringify(x);
 if(typeof x==="number"){if(!Number.isFinite(x)||(Number.isInteger(x)&&!Number.isSafeInteger(x)))throw Error("nonportable numeric value");return JSON.stringify(x);}
 if(Array.isArray(x))return "["+x.map(canonical).join(",")+"]";
 if(x&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 throw Error("non-JSON value");
}
const same=(a,b)=>canonical(a)===canonical(b);
function decode(raw){
 if(typeof raw!=="string")throw Error("whole UTF8 JSON text required");
 let at=0;const ws=()=>{while(at<raw.length&&/[ \t\r\n]/.test(raw[at]))at++;};
 function str(){const begin=at++;while(at<raw.length){const c=raw[at++];if(c==="\\"){at++;continue;}if(c==='"')return JSON.parse(raw.slice(begin,at));}throw Error("unterminated JSON string");}
 function val(){ws();const c=raw[at];
  if(c==='"')return str();
  if(c==="{"){at++;const out=Object.create(null),seen=new Set();ws();if(raw[at]==="}"){at++;return out;}for(;;){ws();if(raw[at]!=='"')throw Error("JSON object key");const k=str();if(seen.has(k))throw Error("duplicate JSON key:"+k);seen.add(k);ws();if(raw[at++]!==":")throw Error("JSON colon");out[k]=val();ws();const sep=raw[at++];if(sep==="}")return out;if(sep!==",")throw Error("JSON object separator");}}
  if(c==="["){at++;const out=[];ws();if(raw[at]==="]"){at++;return out;}for(;;){out.push(val());ws();const sep=raw[at++];if(sep==="]")return out;if(sep!==",")throw Error("JSON array separator");}}
  for(const [s,v]of [["true",true],["false",false],["null",null]])if(raw.slice(at,at+s.length)===s){at+=s.length;return v;}
  const m=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(at));if(!m||m.index!==0)throw Error("JSON value");at+=m[0].length;const n=Number(m[0]);if(!Number.isFinite(n)||(Number.isInteger(n)&&!Number.isSafeInteger(n)))throw Error("unsafe JSON number");return n;
 }
 const result=val();ws();if(at!==raw.length)throw Error("JSON trailing bytes");return result;
}
const clone=x=>decode(JSON.stringify(x));
const encode=x=>JSON.stringify(x,null,2)+"\n";
const keys=(x,wanted)=>x&&typeof x==="object"&&!Array.isArray(x)&&same(Object.keys(x).sort(),wanted.slice().sort());
const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function relative(s){require(typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&s.split("/").every(p=>p&&p!=="."&&p!==".."),"exact relative path:"+s);return s;}
function identity(p,label){
 require(keys(p,ID_KEYS)&&typeof p.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&typeof p.sha256==="string"&&/^[0-9a-f]{64}$/.test(p.sha256),"complete three-field identity:"+label);return id3(p);
}
function pin(p,label){require(keys(p,["path",...ID_KEYS]),"complete path pin:"+label);relative(p.path);identity(id3(p),label);return p;}
function whole(p,raw,label){pin(p,label);require(typeof raw==="string"&&same(H.identity(raw),id3(p)),"whole byte identity:"+label);return raw;}
function descriptor(p,label){return {path:relative(p.path),...identity(id3(p),label)};}
function union(groups,label){const table=new Map();for(const group of groups)for(const p of group){pin(p,label);const old=table.get(p.path);require(!old||same(old,p),"one complete identity per path:"+label+":"+p.path);table.set(p.path,descriptor(p,label));}
 return [...table.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);
}
function counts(files){return {file_count:files.length,python_count:files.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:files.reduce((n,p)=>n+p.bytes,0)};}
function constant(raw,name){
 const start=raw.search(new RegExp("^"+name+" = ","m"));require(start>=0,"complete Python constant begins:"+name);
 const rest=raw.slice(start+name.length+3),next=rest.search(/\n(?:[A-Z][A-Z0-9_]* = |(?:async )?def |@)/);
 const out=(next<0?raw.slice(start):raw.slice(start,start+name.length+3+next+1)).trimEnd()+"\n";
 require(out.startsWith(name+" = ")&&raw.includes(out),"complete Python constant range:"+name);return out;
}
function constantJSON(raw,name){const c=constant(raw,name);return decode(c.slice(name.length+3).trim());}
function edit(raw,before,after,count,label,log){
 require(typeof before==="string"&&before&&typeof after==="string"&&before!==after,"nontrivial exact edit:"+label);
 require(raw.split(before).length-1===count,"whole original occurrence count:"+label);
 const next=raw.split(before).join(after);
 require(next.split(after).length-1===count&&next.split(after).join(before)===raw,"complete byte inverse:"+label);
 log.push({label,before,after,count});return next;
}
function reverse(raw,edits){for(const e of edits.slice().reverse()){require(raw.split(e.after).length-1===e.count,"reverse occurrence:"+e.label);raw=raw.split(e.after).join(e.before);}return raw;}
function identityRecord(path,raw){return {path,...H.identity(raw)};}
function protections(before,after,allowed,label){
 const a=completePythonDefinitions(before),b=completePythonDefinitions(after);
 require(same(a.map(x=>[x.name,x.kind,x.indent]),b.map(x=>[x.name,x.kind,x.indent])),"all complete definition names and indentation retained:"+label);
 const preserved=[],changed=[];
 for(let i=0;i<a.length;i++){const equal=a[i].body===b[i].body;require(equal||allowed.includes(a[i].name),"only named complete definitions change:"+label+":"+a[i].name);(equal?preserved:changed).push({name:a[i].name,before:H.identity(a[i].body),after:H.identity(b[i].body)});}
 return {preserved,changed,all_definitions:a.length};
}
function verifyOriginalDefinitions(raw,rows,label){
 const defs=completePythonDefinitions(raw);
 require(same(defs.map(x=>({name:x.name,indent:x.indent,kind:x.kind,complete_body:H.identity(x.body)})),rows),"all fixed whole original definitions:"+label);
 return defs;
}
require(typeof H==="object"&&typeof H.identity==="function","complete identity provider");
whole(PLAN_PIN,planRaw,"fixed deferred plan");
const PLAN=decode(planRaw);
require(PLAN.status==="DEFERRED_SOURCE_IDENTITY_REQUIRED_NO_RUNTIME_OUTPUT"&&PLAN.source_authority.every_actual_source_pin_pending===true,"this artifact is an unactivated preparation plan");

function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}


function prepare(raws){
 require(keys(raws,EXPECTED_ROLES),"exact complete fixed preimage roles");
 for(const role of EXPECTED_ROLES)whole(PLAN.fixed_preimages[role],raws[role],"preimage:"+role);
 const b=decode(raws.batch_input),m=decode(raws.materializer_input),oi=decode(raws.object_input),small=decode(raws.original_materializer_input),C=decode(raws.original_contract);
 require(same(b.program,PLAN.fixed_preimages.batch_program)&&same(m.program,PLAN.fixed_preimages.materializer_program),"both original programs bound by their complete inputs");
 require(same(m.batch,{program:PLAN.fixed_preimages.batch_program,input:PLAN.fixed_preimages.batch_input})&&same(m.original_object_input,PLAN.fixed_preimages.object_input),"original M names original Batch and object input");
 require(same(m.fixed.original_object_helper,PLAN.fixed_preimages.object_program)&&same(oi.program,PLAN.fixed_preimages.object_program)&&same(oi.original_contract,PLAN.fixed_preimages.original_contract),"unchanged original O and4211 authority");
 require(same(m.fixed.original_materializer_input,PLAN.fixed_preimages.original_materializer_input),"original small M input retained");
 require(b.stage_rows.length===8&&same(b.stage_rows,PLAN.batch.original_eight_rows)&&same(b.base_conv,PLAN.batch.base_conv),"all eight whole original stage rows and original Conv");
 require(same(b.original14_limits,m.original14_limits)&&same(m.original14_limits,PLAN.source_authority.original14_limits)&&same(C.limits,m.original14_limits)&&Object.keys(C.limits).length===14,"all original14 limits complete");
 require(b.process_seconds===600&&PLAN.batch.global_process_seconds===600&&constant(raws.batch_program,"CAP_SECONDS")==="CAP_SECONDS = 600\n","600-second whole-process deadline unchanged");
 verifyOriginalDefinitions(raws.batch_program,PLAN.protected_definitions.batch,"Batch");
 verifyOriginalDefinitions(raws.materializer_program,PLAN.protected_definitions.materializer,"M");
 verifyOriginalDefinitions(raws.object_program,PLAN.protected_definitions.object,"O");
 const bd=completePythonDefinitions(raws.batch_program),deadline=bd.find(x=>x.name==="deadline").body;
 require(deadline.startsWith("@contextlib.contextmanager\ndef deadline():")&&deadline.includes("yield\n")&&deadline.includes("time.monotonic() - began >= CAP_SECONDS")&&deadline.includes("signal.setitimer(signal.ITIMER_REAL, *old_timer)")&&bd.find(x=>x.name==="main").body.includes("with deadline():\n"),"actual decorated global deadline and with call remain complete");
 require(same(union([small.files,b.files,Object.values(m.fixed),Object.values(m.batch),Object.values(m.final_source),[m.original_object_input,m.program]],"original exact M union"),m.files),"original exact M runtime union reproduced");
 require(same(counts(m.files),{file_count:m.file_count,python_count:m.python_count,full_file_bytes:m.full_file_bytes})&&same(counts(b.files),{file_count:b.file_count,python_count:b.python_count,full_file_bytes:b.full_file_bytes}),"original complete runtime descriptor censuses");
 require(same(oi.source82,m.source82_before)&&same(oi.source_input,m.final_source.input)&&same(oi.source_derivation,m.final_source.derivation)&&same(oi.source_ready,m.final_source.ready),"original OI uses true original final SOURCE authority");
 require(same(m.client14,small.client14)&&Object.keys(m.client14).length===14&&m.retained_files.length===68&&same(m.retained_files,small.retained_files),"whole original clients14 and retained68");
 const permitted=new Set(Object.values(m.batch).map(p=>p.path).concat([m.program.path,m.original_object_input.path]));
 const originalOwn=m.files.filter(p=>p.path.startsWith("continuation/main64_final_source_cold_v1/"));
 require(originalOwn.length===4&&originalOwn.every(p=>permitted.has(p.path)),"four actual old wrapper paths are explicit history, not silently new runtime");
 return {raws,b,m,oi,small,C,deadline,originalOwn};
}
function deriveObjectDomain(C,source82,manifest){
 require(source82&&typeof source82==="object"&&!Array.isArray(source82)&&Object.keys(source82).length===82,"entire candidate82 table");
 for(const [path,v]of Object.entries(source82)){relative(path);identity(v,"source82:"+path);}
 require(keys(manifest,["name","schema","runtime","units"])&&manifest.schema==="heptatorch.complete-runtime-source.v1"&&typeof manifest.name==="string"&&manifest.name&&Array.isArray(manifest.units)&&manifest.units.length===64,"whole current64 manifest");
 require(keys(manifest.runtime,["blocks","functions","instructions","path","sha256"])&&manifest.runtime.path==="runtime.hepta"&&manifest.runtime.sha256===source82[RUNTIME].sha256&&["functions","blocks","instructions"].every(k=>Number.isSafeInteger(manifest.runtime[k])&&manifest.runtime[k]>0),"complete declared aggregate runtime");
 const names=new Set(),paths=new Set(),rows=[];
 for(const unit of manifest.units){
  require(keys(unit,["name","path","sha256"])&&/^[A-Za-z_][A-Za-z0-9_]*$/.test(unit.name)&&!names.has(unit.name)&&unit.path==="units/"+unit.name+".hepta","exact unique manifest unit:"+unit.name);
  const path=SOURCE+unit.path;require(source82[path]&&source82[path].sha256===unit.sha256&&!paths.has(path),"manifest unit complete source identity:"+unit.name);
  names.add(unit.name);paths.add(path);rows.push({name:unit.name,source_path:path,source:source82[path]});
 }
 require(same([...paths].sort(),Object.keys(source82).filter(p=>p.startsWith(UNIT_PREFIX)).sort()),"all and only64 physical unit descriptors");
 require(same(C.build_counts,{complete_core_bodies_matched:4211,functions:4211,units_planned:52})&&Object.keys(C.after_source70).length===70&&Object.keys(C.products).length===56,"entire original4211/52/70/56 contract");
 const original={};for(const table of [C.after_source70,C.products])for(const[path,p]of Object.entries(table)){relative(path);require(keys(p,["bytes","sha256"])&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"original length and SHA unchanged:"+path);}
 for(const[path,p]of Object.entries(C.after_source70))if(path.startsWith(UNIT_PREFIX)){const suffix=path.slice(UNIT_PREFIX.length);require(suffix.endsWith(".hepta")&&!suffix.includes("/"),"original unit path");const name=suffix.slice(0,-6);require(/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)&&!Object.hasOwn(original,name)&&C.products[name+".o"],"complete original object:"+name);original[name]={source_path:path,source:p,object:C.products[name+".o"]};}
 require(Object.keys(original).length===52&&same(Object.keys(C.products).sort(),Object.keys(original).map(n=>n+".o").concat(["heptatorch","link.request.bin","manifest.json","runtime.hepta"]).sort()),"all52 original object gates in one-to-one correspondence");
 require(Object.keys(original).every(n=>names.has(n))&&same(Object.keys(source82).filter(p=>!p.startsWith(UNIT_PREFIX)).sort(),Object.keys(C.after_source70).filter(p=>!p.startsWith(UNIT_PREFIX)).sort()),"no original unit and no original18 non-unit path omitted");
 const unchanged={},changed={},added={};
 for(const row of rows){const n=row.name,p=original[n];if(!p){added[n]={source_path:row.source_path,source:row.source,original_object_expectation:null};continue;}
  require(row.source_path===p.source_path,"original unit exact path retained:"+n);
  if(same({bytes:row.source.bytes,sha256:row.source.sha256},p.source))unchanged[n]={source_path:row.source_path,source:row.source,object:p.object};
  else changed[n]={source_path:row.source_path,source:row.source,original_source:p.source,historical_original_object:p.object,original_object_expectation:null};
 }
 const changedUnits=rows.filter(r=>!Object.hasOwn(unchanged,r.name)).map(r=>r.name);
 require(Object.keys(unchanged).length+Object.keys(changed).length===52&&Object.keys(added).length===12&&Object.keys(unchanged).length+changedUnits.length===64,"exact exhaustive dynamic original object partition");
 return {manifest_unit_order:rows.map(r=>r.name),all_original_source52:original,unchanged_original_objects:unchanged,changed_original_units:changed,new_units:added,original_object_names:rows.filter(r=>Object.hasOwn(unchanged,r.name)).map(r=>r.name),changed_units:changedUnits,counts:{original_units:52,current_units:64,unchanged_original_objects:Object.keys(unchanged).length,changed_original_units:Object.keys(changed).length,new_units:Object.keys(added).length,without_original_object_equality:changedUnits.length,omitted_original_units:0},all_eligible_original_object_gates_retained:true,original_compiler:C.compiler,original_linker:C.linker,original14_limits:C.limits,new_object_sizes_inferred:false,native_image_size_inferred:false,compiled_objects_observed:false,qualification_transferred:false};
}
function inspectPreimages(raws){
 checks=[];const x=prepare(raws);
 return {status:"COMPLETE_FIXED_PREIMAGES_AND_DEFERRED_INTERFACE_ONLY",preimages:PLAN.fixed_preimages,complete_file_count:EXPECTED_ROLES.length,complete_bytes:EXPECTED_ROLES.reduce((n,r)=>n+PLAN.fixed_preimages[r].bytes,0),original_batch_counts:counts(x.b.files),original_materializer_counts:counts(x.m.files),original_stage_rows:8,planned_stage_rows:9,process_seconds:600,actual_new_SOURCE_identity_supplied:false,new_runtime_files_created:false,actual_CPython_execution:false,actual_cold_build:false,qualification_transferred:false,checks:checks.slice()};
}


function census(D,routes){
 require(keys(routes,CENSUS),"exact explicit final census paths");
 const out={};for(const key of CENSUS){const route=routes[key];require(Array.isArray(route)&&route.length>0&&route.every(k=>typeof k==="string"&&k),"nonempty dictionary-only final count route:"+key);let value=D;for(const component of route){require(value&&typeof value==="object"&&!Array.isArray(value)&&Object.hasOwn(value,component),"actual final count route exists:"+key+":"+component);value=value[component];}require(Number.isSafeInteger(value)&&value>0,"actual positive final SOURCE count:"+key);out[key]=value;}
 require(out.units===64,"original64 physical units retained");return out;
}
function functionArguments(raw,name){const fn=completePythonDefinitions(raw).find(x=>x.name===name);require(fn,"complete actual SOURCE function:"+name);const m=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):").exec(fn.body);require(m,"explicit ordinary positional function signature:"+name);const params=m[1].split(",").map(x=>x.trim()).filter(Boolean);require(params.every(p=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(p)),"ordinary positional parameter names:"+name);return params;}
function sourceFacts(source,x){
 require(keys(source,["program","input","derivation","ready","manifest","census_paths"]),"complete actual SOURCE authorities and exact final manifest");
 const fixed={};for(const role of ["program","input","derivation","ready","manifest"]){const pair=source[role];require(keys(pair,["pin","raw"]),"actual whole SOURCE role:"+role);whole(pair.pin,pair.raw,"actual final SOURCE:"+role);fixed[role]=descriptor(pair.pin,role);}
 for(const role of ["program","input","derivation","ready"])require(fixed[role].path===PLAN.source_authority[role+"_path"],"explicit new SOURCE namespace:"+role);
 const SI=decode(source.input.raw),D=decode(source.derivation.raw),ready=decode(source.ready.raw),manifest=decode(source.manifest.raw),P=source.program.raw;
 require(same(SI.program,fixed.program)&&same(SI.derivation,fixed.derivation)&&same(D.program,fixed.program)&&same(ready.program,fixed.program)&&same(ready.input,fixed.input)&&same(ready.derivation,fixed.derivation),"complete new P/I/D/READY identity chain");
 require(same(constantJSON(P,"PARENT"),PLAN.source_authority.parent_program)&&same(constantJSON(P,"PARENT_INPUT"),PLAN.source_authority.parent_input),"new SOURCE keeps the exact closed-round parent");
 require(typeof SI.profile==="string"&&SI.profile&&SI.profile===constantJSON(P,"PROFILE")&&SI.profile!==x.m.source_profile,"actual new SOURCE profile is explicit");
 require(functionArguments(P,"bind").length===3&&functionArguments(P,"run_source").length===21&&functionArguments(P,"read_source").length===21,"actual3-input bind and full21-argument run/read signatures");
 require(P.includes(PLAN.source_authority.read_status),"actual new stopped SOURCE status is present");
 require(SI.qualification_transferred===false&&same(SI.original14_limits,x.m.original14_limits)&&same(D.original14_limits,x.m.original14_limits)&&same(ready.original14_limits,x.m.original14_limits),"complete new authority original14 limits and no transferred qualification");
 require(SI.source82&&same(SI.source82,D.source82_after)&&Object.keys(SI.source82).length===82&&same(Object.keys(SI.source82).sort(),Object.keys(x.m.source82_before).sort()),"whole final82 map bound by I and D");
 for(const[path,p]of Object.entries(SI.source82))identity(p,"new source82:"+path);
 require(same(SI.client14,x.m.client14)&&Object.keys(SI.client14).length===14,"all original merged14 client identities unchanged");
 const delta=Object.keys(SI.source82).filter(p=>!same(SI.source82[p],x.m.source82_before[p])).sort();
 require(same(delta,PLAN.source_authority.changed_source_paths.slice().sort()),"only aggregate, manifest and unit28 differ from complete original final82");
 require(same(SI.source_runtime,SI.source82[RUNTIME])&&same(SI.source_runtime,D.after_runtime)&&same(SI.source_runtime,ready.after_runtime),"whole actual final runtime three-identity chain");
 require(same(id3(fixed.manifest),SI.source82[MANIFEST]),"whole final manifest matches the SOURCE82 table");
 require(Array.isArray(SI.files)&&SI.files.length>0,"actual final runtime descriptor list");
 const sf=union([SI.files],"new SOURCE runtime");
 require(same(sf,SI.files)&&same(counts(sf),{file_count:SI.file_count,python_count:SI.python_count,full_file_bytes:SI.full_file_bytes}),"complete sorted new runtime descriptor census");
 require(sf.some(p=>same(p,fixed.program))&&sf.some(p=>same(p,fixed.manifest)),"actual new program and whole manifest are declared runtime inputs");
 const result=census(D,source.census_paths);
 require(manifest.runtime.path==="runtime.hepta"&&manifest.runtime.sha256===SI.source_runtime.sha256&&["functions","blocks","instructions"].every(k=>manifest.runtime[k]===result[k]),"whole final manifest agrees with explicit actual final census");
 const domain=deriveObjectDomain(x.C,SI.source82,manifest);
 return {fixed,SI,D,ready,manifest,result,domain,routes:clone(source.census_paths)};
}
function jsonDiff(before,after){
 require(same(Object.keys(before).sort(),Object.keys(after).sort()),"fixed input field set retained");
 const fields=[];let files=null;
 for(const key of Object.keys(before))if(!same(before[key],after[key])){
  if(key!=="files"){fields.push({path:[key],before:before[key],after:after[key]});continue;}
  const a=new Map(before.files.map(p=>[p.path,p])),b=new Map(after.files.map(p=>[p.path,p]));
  const removed=[],added=[],replaced=[];for(const[path,p]of a){if(!b.has(path))removed.push(p);else if(!same(p,b.get(path)))replaced.push({before:p,after:b.get(path)});}for(const[path,p]of b)if(!a.has(path))added.push(p);
  files={removed,added,replaced,unchanged:before.files.filter(p=>b.has(p.path)&&same(p,b.get(p.path)))};
  const f=new Map(a);for(const p of removed)f.delete(p.path);for(const p of added)f.set(p.path,p);for(const p of replaced)f.set(p.after.path,p.after);
  require(same([...f.values()].sort((p,q)=>p.path<q.path?-1:p.path>q.path?1:0),after.files),"complete runtime descriptor forward difference");
  for(const p of added)f.delete(p.path);for(const p of removed)f.set(p.path,p);for(const p of replaced)f.set(p.before.path,p.before);
  require(same([...f.values()].sort((p,q)=>p.path<q.path?-1:p.path>q.path?1:0),before.files),"complete runtime descriptor inverse difference");
 }
 const forward=clone(before);for(const e of fields)forward[e.path[0]]=clone(e.after);if(files)forward.files=clone(after.files);
 require(same(forward,after),"complete JSON field forward equality");
 for(const e of fields.slice().reverse())forward[e.path[0]]=clone(e.before);if(files)forward.files=clone(before.files);
 require(same(forward,before),"complete JSON field reverse equality");
 return {fields,files};
}


function derive(raws,source){
 checks=[];const x=prepare(raws),s=sourceFacts(source,x),editsB=[],editsM=[];
 const newRow={name:"shared-ua-entry",program:s.fixed.program,input:s.fixed.input,ready:s.fixed.ready,profile:s.SI.profile,read_status:PLAN.source_authority.read_status};
 let B=raws.batch_program;
 const eb=(before,after,n,label)=>{B=edit(B,before,after,n,label,editsB);};
 eb('"""Run the eight frozen SOURCE stages in order under one bounded process.\n\nThe two final stages bind the complete published BatchNorm and sealed seven-function\nSOURCE producers. The exact runtime union is fixed by the companion input.',
    '"""Run the nine frozen SOURCE stages in order under one bounded process.\n\nThe original eight stages remain complete; the ninth binds the sealed shared-UA\nSOURCE producer. The exact runtime union is fixed by the companion input.',1,"Batch complete module description");
 eb('PREFIX = "continuation/main64_final_source_cold_v1/source-cascade-v1"','PREFIX = "'+PLAN.namespace+'/source-cascade-v1"',1,"Batch namespace");
 eb('PROFILE = "main64-existing-eight-source-stages-v1"','PROFILE = "'+PLAN.batch.profile+'"',1,"Batch explicit nine-stage profile");
 eb('READ_STATUS = "PASS_COMPLETE_STOPPED_EIGHT_SOURCE_STAGES"','READ_STATUS = "'+PLAN.batch.stopped_status+'"',1,"Batch complete stopped status");
 eb('SAVED_STATUS = "PASS_SAVED_EIGHT_SOURCE_STAGES_REQUIRING_INDEPENDENT_BATCH_READ"','SAVED_STATUS = "'+PLAN.batch.saved_status+'"',1,"Batch saved status still requires independent read");
 eb('NAMES = ("remaining", "parameters", "pool", "dropout", "gather",\n         "pure-shrink", "batchnorm", "closed-round")','NAMES = ("remaining", "parameters", "pool", "dropout", "gather",\n         "pure-shrink", "batchnorm", "closed-round", "shared-ua-entry")',1,"Batch append ninth physical directory");
 const stageBefore=constant(B,"STAGE_ROWS");require(stageBefore.endsWith(")\n"),"whole original stage tuple terminator");
 eb(stageBefore,stageBefore.slice(0,-2)+"    "+JSON.stringify(newRow)+",\n)\n",1,"Batch append complete actual SOURCE row");
 eb('len(STAGE_ROWS) == 8','len(STAGE_ROWS) == 9',1,"Batch nine complete rows");
 eb('"actual sealed BN and seven-function producer rows are required"','"actual sealed nine-stage SOURCE producer rows are required"',1,"Batch bound-row explanation");
 eb('"fixed ordered eight-stage SOURCE domain"','"fixed ordered nine-stage SOURCE domain"',1,"Batch ordered domain explanation");
 eb('"final_seven_SOURCE"','"final_shared_ua_SOURCE"',1,"Batch final module label");
 eb('for index in range(7, -1, -1):','for index in range(8, -1, -1):',1,"Batch walk all nine actual parent bindings");
 eb('len(complete) == 8','len(complete) == 9',1,"Batch nine independent readbacks");
 eb('"all eight complete original readbacks in the fixed order"','"all nine complete original readbacks in the fixed order"',1,"Batch report-order explanation");
 eb('status="PASS_COMPLETE_EIGHT_ORIGINAL_SOURCE_STAGES"','status="PASS_COMPLETE_NINE_ORIGINAL_SOURCE_STAGES"',1,"Batch complete report status");
 require(reverse(B,editsB)===raws.batch_program,"whole Batch inverse to exact original");
 const bp=identityRecord(PLAN.output_paths.batch_program,B),b=clone(x.b);
 b.profile=PLAN.batch.profile;b.program=bp;b.stage_rows=x.b.stage_rows.concat([newRow]);
 b.files=union([s.SI.files,...b.stage_rows.map(r=>[r.program,r.input,r.ready]),Object.values(b.base_conv),[bp]],"actual new Batch");
 Object.assign(b,counts(b.files));
 const bmap=new Map(b.files.map(p=>[p.path,p]));for(const p of x.b.files)if(p.path!==x.b.program.path)require(bmap.has(p.path)&&same(bmap.get(p.path),p),"every original Batch runtime dependency remains complete:"+p.path);
 const BI=encode(b),bip=identityRecord(PLAN.output_paths.batch_input,BI);
 const oi=clone(x.oi);oi.source_input=s.fixed.input;oi.source_derivation=s.fixed.derivation;oi.source_ready=s.fixed.ready;oi.source82=clone(s.SI.source82);oi.manifest_runtime=clone(s.manifest.runtime);
 const OI=encode(oi),oip=identityRecord(PLAN.output_paths.object_input,OI);
 const batchRoles={program:bp,input:bip},finalRoles={program:s.fixed.program,input:s.fixed.input,derivation:s.fixed.derivation,ready:s.fixed.ready};
 let M=raws.materializer_program;
 const em=(before,after,n,label)=>{M=edit(M,before,after,n,label,editsM);};
 em('"""Materialize the fixed final closed-round observing SOURCE only.','"""Materialize the fixed final shared-UA observing SOURCE only.',1,"M complete module description");
 em('The object helper admits the actual closed-round/source82 authority. The','The object helper admits the actual shared-ua-entry/source82 authority. The',1,"M actual final authority description");
 em('PREFIX = "continuation/main64_final_source_cold_v1/observing-source-v1"','PREFIX = "'+PLAN.namespace+'/observing-source-v1"',1,"M namespace");
 em('PROFILE = "main64-final-observing-source-v1"','PROFILE = "'+PLAN.materializer.profile+'"',1,"M explicit profile");
 em('STAGE_NAMES = ("remaining", "parameters", "pool", "dropout", "gather",\n               "pure-shrink", "batchnorm", "closed-round")','STAGE_NAMES = ("remaining", "parameters", "pool", "dropout", "gather",\n               "pure-shrink", "batchnorm", "closed-round", "shared-ua-entry")',1,"M preserves eight stage names and appends ninth");
 em(constant(M,"BATCH"),"BATCH = "+JSON.stringify(batchRoles,null,4)+"\n",1,"M complete new Batch program and input");
 em(constant(M,"FINAL_SOURCE"),"FINAL_SOURCE = "+JSON.stringify(finalRoles,null,4)+"\n",1,"M actual final SOURCE authorities");
 em(constant(M,"ORIGINAL_OBJECT_INPUT"),"ORIGINAL_OBJECT_INPUT = "+JSON.stringify(oip,null,4)+"\n",1,"M actual original-object authority input");
 em('"UNBOUND: final batch, closed-round SOURCE and its real object input are required"','"UNBOUND: final batch, shared-UA SOURCE and its real object input are required"',1,"M bound-authority explanation");
 em('len(batch_binding[4]) == 8','len(batch_binding[4]) == 9',1,"M complete nine-stage binding");
 em('eight-stage','nine-stage',2,"M complete readback count explanations");
 em('batch_binding[4][7]','batch_binding[4][8]',3,"M all actual final bound-row indices");
 em('row["name"] == "closed-round"','row["name"] == "shared-ua-entry"',1,"M actual final row name");
 em('index7','index8',2,"M final-row explanation");
 em('true final closed-round authority','true final shared-UA authority',1,"M true object-input authority");
 em('parent_output / "source-cascade", 7)','parent_output / "source-cascade", 8)',1,"M independent final checked_read index");
 em('("closed-round", final_read)','("shared-ua-entry", final_read)',1,"M complete final report root");
 em('"closed-round/source82"','"shared-ua-entry/source82"',2,"M actual final source roots");
 em('"closed-round/client14"','"shared-ua-entry/client14"',2,"M actual final client roots");
 em('real final closed-round authority','real final shared-UA authority',1,"M physical object admission explanation");
 em('("source-cascade", "closed-round")','("source-cascade", "shared-ua-entry")',1,"M selected whole report paths");
 require(reverse(M,editsM)===raws.materializer_program,"whole M inverse to exact original");
 const mp=identityRecord(PLAN.output_paths.materializer_program,M),m=clone(x.m);
 m.profile=PLAN.materializer.profile;m.source_profile=s.SI.profile;m.program=mp;m.batch=batchRoles;m.final_source=finalRoles;m.original_object_input=oip;
 m.source82_before=clone(s.SI.source82);m.source82_after=clone(s.SI.source82);m.source82_after[BUILDER]=clone(x.m.source82_after[BUILDER]);
 m.client14=clone(s.SI.client14);m.source_runtime=clone(s.SI.source_runtime);m.manifest_runtime=clone(s.manifest.runtime);m.final_census=clone(s.result);m.final_census_paths=clone(s.routes);
 m.files=union([x.small.files,b.files,Object.values(m.fixed),Object.values(batchRoles),Object.values(finalRoles),[oip,mp]],"actual new M");Object.assign(m,counts(m.files));
 const MI=encode(m),mip=identityRecord(PLAN.output_paths.materializer_input,MI);
 require(same(Object.keys(m.source82_before).filter(p=>!same(m.source82_before[p],m.source82_after[p])),[BUILDER]),"observing root differs only in the already sealed builder");
 require(same(m.source82_before[BUILDER],PLAN.materializer.observing_builder_before)&&same(m.source82_after[BUILDER],PLAN.materializer.observing_builder_after),"unchanged exact75f-to05c builder substitution");
 const observingDomain=deriveObjectDomain(x.C,m.source82_after,s.manifest);
 require(same(s.domain,observingDomain),"full52-object descriptor domain transfers through unchanged64 units and manifest");
 const protectedB=protections(raws.batch_program,B,["require_bound","bind","assemble_value"],"Batch");
 const protectedM=protections(raws.materializer_program,M,["require_bound","bind","source_contract","parent_source","calculate","run_source","read_source"],"M");
 const newDefs=completePythonDefinitions(B);
 require(newDefs.find(d=>d.name==="deadline").body===x.deadline&&newDefs.find(d=>d.name==="main").body===completePythonDefinitions(raws.batch_program).find(d=>d.name==="main").body,"complete actual deadline and entrypoint bodies unchanged");
 require(same(b.stage_rows.slice(0,8),x.b.stage_rows)&&b.stage_rows[8].name==="shared-ua-entry"&&b.process_seconds===600,"all eight old stages retained plus one actual new final stage under same600 cap");
 const bdiff=jsonDiff(x.b,b),mdiff=jsonDiff(x.m,m),odiff=jsonDiff(x.oi,oi);
 const outputs=[
  {role:"batch_program",pin:bp,raw:B},
  {role:"batch_input",pin:bip,raw:BI},
  {role:"object_input",pin:oip,raw:OI},
  {role:"materializer_program",pin:mp,raw:M},
  {role:"materializer_input",pin:mip,raw:MI}
 ];
 return {status:"DERIVED_FROM_COMPLETE_ACTUAL_SOURCE_AUTHORITY_NOT_EXECUTED",outputs,
  derivation:{schema:"heptatorch.shared-ua-batch-materializer.complete-derivation.v1",preparation:PLAN_PIN,original_preimages:PLAN.fixed_preimages,actual_source:finalRoles,actual_manifest:s.fixed.manifest,
   programs:{batch:{before:PLAN.fixed_preimages.batch_program,after:bp,edits:editsB,definitions:protectedB},materializer:{before:PLAN.fixed_preimages.materializer_program,after:mp,edits:editsM,definitions:protectedM}},
   inputs:{batch:{before:PLAN.fixed_preimages.batch_input,after:bip,difference:bdiff},materializer:{before:PLAN.fixed_preimages.materializer_input,after:mip,difference:mdiff},object:{before:PLAN.fixed_preimages.object_input,after:oip,difference:odiff}},
   final_census:s.result,final_census_paths:s.routes,source82_before:m.source82_before,source82_after:m.source82_after,client14:m.client14,manifest_runtime:s.manifest.runtime,source_runtime:s.SI.source_runtime,
   descriptor_original_object_domain:s.domain,physical_original_object_domain_execution:false,
   stage_arguments:PLAN.batch.stage_arguments,stage_order:PLAN.batch.stage_names,global_process_seconds:600,actual_batch_runtime_measured:false,
   old_wrapper_preimages_retained_as_provenance_only:x.originalOwn,
   original_object_program_unchanged:PLAN.fixed_preimages.object_program,
   original14_limits:m.original14_limits,retained_files:m.retained_files,
   qualification:{actual_CPython_execution:false,actual_materialization:false,actual_cold_build:false,actual_native_execution:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false}},
  checks:checks.slice()};
}
return Object.freeze({inspect_preimages:inspectPreimages,derive,plan:clone(PLAN)});
}
