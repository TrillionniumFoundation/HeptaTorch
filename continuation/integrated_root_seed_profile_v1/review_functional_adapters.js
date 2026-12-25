(async function reviewUnifiedRootSeedAdapters(IO,H,D_PIN,WHEEL_INDEX_PIN) {
 const checks=[],whole=[],memo=new Map();function need(x,m){if(!x)throw Error(m);checks.push(m)}
 function same(a,b){if(typeof a!==typeof b||a===null||b===null)return a===b;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(typeof a==="object")return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));return a===b}
 const key=p=>p.path+"@"+p.blob_sha;
 function accept(pin,raw){const k=key(pin);if(memo.has(k))return memo.get(k);const h=H.identity(raw);for(const f of ["blob_sha","bytes","sha256"])need(h[f]===pin[f],"whole "+f+" "+k);memo.set(k,raw);whole.push(pin);return raw}
 async function read(pin){if(memo.has(key(pin)))return memo.get(key(pin));return accept(pin,await IO.read(pin))}
 async function many(pins){for(let at=0;at<pins.length;at+=8){const rows=pins.slice(at,at+8),rs=await Promise.allSettled(rows.map(async p=>({pin:p,raw:memo.has(key(p))?memo.get(key(p)):await IO.read(p)})));for(let i=0;i<rows.length;i++){if(rs[i].status!=="fulfilled")throw Error("whole input failed "+key(rows[i])+": "+rs[i].reason);accept(rs[i].value.pin,rs[i].value.raw)}}}
 function defs(t){const m=[...t.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)/gm)];return Object.fromEntries(m.map((x,i)=>[x[1],t.slice(x.index,m[i+1]?.index??t.length)]))}
 function pin3(p){return Object.fromEntries(["blob_sha","bytes","sha256"].map(k=>[k,p[k]]))}
 const D=JSON.parse(await read(D_PIN)),W=JSON.parse(await read(WHEEL_INDEX_PIN));
 need(D.schema==="heptatorch.integrated-root-seed-profile.functional-adapters.derivation.v1","exact complete adapter derivation");
 need(D.profile==="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1","explicit independent profile");
 let wheel="",offset=0;for(const [i,row] of W.parts.entries()){need(row.ordinal===i&&row.byte_offset===offset,"original wheel exact contiguous part "+i);wheel+=await read(row.pin);offset+=row.pin.bytes}
 accept({path:W.original_path,...W.identity},wheel);
 need(W.identity.blob_sha==="6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","unchanged original wheel anchor");
 await many(D.runtime.files);
 need(same(D.runtime.files.map(p=>p.path),[...new Set(D.runtime.files.map(p=>p.path))].sort()),"complete current runtime unique ordinal paths");
 need(D.runtime.files.length===D.runtime.file_count&&D.runtime.files.filter(p=>p.path.endsWith(".py")).length===D.runtime.python_count&&D.runtime.files.reduce((n,p)=>n+p.bytes,0)===D.runtime.full_file_bytes,"entire current runtime census");
 const I=JSON.parse(await read(D.producer.input)),OI=JSON.parse(await read(D.original_producer.input));
 need(same(I.after_runtime,D.source_runtime)&&same(I.after_counts,D.source_counts),"exact current source and complete counts");
 need(same(I.client14,OI.client14)&&same(I.limits,OI.limits)&&Object.keys(I.limits).length===14&&same(I.budgets,OI.budgets),"unchanged14 client bodies and14 compiler limits and all original budgets");
 need(I.external_calls===22463&&Object.keys(I.unchanged_objects).length===44,"current53 complete external-call and44-object contracts");
 let aggregate="",position=0;for(const [i,row] of I.aggregate_parts.parts.entries()){need(row.ordinal===i&&row.byte_offset===position,"original aggregate contiguous part "+i);aggregate+=await read(row.pin);position+=row.pin.bytes}
 accept(I.aggregate_parts.logical_original,aggregate);
 need(I.aggregate_parts.logical_original.blob_sha==="6fa07727fc7e885894116b6521361646363eee58","whole immutable original aggregate reconstructed independently");
 const program_results=[];
 need(D.program_routes.length===10,"ten exact ordinary program routes");
 for(const r of D.program_routes){const before=await read(r.before),after=await read(r.after);let value=before;
  for(const [i,e] of r.edits.entries()){need(typeof e.before==="string"&&typeof e.after==="string"&&e.before.length>0&&e.after.length>0&&e.before!==e.after&&Number.isInteger(e.count)&&e.count>0,"complete literal declaration "+r.role+"/"+i);need(value.split(e.before).length-1===e.count,"complete preimage count "+r.role+"/"+i);value=value.split(e.before).join(e.after)}
  need(value===after,"whole program forward "+r.role);for(const [i,e] of [...r.edits].reverse().entries()){need(value.split(e.after).length-1===e.count,"complete inverse count "+r.role+"/"+i);value=value.split(e.after).join(e.before)}need(value===before,"whole program inverse "+r.role);
  const a=defs(before),b=defs(after);need(same(Object.keys(a),Object.keys(b)),"same complete definitions "+r.role);
  need(same(Object.keys(a).filter(n=>a[n]===b[n]),r.unchanged_complete_definitions)&&same(Object.keys(a).filter(n=>a[n]!==b[n]),r.changed_complete_definitions),"complete protected/changed definition partition "+r.role);
  for(const n of r.unchanged_complete_definitions)need(a[n]===b[n],"complete unchanged "+r.role+"/"+n);
  program_results.push({role:r.role,before:r.before,after:r.after,literal_groups:r.edits.length,protected:r.unchanged_complete_definitions,changed:r.changed_complete_definitions,whole_forward_inverse:true});
 }
 const json_results=[];for(const r of D.JSON_routes){const before=JSON.parse(await read(r.before)),after=JSON.parse(await read(r.after)),value=JSON.parse(JSON.stringify(before));need(new Set(r.fields.map(x=>x.field)).size===r.fields.length,"unique JSON field ledger "+r.role);
  for(const f of r.fields){need(Object.hasOwn(value,f.field)===f.before_present&&(!f.before_present||same(value[f.field],f.before)),"complete JSON before "+r.role+"/"+f.field);if(f.after_present)value[f.field]=f.after;else delete value[f.field]}
  need(same(value,after),"complete JSON forward "+r.role);for(const f of [...r.fields].reverse()){need(Object.hasOwn(value,f.field)===f.after_present&&(!f.after_present||same(value[f.field],f.after)),"complete JSON after "+r.role+"/"+f.field);if(f.before_present)value[f.field]=f.before;else delete value[f.field]}need(same(value,before),"complete JSON inverse "+r.role);
  if(before.files){const m=new Map(after.files.map(p=>[p.path,p]));for(const pin of before.files)need(same(m.get(pin.path),pin),"original complete runtime path retained "+r.role+"/"+pin.path)}
  json_results.push({role:r.role,before:r.before,after:r.after,fields:r.fields.map(x=>x.field),whole_forward_inverse:true});
 }
 const pf=role=>D.program_routes.find(r=>r.role===role), jf=role=>D.JSON_routes.find(r=>r.role===role);
 const nf=pf("F64_native"),nb=await read(nf.before),na=await read(nf.after),bn=defs(nb),an=defs(na);
 need(same(nf.changed_complete_definitions,["integrated_client_projection"]),"sole F64 function edit is client-origin label");
 need(an.integrated_client_projection.replace('value["profile"] == CLIENT_COMPOSITION_PROFILE','value["profile"] == PROFILE_NAME')===bn.integrated_client_projection,"complete unchanged client inverse except explicit original label");
 need(na.includes('CLIENT_COMPOSITION_PROFILE = "'+D.original_profile+'"')&&na.includes('PROFILE_NAME = "'+D.profile+'"'),"original9de and current profile domains explicit");
 for(const n of ["load_inputs","exercise","comparison_observation","Live","Replay","NativeAPI","released","owner_reader","verify_transport","complete_reference","run_phase","read_phase","bind_reference","bind_profile_image","run_native","read_native","main"])need(an[n]===bn[n],"original F64 numerical/Owner/stop body "+n);
 const fn=JSON.parse(await read(jf("F64_native_input").after)),hi=JSON.parse(await read(jf("Heaviside_functional_input").after)),si=JSON.parse(await read(jf("shared_installed_runtime").after)),fi=JSON.parse(await read(jf("F64_runtime_manifest").after));
 need(fn.case_count===28&&fn.backward_attempts===46&&fn.before_None_refusals===2,"original28/46/twoBefore population");
 need(same(fn.profile_program,D.producer.program)&&same(fn.profile_input,D.producer.input)&&same(fn.client_composition,D.original_client_composition),"exact new producer with unchanged complete9de client origin");
 for(const role of ["Heaviside_native","Heaviside_parent","init","client","wrapper","installer","source_controls","functional","F64_runtime_controls"])need(pf(role).changed_complete_definitions.length===0,"all existing definitions unchanged "+role);
 need(hi.cases===52&&hi.primary_calls===104&&hi.reference_successes===100&&hi.shape_refusals===4&&hi.continuations===4&&hi.native_operations===108&&hi.source_controls===19,"complete original52/104/4 functional population");
 need(same(hi.phase_seconds,{source:600,"source-read":600,reference:2040,native:600})&&hi.serial_phase_seconds===3840,"original four functional child caps");
 need(same(hi.client14,I.client14)&&same(si.complete_client14,I.client14),"one complete unchanged final14 across all consumers");
 need(same(si.producer.program,D.producer.program)&&same(si.producer.input,D.producer.input)&&same(si.producer.source_runtime,I.after_runtime)&&same(si.producer.source_counts,I.after_counts),"complete installed producer identity and count binding");
 need(same(hi.programs.profile_reader,D.producer.program)&&same(hi.inputs.profile,D.producer.input)&&same(hi.source_runtime,I.after_runtime)&&same(hi.runtime_counts,I.after_counts),"complete Heaviside producer binding");
 need(same(fi.profile_program,D.producer.program)&&same(fi.profile_input,D.producer.input),"complete F64 runtime producer binding");
 need(si.entry_contracts.source_controls===21&&si.entry_contracts.original_functional_examples===3&&si.entry_contracts.session_binary_override_allowed===false&&si.entry_contracts.session_expected_sha256_override_allowed===false,"original21/three smoke and compulsory observed SHA");
 const runtime=new Map(D.runtime.files.map(p=>[p.path,p]));for(const [label,x] of [["F64",fi],["Heaviside",hi],["installed",si]]){need(same(x.files.map(p=>p.path),[...new Set(x.files.map(p=>p.path))].sort()),"sorted exact "+label+" runtime");need(x.file_count===x.files.length&&x.python_count===x.files.filter(p=>p.path.endsWith(".py")).length&&x.full_file_bytes===x.files.reduce((n,p)=>n+p.bytes,0),"full "+label+" census");for(const p of x.files)need(same(runtime.get(p.path),p),"complete nested "+label+" runtime "+p.path)}
 for(const p of I.files)need(same(runtime.get(p.path),p),"complete current producer dependency "+p.path);
 const producerBefore=defs(await read(D.original_producer.program)),producerAfter=defs(await read(D.producer.program));
 for(const n of ["source_value","read_source","read_profile","build_profile","main","run_process","verify_cold","stopped","compare_builds"])need(producerBefore[n]===producerAfter[n],"complete producer/consumer API remains "+n);
 need(hi.source_semantics_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&hi.actual_oracle_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","reference source and actual original wheel remain separate");
 return {schema:"heptatorch.integrated-root-seed-profile.functional-adapters.hosted-review.v1",status:"PASS_COMPLETE_ADAPTER_SOURCE_BINDING_REPLAY_ONLY",derivation:D_PIN,profile:D.profile,producer:D.producer,source_runtime:D.source_runtime,source_counts:D.source_counts,checks,check_count:checks.length,whole_inputs:whole,whole_input_count:whole.length,whole_input_bytes:whole.reduce((n,p)=>n+p.bytes,0),program_routes:program_results,JSON_routes:json_results,workloads:D.workloads,API:D.API,qualifications:{CPython_executed:false,HIA_compiled:false,Torch_executed:false,native_numeric_qualification:false,full_PyTorch_qualification:false,ancestor_qualification_transferred:false},bounds:"Exact full code/identity/source-interface replay; original F64, Heaviside, SOURCE and Owner cases are unchanged and require real execution on this producer."};
})