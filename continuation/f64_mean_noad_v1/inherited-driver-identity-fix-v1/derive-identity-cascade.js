function deriveMeanInheritedDriverIdentityFix(I,B,H) {
 const checks=[];function check(ok,name){if(!ok)throw Error(name);checks.push({name,status:"PASS"});}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function read(p,name){const raw=B[p.blob_sha];check(typeof raw==="string",name+": complete raw");const id=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])check(id[k]===p[k],name+": "+k);return raw;}
 const fb=read(I.fixture_before,"original mean fixture"),wb=read(I.workflow_before,"original mean workflow");
 read(I.inherited_driver_after,"current inherited driver");
 check(I.schema==="heptatorch.f64.mean-noad.inherited-driver-identity-fix-input.v1","fixed input schema");
 check(I.baseline_commit==="2cf8bce8d0f8da7e3d6ae9455cde875ba6b637c0","published fixed baseline");
 check(/^[\x00-\x7f]*$/.test(fb+wb),"complete ASCII byte offsets");
 const old=JSON.parse(fb),fresh=JSON.parse(fb);
 check(JSON.stringify(old,null,2)+"\n"===fb,"original whole JSON formatting");
 check(old.files.length===138&&new Set(old.files.map(p=>p.path)).size===138,"138 unique complete source files");
 check(equal(old.files[42],I.inherited_driver_before),"exact sole stale files[42] tuple");
 fresh.files[42]={...I.inherited_driver_after};
 const fa=JSON.stringify(fresh,null,2)+"\n",fp={path:I.fixture_before.path,...H.identity(fa)};
 check(equal(fp,I.fixture_after),"whole fixed new fixture");
 const restoredFixture=JSON.parse(fa);restoredFixture.files[42]={...I.inherited_driver_before};
 const fr=JSON.stringify(restoredFixture,null,2)+"\n";check(fr===fb,"complete one-row inverse");
 const paths=new Map(fresh.files.map(p=>[p.path,p]));
 for(const [role,p]of Object.entries(fresh.programs))check(equal(paths.get(p.path),p),"program/file join "+role);
 check(fresh.paired_cases===36&&fresh.native_only_controls===12&&fresh.full_comparisons_planned===72&&fresh.empty_owner_proofs_per_cold_execution===1,"original 36/12/72/1 scope remains exact");
 check(fresh.actual_native_Runtime_processes_planned===2&&fresh.actual_reference_processes_planned===1,"original two cold and one Torch populations");
 check(fresh.per_child_timeout_seconds===600,"original600 second process limit");
 for(const p of I.unchanged_live_programs){
  const raw=read(p,"unchanged live program "+p.path);
  for(const forbidden of [I.fixture_before.blob_sha,I.fixture_before.sha256,I.inherited_driver_before.blob_sha,I.inherited_driver_before.sha256])check(!raw.includes(forbidden),"no stale literal in "+p.path+" "+forbidden);
  check(equal(paths.get(p.path),p),"unchanged live program still same complete file "+p.path);
 }
 let wa=wb;const edits=[];
 for(const [field,count]of [["blob_sha",1],["sha256",10]]){const before=I.fixture_before[field],after=fp[field];let at=0,n=0;
  while((at=wa.indexOf(before,at))>=0){edits.push({field,offset_in_current_before_bytes:at,offset_in_current_after_bytes:at,before,after});wa=wa.slice(0,at)+after+wa.slice(at+before.length);at+=after.length;n++;}
  check(n===count,"exact workflow fixture "+field+" reference population");
 }
 const wp={path:I.workflow_before.path,...H.identity(wa)};check(equal(wp,I.workflow_after),"whole fixed new workflow");
 let wr=wa;for(const e of [...edits].reverse()){const at=e.offset_in_current_after_bytes;check(wr.slice(at,at+e.after.length)===e.after,"exact inverse token at "+at);wr=wr.slice(0,at)+e.before+wr.slice(at+e.after.length);}
 check(wr===wb,"complete eleven-token workflow inverse");
 check(wa.length===wb.length&&fa.length===fb.length,"unchanged complete file lengths");
 check((wa.match(/^      - name:/gm)||[]).length===49,"49 original workflow steps");
 check(wa.slice(0,wa.indexOf("\njobs:"))===wb.slice(0,wb.indexOf("\njobs:")),"all trigger permission and header bytes unchanged");
 check(!wa.includes(I.fixture_before.sha256)&&!wa.includes(I.fixture_before.blob_sha),"all old live fixture identities replaced");
 check(wa.includes('assert len(rows)==len({p["path"] for p in rows})==139'),"exact original whole preflight139 guard preserved");
 return {schema:"heptatorch.f64.mean-noad.inherited-driver-identity-fix-return.v1",status:"SOURCE_IDENTITY_CASCADE_READY_RUNTIME_PENDING",baseline_commit:I.baseline_commit,
 outputs:[{before:I.fixture_before,after:fp,complete_before_source:fb,complete_after_source:fa,complete_restored_source:fr,complete_edits:[{json_path:"/files/42",before:I.inherited_driver_before,after:I.inherited_driver_after}]},
 {before:I.workflow_before,after:wp,complete_before_source:wb,complete_after_source:wa,complete_restored_source:wr,complete_edits:edits}],
 unchanged_live_programs:I.unchanged_live_programs,checks,check_count:checks.length,
 scope:{source_files:138,preflight_rows_including_fixture:139,workflow_steps:49,paired_comparisons:72,native_controls:24,empty_Owner_proofs:2,native_cold_images:2,mean_driver_body_changed:false,numerical_criteria_changed:false,original_failures_reclassified:false},
 execution:{actual_Hosted_JavaScript:true,actual_CPython:false,actual_native:false,actual_Torch:false,branch_ref_written:false}};
}
