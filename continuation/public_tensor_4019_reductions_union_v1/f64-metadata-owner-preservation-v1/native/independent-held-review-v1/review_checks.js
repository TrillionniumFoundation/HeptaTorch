function createHeldSourceReview(H) {
function canonical(o){if(Array.isArray(o))return o.map(canonical);if(o&&typeof o==="object")return Object.fromEntries(Object.keys(o).sort().map(k=>[k,canonical(o[k])]));return o;}
function charAtByte(s,n){let b=0,j=0;for(const c of s){if(b===n)return j;b+=H.utf8(c).length;j+=c.length;if(b>n)throw Error("nonboundary");}if(b===n)return j;throw Error("out of range");}
function replay(raw,edits,reverse){for(const e of(reverse?[...edits].reverse():edits)){const old=reverse?e.after:e.before,nu=reverse?e.before:e.after,off=reverse?e.offset_in_current_after_bytes:e.offset_in_current_before_bytes,k=charAtByte(raw,off);if(raw.slice(k,k+old.length)!==old)throw Error("literal: "+e.role);for(const[rawLit,id]of[[e.before,e.before_identity],[e.after,e.after_identity]]){const actual=H.identity(rawLit);for(const key of["blob_sha","bytes","sha256"])if(id?.[key]!==undefined&&id[key]!==actual[key])throw Error("literal identity "+e.role+" "+key);}raw=raw.slice(0,k)+nu+raw.slice(k+old.length);}return raw;}
function steps(raw){const spans=[...raw.matchAll(/^      - name: (.+)$/gm)].map(m=>({name:m[1],start:m.index}));return spans.map((r,i)=>({...r,raw:raw.slice(r.start,i+1<spans.length?spans[i+1].start:raw.length)}));}
function pyhere(raw){const lines=raw.split("\n"),out=[];for(let i=0;i<lines.length;i++){const m=lines[i].match(/<<['"]?(PY[A-Za-z0-9_]*|PROOF_SOURCE)['"]?\s*$/);if(!m)continue;let j=i+1;while(j<lines.length&&lines[j].trim()!==m[1])j++;if(j===lines.length)throw Error("unterminated "+m[1]);const width=lines[j].length-lines[j].trimStart().length,source=lines.slice(i+1,j).map(x=>x.startsWith(" ".repeat(width))?x.slice(width):x).join("\n")+"\n";out.push({delimiter:m[1],line:i+1,source,identity:H.identity(source)});i=j;}return out;}
function review(ready, bodies) {
  const checks=[];
  function need(x,n){if(!x)throw Error(n);checks.push(n);}
  function eq(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
  function body(pin){const raw=bodies[pin.blob_sha];need(typeof raw==="string","whole body "+pin.path);need(eq(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}),"three identities "+pin.path);return raw;}
  function role(name){return ready.files.find(r=>r.role===name).after;}
  const op=JSON.parse(body(role("orchestration_proof"))),ip=JSON.parse(body(role("inventory_proof"))),wp=JSON.parse(body(role("workflow_proof"))),ap=JSON.parse(body(role("archive_plan"))),inventory=JSON.parse(body(role("inventory")));
  const routes=[...op.routes,{role:"inventory",before:ip.before,after:ip.after,edits:ip.edits},{role:"workflow",before:wp.before,after:wp.after,edits:wp.edits}];
  need(routes.length===7&&routes.reduce((n,r)=>n+r.edits.length,0)===51,"seven whole routes fifty-one literals");
  for(const r of routes){const a=body(r.before),b=body(r.after);need(replay(a,r.edits,false)===b,"forward "+r.role);need(replay(b,r.edits,true)===a,"inverse "+r.role);}
  const oldwf=body(wp.before),newwf=body(wp.after),oldsteps=steps(oldwf),newsteps=steps(newwf),oldpy=pyhere(oldwf),newpy=pyhere(newwf);
  need(oldsteps.length===65&&newsteps.length===66,"65 to66 complete steps");
  need(oldsteps.filter(o=>newsteps.some(n=>n.raw===o.raw)).length===47,"47 whole original steps");
  need(oldpy.length===19&&newpy.length===19,"nineteen embedded Python bodies");
  need(oldpy.filter((p,i)=>p.source===newpy[i].source).length===17,"seventeen unchanged embedded Python");
  for(let i=0;i<19;i++){need(eq(newpy[i].identity,wp.actual_embedded_programs[i].candidate),"declared current Python "+i);need(eq(oldpy[i].identity,wp.actual_embedded_programs[i].parent),"declared original Python "+i);}
  const previous=JSON.parse(body(ip.before)),map=new Map(inventory.files.map(p=>[p.path,p]));need(previous.files.length===789&&inventory.files.length===965&&map.size===965,"789 to965 distinct input pins");
  let last=-1;for(const p of previous.files){const at=inventory.files.findIndex(q=>q.path===p.path);need(eq(map.get(p.path),p)&&at>last,"complete original row and order "+p.path);last=at;}
  need(inventory.files.filter(p=>p.path.endsWith(".py")).length===354,"354 Python inputs");need(inventory.files.filter(p=>p.path.endsWith(".sh")).length===3,"three shell inputs");
  let bound=body(op.routes[0].before);for(const e of op.complete_launcher_binding_occurrences){need(bound.split(e.before).length-1===e.occurrences,"launcher occurrences "+e.role+"."+e.field);bound=bound.split(e.before).join(e.after);}need(bound===body(op.routes[0].after),"launcher only exact binding changes");
  const launch=body(role("launcher")),scheduler=launch.slice(launch.indexOf('launch="$UNION_SCOPE/collector-launch"')-1);need(eq(H.identity(scheduler),op.whole_original_scheduler_unchanged),"complete original scheduler");
  const post=pyhere(launch);need(post.length===2&&post.every((p,i)=>eq(p.identity,op.complete_original_postvalidators[i])),"both complete original postvalidators");
  const unique=[...new Set(ap.requested_complete_paths)].sort((a,b)=>a.split("/").length-b.split("/").length||(a<b?-1:a>b?1:0)),selected=[],covered=[];for(const p of unique){const ancestor=selected.find(s=>p.startsWith(s+"/"));if(ancestor)covered.push({requested:p,retained_whole_under:ancestor});else selected.push(p);}
  need(unique.length===1315&&selected.length===1289&&covered.length===26,"archive population");need(eq(selected,ap.selected_disjoint_complete_paths)&&eq(covered,ap.covered_only_by_complete_ancestor),"complete archive selection recomputed");
  const original=JSON.parse(body(ap.original_configuration));need(original.source_files.length===447,"original447 archive inputs");for(const p of original.source_files.concat(inventory.files))need(ap.requested_complete_paths.includes("workspace/.frontend/"+p.path),"full archive source "+p.path);
  need(selected.filter(p=>p===ap.shared_complete_build_scope).length===1,"shared two-cold build once");
  const activation=JSON.parse(body(role("activation_input"))),program=body(role("activation_program"));
  function pyJSON(name){const line=program.split("\n").find(x=>x.startsWith(name+" = json.loads("));return JSON.parse(JSON.parse(line.slice((name+" = json.loads(").length,-1)));}
  need(eq(pyJSON("TARGETS"),activation.targets)&&eq(pyJSON("CONTRACTS"),activation.actual_report_contracts),"complete embedded target and contract equality");
  need(activation.native_activation_enabled===false&&eq(activation.pending_report_roles,["diagnostics","native_layout"]),"HELD two pending roles");
  need(program.indexOf('"HELD candidate cannot launch native qualification"')<program.indexOf("for key, target in TARGETS.items()"),"HELD rejection precedes target reading");
  let predicates=0;for(const[role,e]of Object.entries(activation.actual_source_reports)){const actual=JSON.parse(body(e.report)),contract=activation.actual_report_contracts[role];need(actual.schema===contract.schema&&actual.status===contract.status,"original actual successful report "+role);for(const[k,v]of Object.entries(contract.equal)){need(typeof actual[k]===typeof v&&eq(actual[k],v),"actual predicate "+role+"."+k);predicates++;}}
  need(predicates===107,"107 whole actual report predicates plus10 schema/status");
  const completion=body(role("completion")),fixed=completion.slice(completion.indexOf("fixed=[")+6,completion.indexOf("\nreports=[]"));need([...fixed.matchAll(/\("([^"]+)","([^"]+)"\)/g)].length===10,"ten fresh complete SOURCE reports");
  need(newsteps.findIndex(s=>s.raw.includes("verify_native_source_completion.py"))===18,"completion step18");need(newsteps.findIndex(s=>s.name==="Build and verify fresh bootstrap tools under the original supervisor")===25,"first HIA step25");
  const header=newwf.slice(0,newwf.indexOf("jobs:"));need(header.includes("workflow_dispatch:")&&!/\n\s+(push|pull_request|schedule):/.test(header),"HELD manual-only trigger");
  const emitter=body(ready.original_priority_error_emitter),start=emitter.indexOf("ROLES=json.loads(r'''")+"ROLES=json.loads(r'''".length,end=emitter.indexOf("''')",start),roles=JSON.parse(emitter.slice(start,end));
  need(roles.source.length===26&&roles.native.length===81,"all SOURCE26 and native53 pluspriority28");need(roles.native.slice(0,28).every(([r,p])=>/stderr|runner/.test(r+" "+p)),"priority errors and runners first28");
  need(emitter.includes("LIMIT=2097152"),"original2MiB console budget");
  return {status:"PASS_INDEPENDENT_HELD_SOURCE_REVIEW_NO_NATIVE_QUALIFICATION",checks:checks.length,complete_route_count:7,complete_literal_count:51,full_original_step_count:47,unchanged_embedded_Python:17,declared_input_count:965,original_input_rows:789,added_input_rows:176,actual_report_predicates:107,actual_native:false,actual_CPython:false,full_PyTorch_qualification:false};
}
return {review};
}
