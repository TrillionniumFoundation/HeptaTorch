(function createProjectionReuseColdDeriver(H) {
"use strict";
const NS="continuation/main64_nll_projection_reverse_reuse_v1/",checks=[];
function need(ok,label){if(!ok)throw Error("projection-reuse-cold: "+label);checks.push({label,pass:true});}
function same(a,b){if(typeof a!==typeof b)return false;if(Object.is(a,b))return true;if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
const copy=x=>JSON.parse(JSON.stringify(x)),encode=x=>JSON.stringify(x,null,2)+"\n",pin=(path,raw)=>({path,...H.identity(raw)});
function valid(p,nonempty=false){need(p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(s=>s!==""&&s!=="."&&s!==".."),"complete relative pin");need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&(!nonempty||p.bytes>0),"complete three identities");if(p.bytes===0){const e=H.identity("");need(p.blob_sha===e.blob_sha&&p.sha256===e.sha256,"exact zero-byte fixture");}}
function verify(r,label,json=false){valid(r.pin,true);need(typeof r.raw==="string"&&same(H.identity(r.raw),{blob_sha:r.pin.blob_sha,bytes:r.pin.bytes,sha256:r.pin.sha256}),"whole "+label);return json?JSON.parse(r.raw):r.raw;}
function union(groups){const m=new Map();for(const group of groups)for(const p of group){valid(p);const q=m.get(p.path);need(!q||same(q,p),"one identity at "+p.path);m.set(p.path,p);}return Array.from(m.keys()).sort().map(k=>copy(m.get(k)));}
const counts=r=>({file_count:r.length,python_count:r.filter(p=>p.path.endsWith(".py")).length,full_file_bytes:r.reduce((n,p)=>n+p.bytes,0)});
function rosterDiff(before,after){const b=new Map(before.map(p=>[p.path,p])),a=new Map(after.map(p=>[p.path,p]));const retained=[],removed=[],added=[],changed=[];for(const p of before){const q=a.get(p.path);if(!q)removed.push(p);else if(same(p,q))retained.push(p);else changed.push({before:p,after:q});}for(const p of after)if(!b.has(p.path))added.push(p);return{before_count:before.length,after_count:after.length,retained_count:retained.length,retained,removed,added,changed};}
function textDerive(before,edits){let raw=before;for(const e of edits){need(raw.split(e.before).length-1===1,"unique forward "+e.label);raw=raw.replace(e.before,e.after);}let inverse=raw;for(const e of edits.slice().reverse()){need(inverse.split(e.after).length-1===1,"unique inverse "+e.label);inverse=inverse.replace(e.after,e.before);}need(inverse===before,"whole text inverse");return{raw,edits,whole_forward_equal:true,whole_inverse_equal:true};}
function fieldDerive(beforeRaw,after){const before=JSON.parse(beforeRaw);need(encode(before)===beforeRaw,"original whole JSON encoding");const edits=[];for(const k of new Set([...Object.keys(before),...Object.keys(after)])){const bp=Object.prototype.hasOwnProperty.call(before,k),ap=Object.prototype.hasOwnProperty.call(after,k);if(bp===ap&&same(before[k],after[k]))continue;edits.push({key:k,before_present:bp,after_present:ap,...(bp?{before:copy(before[k])}:{}),...(ap?{after:copy(after[k])}:{})});}const f=copy(before),i=copy(after);for(const e of edits){if(e.after_present)f[e.key]=copy(e.after);else delete f[e.key];}for(const e of edits.slice().reverse()){if(e.before_present)i[e.key]=copy(e.before);else delete i[e.key];}const raw=encode(after);need(encode(f)===raw&&encode(i)===beforeRaw,"whole JSON forward and inverse");return{raw,edits,whole_forward_equal:true,whole_inverse_equal:true};}
function assign(name,b,a,pretty=false){return{label:name,before:name+" = "+(pretty?JSON.stringify(b,null,2):JSON.stringify(b)),after:name+" = "+(pretty?JSON.stringify(a,null,2):JSON.stringify(a))};}
function body(raw){const at=raw.indexOf("\ndef ");need(at>=0,"Python top-level definitions");return raw.slice(at);}
const names=raw=>Array.from(raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm),m=>m[1]);
function derive(base,u){
 need(checks.length===0,"new pure construction used once");
 const M=verify(base.M,"base M"),MI=verify(base.MI,"base MI",true),Q=verify(base.Q,"base Q"),QI=verify(base.QI,"base QI",true),OI=verify(base.OI,"base OI",true),originalMI=verify(base.originalMI,"original MI",true),originalQI=verify(base.originalQI,"original QI",true);verify(base.O,"original O");
 const P=verify(u.P,"new PNLL"),PI=verify(u.I,"new PI",true),PD=verify(u.D,"new PD",true),PR=verify(u.READY,"new PR",true),B=verify(u.B,"new B"),BI=verify(u.BI,"new BI",true);
 const oldP=verify(base.P,"old PNLL"),oldPI=verify(base.PI,"old PI",true),oldB=verify(base.B,"old B"),oldBI=verify(base.BI,"old BI",true);
 const final={program:copy(u.P.pin),input:copy(u.I.pin),derivation:copy(u.D.pin),ready:copy(u.READY.pin)},batch={program:copy(u.B.pin),input:copy(u.BI.pin)};
 need(same(PI.program,u.P.pin)&&same(PI.derivation,u.D.pin)&&same(PR.program,u.P.pin)&&same(PR.input,u.I.pin)&&same(PR.derivation,u.D.pin)&&same(PD.program,u.P.pin),"new four SOURCE authorities");
 need(same(BI.program,u.B.pin)&&BI.stage_rows.length===9&&same(BI.stage_rows[8].program,u.P.pin)&&same(BI.stage_rows[8].input,u.I.pin)&&same(BI.stage_rows[8].ready,u.READY.pin),"actual ninth source stage");
 need(same(PI.profile,MI.source_profile)&&same(PR.profile,MI.source_profile)&&same(PD.profile,MI.source_profile)&&same(BI.profile,oldBI.profile),"all profiles unchanged");
 need(body(P)===body(oldP)&&names(P).length===22,"all22 PNLL bodies unchanged");need(body(B)===body(oldB)&&names(B).length===20,"all20 Batch bodies unchanged");
 for(const k of ["source82","client14","source_runtime","source_counts","original14_limits","stage_contract","parent_program","parent_input","parent_ready"])need(same(PI[k],oldPI[k]),"fixed producer field "+k);
 need(same(PI.source82,MI.source82_before)&&same(PD.source82_after,MI.source82_before)&&same(PR.source82,MI.source82_before)&&same(OI.source82,MI.source82_before),"complete source82 unchanged");
 need(same(PI.client14,MI.client14)&&same(PD.client14_after,MI.client14)&&same(PR.client14,MI.client14)&&Object.keys(PI.client14).length===14,"complete client14 unchanged");
 need(same(PI.source_runtime,MI.source_runtime)&&same(PD.after_runtime,MI.source_runtime)&&same(PR.after_runtime,MI.source_runtime),"whole aggregate unchanged");
 need(same(PI.source_counts,MI.final_census)&&same(PD.after_counts,MI.final_census)&&same(PR.after_counts,MI.final_census)&&MI.final_census.functions===4403&&MI.final_census.units===64,"actual4403 census unchanged");
 need(same(PI.original14_limits,MI.original14_limits)&&same(PD.original14_limits,MI.original14_limits)&&same(PR.original14_limits,MI.original14_limits)&&Object.keys(MI.original14_limits).length===14,"all14 limits unchanged");
 need(same(BI.stage_rows.slice(0,8),oldBI.stage_rows.slice(0,8))&&same(BI.base_conv,oldBI.base_conv)&&BI.process_seconds===600&&oldBI.process_seconds===600,"first8 and batch600 unchanged");
 need(PI.stage_contract.ordinary_run_read_arguments===22&&PI.stage_contract.adapter_arguments===21&&PI.stage_contract.parent_history_container==="nll-public-4400-history"&&PI.stage_contract.parent4397_history_basename==="shared-ua-entry-4397-history","same22/21 and two histories");
 const domain=PD.original_object_domain_after;
 need(same(domain.unchanged_original_objects,QI.unchanged_original_objects)&&same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:22,changed_original_units:30,new_units:12,without_original_object_equality:42,omitted_original_units:0}),"whole O52 and all22 original object gates");
 need(same(OI.program,base.O.pin)&&same(OI.original_contract,QI.original_contract)&&same(OI.original14_limits,MI.original14_limits)&&same(OI.manifest_runtime,MI.manifest_runtime)&&OI.qualification_transferred===false,"original O helper/contract/manifest");
 const baseMUnion=union([originalMI.files,oldBI.files,Object.values(MI.fixed),Object.values(MI.batch),Object.values(MI.final_source),[MI.original_object_input,MI.program]]);
 need(same(baseMUnion,MI.files)&&same(counts(baseMUnion),{file_count:MI.file_count,python_count:MI.python_count,full_file_bytes:MI.full_file_bytes}),"reconstructed baseline exact M union");
 const addKeys=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"];
 const baseQUnion=union([originalQI.files,MI.files,oldBI.files,oldPI.files,addKeys.map(k=>QI[k]),[QI.materializer,QI.materializer_input,QI.program]]);
 need(same(baseQUnion,QI.files)&&same(counts(baseQUnion),{file_count:QI.file_count,python_count:QI.python_count,full_file_bytes:QI.full_file_bytes}),"reconstructed baseline exact Q union");
 const noi=copy(OI);noi.source_input=copy(u.I.pin);noi.source_derivation=copy(u.D.pin);noi.source_ready=copy(u.READY.pin);
 const oid=fieldDerive(base.OI.raw,noi),op=pin(NS+"original-object-domain-v1/input-nll-public-source82.json",oid.raw);
 need(oid.edits.length===3&&same(oid.edits.map(e=>e.key),["source_input","source_derivation","source_ready"]),"only OI three fields");
 const md=textDerive(M,[assign("PREFIX","continuation/main64_nll_public_api_source_cold_v1/observing-source-v1",NS+"observing-source-v1"),assign("BATCH",MI.batch,batch,true),assign("FINAL_SOURCE",MI.final_source,final,true),assign("ORIGINAL_OBJECT_INPUT",MI.original_object_input,op,true)]),mp=pin(NS+"observing-source-v1/materialize_source.py",md.raw);
 need(body(md.raw)===body(M)&&names(md.raw).length===17&&same(names(md.raw),names(M)),"all17 M complete bodies unchanged");
 const nmi=copy(MI);nmi.program=mp;nmi.batch=batch;nmi.final_source=final;nmi.original_object_input=op;
 nmi.files=union([originalMI.files,BI.files,Object.values(nmi.fixed),Object.values(batch),Object.values(final),[op,mp]]);Object.assign(nmi,counts(nmi.files));
 const mid=fieldDerive(base.MI.raw,nmi),mip=pin(NS+"observing-source-v1/input.json",mid.raw);
 for(const k of Object.keys(MI).filter(k=>!["program","batch","final_source","original_object_input","files","file_count","python_count","full_file_bytes"].includes(k)))need(same(nmi[k],MI[k]),"whole preserved MI field "+k);
 const qd=textDerive(Q,[assign("PREFIX","continuation/main64_nll_public_api_source_cold_v1/cold-source-adapter-v1/",NS+"cold-source-adapter-v1/"),assign("MATERIALIZER",QI.materializer,mp),assign("MATERIALIZER_INPUT",QI.materializer_input,mip),assign("SOURCE_BATCH",QI.source_batch_program,u.B.pin),assign("SOURCE_BATCH_INPUT",QI.source_batch_input,u.BI.pin),assign("FINAL_SOURCE_PROGRAM",QI.final_source_program,u.P.pin),assign("FINAL_SOURCE_INPUT",QI.final_source_input,u.I.pin),assign("FINAL_SOURCE_DERIVATION",QI.final_source_derivation,u.D.pin),assign("FINAL_SOURCE_READY",QI.final_source_ready,u.READY.pin)]),qp=pin(NS+"cold-source-adapter-v1/qualify_two_cold.py",qd.raw);
 need(body(qd.raw)===body(Q)&&names(qd.raw).length===17&&same(names(qd.raw),names(Q)),"all17 Q complete bodies unchanged");
 const nqi=copy(QI);Object.assign(nqi,{program:qp,materializer:mp,materializer_input:mip,source_batch_program:copy(u.B.pin),source_batch_input:copy(u.BI.pin),final_source_program:copy(u.P.pin),final_source_input:copy(u.I.pin),final_source_derivation:copy(u.D.pin),final_source_ready:copy(u.READY.pin)});
 nqi.files=union([originalQI.files,nmi.files,BI.files,PI.files,addKeys.map(k=>nqi[k]),[mp,mip,qp]]);Object.assign(nqi,counts(nqi.files));
 const qid=fieldDerive(base.QI.raw,nqi),qip=pin(NS+"cold-source-adapter-v1/input.json",qid.raw);
 for(const k of Object.keys(QI).filter(k=>!["program","files","file_count","python_count","full_file_bytes","materializer","materializer_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].includes(k)))need(same(nqi[k],QI[k]),"whole preserved QI field "+k);
 need(same(nmi.client14,MI.client14)&&same(nmi.source82_before,MI.source82_before)&&same(nmi.source82_after,MI.source82_after),"two whole physical82 and client14 domains preserved");
 need(same(nqi.budget,QI.budget)&&same(nqi.limits,QI.limits)&&same(nqi.build_scope,QI.build_scope)&&same(nqi.unchanged_original_objects,QI.unchanged_original_objects)&&nqi.retained_files.length===68&&same(nqi.retained_files,QI.retained_files),"whole cold budgets/scope/O52/retained68");
 return {schema:"heptatorch.nll-projection-reverse-reuse.cold-binding-construction.v1",namespace:NS,
 files:[{role:"OI",pin:op,raw:oid.raw},{role:"M",pin:mp,raw:md.raw},{role:"MI",pin:mip,raw:mid.raw},{role:"Q",pin:qp,raw:qd.raw},{role:"QI",pin:qip,raw:qid.raw}],
 upstream:{program:u.P.pin,input:u.I.pin,derivation:u.D.pin,ready:u.READY.pin,batch:u.B.pin,batch_input:u.BI.pin},
 derivations:{OI:oid,M:md,MI:mid,Q:qd,QI:qid},input_values:{OI:noi,MI:nmi,QI:nqi},
 runtime_differences:{MI:rosterDiff(MI.files,nmi.files),QI:rosterDiff(QI.files,nqi.files)},
 code_definitions:{M:names(md.raw),Q:names(qd.raw),all34_bodies_whole_equal:true},
 immutable_source:{source82:PI.source82,client14:PI.client14,source_counts:PI.source_counts,source_runtime:PI.source_runtime,original14_limits:PI.original14_limits,original52_domain:domain.counts},
 counts:{MI:counts(nmi.files),QI:counts(nqi.files)},checks,check_count:checks.length,source_schema_profile_calls_history_and_budgets_unchanged:true,
 only_pure_text_and_metadata_construction:true,Python_SOURCE_or_native_invoked:false,old_entry_or_composer_invoked:false,actual_runtime_and600fit_pending:true,refs_or_Actions_used:false};
}
return Object.freeze({derive});
})
