"use strict";
/* Independent replay of exactly the 1103 previously executed static predicates.
   IO.read must return full UTF-8 only after checking blob SHA1, byte count, SHA256.
   No Python, Bash, SOURCE workflow, native process or numerical suite is executed. */
async function reviewScheduledInterfaces(H, IO, inputPin) {
 const input = JSON.parse(await IO.read(inputPin));
 if(input.schema !== "heptatorch.native130.scheduled-interface-peer-inputs.v1") throw Error("fixed peer input");
 const raw={}, pins={}, byPath={};
 for(const row of input.files){pins[row.role]=row.pin;raw[row.role]=await IO.read(row.pin);byPath[row.pin.path]=row;}
 const get=r=>JSON.parse(raw[r]);
 const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
 const eq=(a,b)=>canon(a)===canon(b);
 const readPin=p=>{const row=byPath[p.path];if(!row||!eq(row.pin,p))throw Error("missing whole route endpoint "+p.path);return raw[row.role];};
 function topRegions(s){const m=[...s.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/gm)],o={};for(let i=0;i<m.length;i++){if(o[m[i][1]]!==undefined)throw Error("duplicate top-level "+m[i][1]);o[m[i][1]]=s.slice(m[i].index,i+1<m.length?m[i+1].index:s.length);}return o;}
 function binding(s,name){const line=s.split("\n").find(l=>l.startsWith(name+" = json.loads("));if(!line)throw Error("missing binding "+name);const a=line.slice((name+" = json.loads(").length,-1);if(a.startsWith("r'''")&&a.endsWith("'''"))return JSON.parse(a.slice(4,-3));if(a.startsWith('r"""')&&a.endsWith('"""'))return JSON.parse(a.slice(4,-3));return JSON.parse(JSON.parse(a));}
 const sections={};
 {
  const R=get("workflow_derivation").route,before=raw.original_workflow,after=raw.workflow;
  let x=before;const checks=[],ck=(name,ok)=>{checks.push({name,pass:!!ok});if(!ok)throw Error(name)};
  for(const [i,e]of R.edits.entries()){const p=x.indexOf(e.before);ck("workflow forward unique "+i,p>=0&&x.indexOf(e.before,p+1)<0);ck("workflow forward offset "+i,H.utf8(x.slice(0,p)).length===e.offset_in_current_before_bytes);x=x.slice(0,p)+e.after+x.slice(p+e.before.length);ck("workflow after offset "+i,H.utf8(x.slice(0,p)).length===e.offset_in_current_after_bytes);}
  ck("workflow whole forward endpoint",x===after);
  for(const [i,e]of [...R.edits].reverse().entries()){const p=x.indexOf(e.after);ck("workflow reverse unique "+i,p>=0&&x.indexOf(e.after,p+1)<0);x=x.slice(0,p)+e.before+x.slice(p+e.after.length);}
  ck("workflow whole reverse endpoint",x===before);
  const names=s=>[...s.matchAll(/^      - name: (.*)$/gm)].map(m=>m[1]),oldnames=names(before),newnames=names(after);
  const inserted=["Verify the complete current public probe guard and original SOURCE reports","Execute all nine actual Bash bounded scheduler SOURCE scenarios","Verify all seven current call bodies and strict same-job SOURCE prerequisites"];
  ck("all72 original step names/order",JSON.stringify(newnames.filter(n=>!inserted.includes(n)))===JSON.stringify(oldnames));
  ck("exact72 old75 new",[oldnames.length,newnames.length].join(",")==="72,75");
  sections.Workflow=checks;
 }
 {
  const C=get("checkout"),O=get("original_inventory"),S=get("source_input"),F=binding(raw.source_program,"FIXED");
  const checks=[],ck=(name,a,b=true)=>{const pass=eq(a,b);checks.push({name,pass});if(!pass)throw Error(name)};
  ck("original inventory1047 count",O.files.length,1047);ck("all original1047 ordered pins",C.files.slice(0,1047),O.files);
  ck("current1115 count",C.files.length,1115);ck("current1115 unique",new Set(C.files.map(p=>p.path)).size,1115);
  ck("source718 count",S.files.length,718);ck("source718 unique",new Set(S.files.map(p=>p.path)).size,718);ck("source289 Python",S.files.filter(p=>p.path.endsWith(".py")).length,289);
  ck("source FIXED exact",S.fixed,F);ck("source own program",S.program,get("binding_input").source_program);
  const registry=Object.fromEntries(C.files.map(p=>[p.path,p]));
  for(const p of S.files)ck("complete SOURCE pin in current checkout:"+p.path,registry[p.path],p);
  const NI=get("binding_input");
  for(const p of [NI.program,NI.source_program,NI.source_input,NI.coordinator,NI.root_tail,NI.root_coordinator,NI.scheduler_source,NI.scheduler_contract,NI.public_probe_gate,NI.public_probe_input,NI.public_fixture,...Object.values(NI.outer_inputs)])ck("exact direct integration input:"+p.path,registry[p.path],p);
  ck("current392 Python",C.files.filter(p=>p.path.endsWith(".py")).length,392);ck("current6 shell",C.files.filter(p=>p.path.endsWith(".sh")).length,6);
  sections.Inventory=checks;
 }
 {
  const D=get("coordinator_derivation"),I=get("binding_input"),original=raw.original_coordinator,scheduled=raw.root_coordinator,current=raw.coordinator,tail=raw.root_tail,anchor='\nlaunch="$UNION_SCOPE/collector-launch"\n';
  const checks=[],ck=(name,ok)=>{checks.push({name,pass:!!ok});if(!ok)throw Error(name)};
  for(const [role,s]of Object.entries({original,scheduled,current}))ck(role+" unique anchor",s.split(anchor).length===2);
  const before=original.slice(0,original.indexOf(anchor)),after=current.slice(0,current.indexOf(anchor));
  ck("whole26701 old prefix",H.utf8(before).length===26701&&eq(H.identity(before),D.original_prefix));
  ck("root schedule prefix+tail",scheduled===before+tail);ck("current exact full root tail",current.slice(current.indexOf(anchor))===tail);
  const funcs=s=>{const m=[...s.matchAll(/^run_([a-z0-9_]+)\(\) \{$/gm)];return m.map((v,i)=>({name:"run_"+v[1],raw:s.slice(v.index,i+1<m.length?m[i+1].index:s.length)}));};
  const olds=funcs(before),news=funcs(after);ck("seven actual full functions",olds.length===7&&news.length===7&&D.complete_seven_functions.length===7);
  const first=before.indexOf("run_core_mean() {");ck("whole prelude preserved",after.slice(0,after.indexOf("run_core_mean() {"))===before.slice(0,first));
  for(let i=0;i<7;i++){
   const a=olds[i],b=news[i],d=D.complete_seven_functions[i];
   ck("function "+i+" names",a.name===b.name&&a.name===d.name);ck(a.name+" complete endpoints",a.raw===d.before&&b.raw===d.after);ck(a.name+" complete identities",eq(H.identity(a.raw),d.before_identity)&&eq(H.identity(b.raw),d.after_identity));
   let v=a.raw;
   for(const [j,r]of d.replacements.entries()){
    ck(a.name+" replacement declared"+j,I.fixed_pin_bindings.some(p=>eq(p.before,r.pin_before)&&eq(p.after,r.pin_after))&&["path","blob_sha","sha256"].includes(r.field));
    ck(a.name+" replacement exact tokens"+j,r.before===r.pin_before[r.field]&&r.after===r.pin_after[r.field]&&r.before!==r.after);
    ck(a.name+" exact occurrence"+j,v.split(r.before).length-1===r.occurrences);
    v=v.split(r.before).join(r.after);
   }
   ck(a.name+" only fixed substitutions",v===b.raw);
  }
  ck("entire seven coordinator reconstruction",before.slice(0,first)+news.map(x=>x.raw).join("")+tail===current);
  const SR=topRegions(raw.source_program),GR=topRegions(raw.gate);
  for(const h of ["need","identity","wanted","decode","encode","physical","whole","write","error_record","Inputs","source_module"])ck("complete original SOURCE helper "+h,SR[h]===GR[h]);
  const archOld=topRegions(raw.old_archive),archNew=topRegions(raw.archive),emitOld=topRegions(raw.old_emitter),emitNew=topRegions(raw.emitter);
  for(const [role,o,n]of [["archive",archOld,archNew],["emitter",emitOld,emitNew]]){ck(role+" definition set",eq(Object.keys(o),Object.keys(n)));for(const key of Object.keys(o)){const body=x=>role==="emitter"&&key==="controls"?x.slice(0,x.indexOf("\nROLES=")):x;ck(role+" full original function "+key,body(o[key])===body(n[key]));}}
  sections.Coordinator=checks;
 }
 {
  const layout=get("source_layout_derivation"),integrations=get("integration"),D=get("coordinator_derivation");
  const rowlist=[...layout.routes,...integrations.routes.filter(r=>r.role==="archive"||r.role==="emitter"),D.original_route,D.scheduled_root_route];
  const checks=[],ck=(name,ok)=>{checks.push({name,pass:!!ok});if(!ok)throw Error(name)};
  for(let ri=0;ri<rowlist.length;ri++){
   const r=rowlist[ri],a=readPin(r.before),b=readPin(r.after);let x=a;
   for(let j=0;j<r.edits.length;j++){const e=r.edits[j],p=x.indexOf(e.before);ck("route"+ri+" forward unique"+j,p>=0&&x.indexOf(e.before,p+1)<0);ck("route"+ri+" forward offset"+j,H.utf8(x.slice(0,p)).length===e.offset_in_current_before_bytes&&e.offset_in_current_after_bytes===e.offset_in_current_before_bytes);x=x.slice(0,p)+e.after+x.slice(p+e.before.length);}
   ck("route"+ri+" entire forward",x===b);
   for(const [j,e]of [...r.edits].reverse().entries()){const p=x.indexOf(e.after);ck("route"+ri+" reverse unique"+j,p>=0&&x.indexOf(e.after,p+1)<0);x=x.slice(0,p)+e.before+x.slice(p+e.after.length);}
   ck("route"+ri+" entire inverse",x===a);
  }
  function roles(s){const line=s.split("\n").find(l=>l.startsWith("ROLES=json.loads(r'''"));return JSON.parse(line.slice("ROLES=json.loads(r'''".length,-4));}
  const nowRoles=roles(raw.emitter),oldRoles=roles(raw.old_emitter),scope=integrations.emission_scope;
  ck("original emitter roles bound",JSON.stringify(oldRoles)===JSON.stringify(scope.original));
  ck("current emitter roles bound",JSON.stringify(nowRoles)===JSON.stringify(scope.current));
  for(const phase of ["source","native"]){ck("all original "+phase+" role/order prefix",JSON.stringify(nowRoles[phase])===JSON.stringify([...scope.additions[phase],...oldRoles[phase]]));ck("unique "+phase+" labels",new Set(nowRoles[phase].map(x=>x[0])).size===nowRoles[phase].length);ck("unique "+phase+" paths",new Set(nowRoles[phase].map(x=>x[1])).size===nowRoles[phase].length);}
  ck("shared original2MiB cap",raw.emitter.includes("LIMIT=2*1024*1024")||raw.emitter.includes("LIMIT = 2 * 1024 * 1024")||/LIMIT\s*=\s*2097152/.test(raw.emitter));
  sections.Route=checks;
 }
 return {schema:"heptatorch.native130.scheduled-interface-peer-finding.v1",status:"PASS_INDEPENDENT_STATIC_INTERFACE_REVIEW_ONLY",substantive_predicates:Object.values(sections).reduce((s,r)=>s+r.length,0),all_passed:Object.values(sections).flat().every(r=>r.pass),sections,whole_program_input_files:input.files.length,whole_program_input_bytes:input.files.reduce((s,r)=>s+r.pin.bytes,0),workflow:pins.workflow,source_gate:pins.gate,binding_input:pins.binding_input,actual_hosted_JS_replay:true,actual_CPython:false,actual_Bash:false,actual_SOURCE:false,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false};
}
