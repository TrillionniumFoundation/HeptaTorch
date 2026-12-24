function reviewFloat32CallDomain(I,B,H) {
 const need=(v,m)=>{if(!v)throw Error(m);}; const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole source "+p.path);const id=H.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===p[k]),"whole source identity "+p.path);return raw;}
 function parse(raw){
  const exports=raw.match(/^exports\(([^)]*)\)$/m);need(exports,"exports");
  const params=s=>s?s.split(",").map(x=>{const a=x.split(":");need(a.length===2&&a[0]&&a[1],"typed parameter");return {name:a[0],type:a[1]};}):[];
  const re=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([^)]*)\))$/gm;
  const starts=[...raw.matchAll(re)],signatures={},definitions={},blocks={};
  for(let k=0;k<starts.length;k++){
   const x=starts[k],n=x[1],text=raw.slice(x.index,starts[k+1]?.index??raw.length);need(!signatures[n],"unique function");
   signatures[n]={args:params(x[2]),returns:x[3]?x[3].split(","):[],effects:x[4].split(","),external:x[5]==="external()",entry:x[6]||null};
   if(signatures[n].external)continue;
   need(text.endsWith("end\n"),"complete definition "+n);definitions[n]=text;blocks[n]={};
   const bb=[...text.matchAll(/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/gm)];
   for(let j=0;j<bb.length;j++){const y=bb[j];need(!blocks[n][y[1]],"unique block");blocks[n][y[1]]={params:params(y[2]),body:text.slice(y.index+y[0].length+1,bb[j+1]?.index??text.length-4)};}
   need(blocks[n][signatures[n].entry],"entry exists");
  }
  return {signatures,definitions,blocks,exports:exports[1]?exports[1].split(","):[]};
 }

 const abi=s=>[s.args.map(x=>x.type),s.returns,s.effects];
 function split(raw){const p=parse(raw);const first=raw.indexOf("\n")+1,second=raw.indexOf("\n",first)+1;const heads=[...raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]+$/gm)];need(first>0&&second>first&&raw.slice(first,second).startsWith("exports("),"whole source header");const records=heads.map((m,n)=>({name:m[1],raw:raw.slice(m.index,heads[n+1]?.index??raw.length),external:p.signatures[m[1]].external,start:m.index,end:heads[n+1]?.index??raw.length}));need(raw.slice(0,second)+records.map(x=>x.raw).join("")===raw,"whole source decomposition");return{parsed:p,module:raw.slice(0,first),exports:raw.slice(first,second),records};}
 function compose(ownerRaw,probeRaw){
  const o=split(ownerRaw),p=split(probeRaw);need(equal(o.parsed.exports,["step","close"])&&Object.keys(o.parsed.definitions).length===10,"original ten Owner definitions");need(equal(p.parsed.exports,["probe"])&&equal(Object.keys(p.parsed.definitions),["probe"]),"one whole original probe");
  const retained=[],decisions=[];for(const r of p.records.filter(x=>x.external)){const prior=o.parsed.signatures[r.name];if(prior)need(equal(abi(prior),abi(p.parsed.signatures[r.name])),"whole probe shared ABI "+r.name);if(!prior)retained.push(r);decisions.push({name:r.name,action:prior?(prior.external?"equal_ABI_shared_external":"local_definition_replaces_external"):"new_external_copied_verbatim",complete_original_declaration:r.raw});}
  need(equal(decisions.filter(x=>x.action==="local_definition_replaces_external").map(x=>x.name),["step"]),"only original probe step import becomes local");
  const chunks=[{origin:"owners",label:"module",raw:o.module},{origin:"generated",label:"exports",raw:"exports(step,close,probe)\n"},...o.records.filter(x=>x.external).map(r=>({origin:"owners",label:r.name,raw:r.raw})),...retained.map(r=>({origin:"probe",label:r.name,raw:r.raw})),...o.records.filter(x=>!x.external).map(r=>({origin:"owners",label:r.name,raw:r.raw})),...p.records.filter(x=>!x.external).map(r=>({origin:"probe",label:r.name,raw:r.raw}))];
  let cursor=0;const ranges=chunks.map(x=>{const row={origin:x.origin,label:x.label,start:cursor,end:cursor+x.raw.length,identity:H.identity(x.raw)};cursor+=x.raw.length;return row;});const joint=chunks.map(x=>x.raw).join("");const j=parse(joint);
  for(const s of [o,p])for(const [name,raw]of Object.entries(s.parsed.definitions)){need(j.definitions[name]===raw&&equal(abi(j.signatures[name]),abi(s.parsed.signatures[name])),"whole joint body/ABI "+name);}
  for(const [origin,s,raw]of [["owners",o,ownerRaw],["probe",p,probeRaw]]){const restored=s.module+s.exports+s.records.map(r=>{const rows=ranges.filter(x=>x.origin===origin&&x.label===r.name);if(rows.length){need(rows.length===1,"unique source inverse interval");const q=rows[0];need(joint.slice(q.start,q.end)===r.raw,"entire inverse source interval");return joint.slice(q.start,q.end);}need(origin==="probe"&&r.external&&!retained.includes(r),"only omitted duplicate external retained verbatim");return r.raw;}).join("");need(restored===raw,"full source inverse "+origin);}
  return{raw:joint,identity:H.identity(joint),ranges,decisions,owner_inverse:H.identity(ownerRaw),probe_inverse:H.identity(probeRaw),whole_forward_inverse:true};
 }
 function count(units){
  const parsed=Object.fromEntries(units.map(u=>[u.name,parse(u.raw)])),providers={},edges={},rows=[];
  for(const u of units){const p=parsed[u.name];for(const n of p.exports){need(p.definitions[n]&&!providers[n],"one whole exported provider "+n);providers[n]={unit:u.name,signature:p.signatures[n]};}}
  const counts={units:units.length,definitions:0,exports:Object.keys(providers).length,signatures:0,calls:0,external_declarations:0,external_calls:0,complete_source_bytes:units.reduce((s,u)=>s+H.identity(u.raw).bytes,0)};
  for(const u of units){const p=parsed[u.name],row={unit:u.name,identity:H.identity(u.raw),definitions:Object.keys(p.definitions).length,exports:p.exports.length,signatures:Object.keys(p.signatures).length,calls:0,external_calls:0,external_declarations:0};for(const [name,s]of Object.entries(p.signatures))if(s.external){need(providers[name]&&equal(abi(s),abi(providers[name].signature)),"complete external ABI "+u.name+"/"+name);row.external_declarations++;}
   for(const [name,raw]of Object.entries(p.definitions)){const id=u.name+"::"+name;edges[id]=[];for(const m of raw.matchAll(/"function":"([^"]+)"/g)){const s=p.signatures[m[1]];need(s,"every call declared");row.calls++;if(s.external)row.external_calls++;edges[id].push((s.external?providers[m[1]].unit:u.name)+"::"+m[1]);}}
   for(const key of ["definitions","signatures","calls","external_calls","external_declarations"])counts[key]+=row[key];rows.push(row);
  }
  const visited={};function walk(id){need(visited[id]!==1,"acyclic complete graph");if(visited[id]===2)return;need(edges[id],"whole called definition");visited[id]=1;edges[id].forEach(walk);visited[id]=2;}Object.keys(edges).forEach(walk);counts.global_DFS_visited=Object.keys(visited).length;return{counts,complete_unit_counts:rows};
 }
 const beforeManifest=JSON.parse(read(I.parent_units)),afterManifest=JSON.parse(read(I.current_units)),beforeOwner=read(I.parent_owner),afterOwner=read(I.current_owner),probe=read(I.original_probe);
 const beforeUnits=beforeManifest.complete_units.map(r=>({name:r.name,raw:read(r.candidate)})),afterUnits=afterManifest.complete_units.map(r=>({name:r.name,raw:read(r.candidate)}));
 need(beforeUnits.length===64&&afterUnits.length===64&&beforeUnits.filter((u,n)=>u.raw===afterUnits[n].raw&&u.name===afterUnits[n].name).length===63,"whole64 exact63 unchanged");
 const before=count(beforeUnits),after=count(afterUnits);
 const jointBefore=compose(beforeOwner,probe),jointAfter=compose(afterOwner,probe);
 const probeBefore=count(beforeUnits.map(u=>u.name==="owners"?{name:"owners_probe",raw:jointBefore.raw}:u)),probeAfter=count(afterUnits.map(u=>u.name==="owners"?{name:"owners_probe",raw:jointAfter.raw}:u));
 const fixedMain={units:64,definitions:4047,exports:4030,signatures:9773,calls:45478,external_declarations:5726,external_calls:31889,global_DFS_visited:4047};const fixedProbe={units:64,definitions:4048,exports:4031,calls:45486,external_calls:31896,global_DFS_visited:4048};
 for(const [label,a,b,fixed]of [["main",before,after,fixedMain],["probe",probeBefore,probeAfter,fixedProbe]]){for(const[k,v]of Object.entries(fixed))need(a.counts[k]===v&&b.counts[k]===v,"fixed whole original/current "+label+"/"+k);for(const k of Object.keys(a.counts))if(k!=="complete_source_bytes")need(a.counts[k]===b.counts[k],"entire original/current count equality "+label+"/"+k);need(b.counts.complete_source_bytes-a.counts.complete_source_bytes===423,"sole source byte growth");}
 const bo=parse(beforeOwner),ao=parse(afterOwner);for(const n of Object.keys(bo.definitions)){need(equal(abi(bo.signatures[n]),abi(ao.signatures[n])),"every original Owner ABI");need(equal([...bo.definitions[n].matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]),[...ao.definitions[n].matchAll(/"function":"([^"]+)"/g)].map(x=>x[1])),"every complete ordered Owner call sequence");}
 return{schema:"heptatorch.float32-metadata-owner-preservation.complete-call-domain-review.v1",status:"PASS_HOSTED_COMPLETE_SOURCE_CALL_DOMAIN_ONLY",main_before:before,main_after:after,probe_before:probeBefore,probe_after:probeAfter,complete_original_probe_composition:jointBefore,complete_current_probe_composition:jointAfter,strict_global_relocation_limit:32768,normal_native_expected_relocations_per_cold:31889,original_owner_probe_expected_relocations_per_cold:31896,public_probe_expected_relocations_per_cold:31896,statistics_are_fixed_not_adaptive:true,all_original_calls_and_ABIs_unchanged:true,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,native_qualification_granted:false};
}
