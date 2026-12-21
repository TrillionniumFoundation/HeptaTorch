function createImportsRepairReview(U){
 const J=JSON.stringify,cp=x=>JSON.parse(J(x)),pair=p=>({bytes:p.bytes,sha256:p.sha256});
 function review(I,R,raws,X,extra){
 const checks=[],need=(ok,n)=>{if(!ok)throw Error(n);checks.push(n);},eq=(a,b,n)=>need(J(a)===J(b),n),old={},o={},paths={};
 for(const[k,p]of Object.entries(I.sources)){old[k]=raws[p.blob_sha];eq(U.identity(old[k]),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"whole fixed source "+k);}
 for(const[k,p]of Object.entries(X))eq(U.identity(extra[p.blob_sha]),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"whole supporting source "+k);
 for(const r of R.outputs){need(!o[r.role]&&!paths[r.path],"unique output "+r.role);o[r.role]=r;paths[r.path]=r;eq(U.identity(r.raw),{blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256},"whole afterimage "+r.role);}
 need(R.outputs.length===24&&R.rows.length===24,"complete24 paths");
 const changes=R.rows.filter(r=>!r.before||r.before.blob_sha!==r.after.blob_sha);need(changes.length===22,"22 changes and2 unchanged physical ledger parts");
 for(const r of R.rows){if(!r.before){need(r.complete_edits.length===0,"new path without invented before "+r.role);continue;}
 let v=raws[r.before.blob_sha];need(typeof v==="string","whole before available "+r.role);const before=v;
 for(const e of r.complete_edits){need(v.slice(e.offset,e.offset+e.before.length)===e.before,"literal forward "+r.role);v=v.slice(0,e.offset)+e.after+v.slice(e.offset+e.before.length);}need(v===paths[r.path].raw,"whole forward "+r.role);
 for(const e of [...r.complete_edits].reverse()){need(v.slice(e.offset,e.offset+e.after.length)===e.after,"literal inverse "+r.role);v=v.slice(0,e.offset)+e.before+v.slice(e.offset+e.after.length);}need(v===before,"whole inverse "+r.role);}
 const preserved=[I.sources.old_checker.path,I.sources.old_parent_checker.path,I.sources.reports.path,I.sources.parent_reports.path];
 need(!changes.some(r=>preserved.includes(r.path)||r.path.endsWith(".hepta")),"historical producers/readers and all HIA unchanged");
 for(const [a,b]of [[o.checker.raw,old.old_checker],[o.parent_checker.raw,old.old_parent_checker]]){
 need(a.includes("all_calls = external_calls = total_imports = definitions = 0")&&a.includes('total_imports += len(parsed["imports"])')&&a.includes("imports=total_imports,native_definitions=definitions"),"three disjoint actual total counter references");
 const marker='imports = sorted({t.decode("ascii") for body in parsed["definitions"].values()',x=a.indexOf(marker),y=b.indexOf(marker);
 need(x>=0&&y>=0&&a.slice(x,a.indexOf("\n                need(",x))===b.slice(y,b.indexOf("\n                need(",y)),"complete local unit imports expression preserved");}
 const core=JSON.parse(old.core),parentCore=JSON.parse(old.parent_core);
 need(core.edits.length===7&&parentCore.edits.length===3&&core.old_paths_preserved&&parentCore.old_path_preserved,"full explicit7/3 producer edits");
 need(o.checker.raw.includes('historical_raw = bind(C["immediate_parent_checker"])')&&o.checker.raw.includes("reporting_raw = bind(REPORTING_PARENT_CHECKER)")&&o.checker.raw.includes("restored == reporting_raw")&&o.checker.raw.includes("original = source_module(REPORTING_PARENT_CHECKER"),"complete old/new parent source before corrected dispatch");
 need(o.checker.raw.includes("reporting_counter_successor=REPORTING_PARENT_PROOF")&&o.checker.raw.includes('type(current["imports"]) is int'),"explicit actual parent successor and strict two-layer integer census");
 const N=JSON.parse(o.native_contract.raw),N0=JSON.parse(old.native_contract),n=cp(N);n.source_checker=N0.source_checker;eq(n,N0,"all native contract fields except checker preserved");
 need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&o.native_template.raw===o.native_contract.raw,"disabled actual image and whole immutable template retained");
 const sets=JSON.parse(o.input_sets.raw),roles=["current_source_report","unchanged_parent3960_source_report","consumer_source_report","complete_checkout_closure"],idx={};
 for(const[k,i]of roles.map((k,i)=>[k,i])){const a=sets[k];need(a.count===[248,164,18,281][i]&&a.files.length===a.count,"exact input count "+k);eq(a.files.map(p=>p.path),a.files.map(p=>p.path).sort(),"ordered paths "+k);need(new Set(a.files.map(p=>p.path)).size===a.count&&a.bytes===a.files.reduce((n,p)=>n+p.bytes,0),"whole unique byte census "+k);idx[k]=Object.fromEntries(a.files.map(p=>[p.path,p]));}
 for(const p of sets.unchanged_parent3960_source_report.files)eq(p,idx.current_source_report[p.path],"exact parent input propagated "+p.path);
 for(const k of roles.slice(0,3))for(const p of sets[k].files)eq(p,idx.complete_checkout_closure[p.path],"exact checkout "+k+"/"+p.path);
 need(idx.current_source_report[I.sources.old_parent_checker.path].blob_sha===I.sources.old_parent_checker.blob_sha&&idx.current_source_report[o.parent_checker.path].blob_sha===o.parent_checker.blob_sha&&!idx.unchanged_parent3960_source_report[I.sources.old_parent_checker.path],"whole historical parent retained, actual parent self-input explicit");
 const A=JSON.parse(o.activation_contract.raw),A0=JSON.parse(old.activation_contract),M=JSON.parse(o.consumer_interface.raw),P=JSON.parse(o.public_contract.raw),P0=JSON.parse(old.public_contract);
 eq(A.complete_SOURCE_input_counts,Object.fromEntries(roles.map(k=>[k,sets[k].count])),"activation exact declared census");
 eq(M.SOURCE_input_counts,{current_source:248,unchanged_parent3960_source:164,consumer_source:18,full_checkout_closure:281},"complete consumer census");
 need(A.required_source_reports.complete_artifact_files===74&&A0.required_source_reports.complete_artifact_files===74,"all74 artifact members unchanged; controls only stdout");
 eq(P.populations,P0.populations,"all original135/270 cases unchanged");eq(P.actual_gate,P0.actual_gate,"all original actual gates unchanged");
 need(old.runtime.replace("_SPEC = "+J(pair(I.sources.source_spec)),"_SPEC = "+J(pair(o.source_spec)))===o.runtime.raw,"whole Runtime only one_SPEC edit");
 const S=JSON.parse(o.source_spec.raw),pending=JSON.parse(o.pending_profile.raw);eq(S.native_contract_template.identity,pair(o.native_contract),"exact native template spec");eq(pending.spec,pair(o.source_spec),"exact pending spec");need(pending.activation===null&&pending.native===null,"pending public execution remains false");
 const parts=R.outputs.filter(x=>/^ledger_part_/.test(x.role)).sort((a,b)=>a.role.localeCompare(b.role)),lr=parts.map(x=>x.raw).join(""),L=JSON.parse(lr),L0=JSON.parse(old.public_ledger),LM=JSON.parse(o.public_ledger_index.raw);
 eq(U.identity(lr),LM.whole,"complete bounded new public ledger");need(L.rows.length===L0.rows.length+6&&LM.rows===L.rows.length,"exact six appended public identity proofs");
 for(let i=0;i<L0.rows.length;i++){const a={...L.rows[i]},b={...L0.rows[i]};delete a.current;delete b.current;eq(a,b,"entire historical row except current marker "+i);}
 eq(L.unchanged_complete_files,L0.unchanged_complete_files,"all original unchanged bodies intact");
 for(const r of L.rows.slice(L0.rows.length)){
 eq(U.identity(r.before.complete_utf8),{blob_sha:r.before.blob_sha,bytes:r.before.bytes,sha256:r.before.sha256},"whole appended before "+r.path);
 eq(U.identity(r.after.complete_utf8),{blob_sha:r.after.blob_sha,bytes:r.after.bytes,sha256:r.after.sha256},"whole appended after "+r.path);
 let v=r.before.complete_utf8;for(const e of r.complete_edits){need(v.slice(e.offset,e.offset+e.before.length)===e.before,"appended ledger before coordinate");v=v.slice(0,e.offset)+e.after+v.slice(e.offset+e.before.length);}need(v===r.after.complete_utf8&&v===paths[r.path].raw,"complete current ledger after");
 for(const e of [...r.complete_edits].reverse())v=v.slice(0,e.offset)+e.before+v.slice(e.offset+e.after.length);need(v===r.before.complete_utf8,"entire new ledger inverse");}
 function pins(v,out=[]){if(Array.isArray(v))v.forEach(x=>pins(x,out));else if(v&&typeof v==="object"){if(v.path&&v.bytes&&v.sha256)out.push(v);Object.values(v).forEach(x=>pins(x,out));}return out;}
 for(const p of pins(P))if(paths[p.path])eq(pair(p),pair(paths[p.path]),"exact public current pin "+p.path);
 for(const p of pins(A))if(paths[p.path])eq(pair(p),pair(paths[p.path]),"exact activation current pin "+p.path);
 for(const p of pins(JSON.parse(o.image_binding.raw)))if(paths[p.path])eq(pair(p),pair(paths[p.path]),"exact126 installation binding "+p.path);
 need(o.public_checker.raw.includes('fixed_before==current_runtime["after"]["complete_utf8"]')&&o.public_checker.raw.includes("methods(fixed_before)==methods(fixed_after)==current_after")&&o.public_checker.raw.includes('package("tensors.py").decode("utf-8")==fixed_after'),"real public checker requires full single_SPEC successor");
 function workflow(raw){const lines=raw.split("\n"),jobs=[],runs=[];let job=null,step=null;
 for(let i=0;i<lines.length;i++){const m=/^  ([A-Za-z_][A-Za-z0-9_-]*):$/.exec(lines[i]);if(m){job=m[1];jobs.push({name:job,steps:[]});}const n=/^      - name: (.*)$/.exec(lines[i]);if(n){need(jobs.length>0,"step has job");step=n[1];jobs[jobs.length-1].steps.push(step);}const r=/^( +)run: ([|>][-+]?)$/.exec(lines[i]);if(r){const indent=r[1].length,start=i+1;let end=start;while(end<lines.length&&(lines[end].trim()===""||lines[end].match(/^ */)[0].length>indent))end++;need(r[2]==="|","literal scalar");const block=lines.slice(start,end),d=Math.min(...block.filter(x=>x.trim()).map(x=>x.match(/^ */)[0].length));const value=block.map(x=>x.trim()?x.slice(d):"").join("\n").replace(/\n*$/,"")+"\n";runs.push({job,step,characters:value.length,identity:U.identity(value)});i=end-1;}}return{jobs:jobs.filter(j=>j.steps.length),runs};}
 const w=workflow(o.workflow.raw),w0=workflow(old.workflow);eq(w.jobs,w0.jobs,"whole ordered job and step census");eq(w.jobs.map(j=>j.steps.length),[3,43,5,5],"3/43/5/5 actual steps; original independent126 gate retained");
 need(w.runs.length===w0.runs.length&&w.runs.every(r=>r.characters<=21000),"all complete run scalars within21000");
 need(o.workflow.raw.includes(o.regression_controls.sha256)&&o.workflow.raw.includes("python3.12 -I -S -B "+o.regression_controls.path),"actual bounded regression step included");
 const controls=o.regression_controls.raw,controlPins=JSON.parse(controls.match(/^PINS = (.*)$/m)[1]);
 for(const p of Object.values(controlPins)){const raw=paths[p.path]?.raw||raws[p.blob_sha]||extra[p.blob_sha];eq(U.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},"whole actual AST input "+p.path);}
 need(controls.includes('run_node=one([n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="check"],')&&/^def check\(args\):$/m.test(o.public_checker.raw),"correct actual public check(args) selector");
 need(controls.includes("counter_cases=14,activation_cases=16,parent_dispatch_cases=4,")&&controls.includes("installed_identity_cases=5"),"39 generated actual-AST controls, not executed");
 const f=JSON.parse(o.regression_fixture.raw),models=[];
 for(const[name,p,imports,total]of [["3963",f.current,f.current.counts.imports,5639],["3960",f.parent,f.parent.imports,5629]]){
 const sum=p.complete_unit_metrics.reduce((n,r)=>n+r.imports,0);need(p.complete_unit_metrics.length===64&&sum===total&&Array.isArray(imports)&&imports.length===111,"complete original failed census "+name);
 models.push({name,classification:"NON_NATIVE_SEMANTIC_COUNTER_MODEL",complete_unit_metrics:p.complete_unit_metrics,original_bad_imports:imports,strict_original_comparison:false,corrected_total:sum,original_report_unchanged:true});}
 const boundary=JSON.parse(extra[X.boundary.blob_sha]),observed=JSON.parse(boundary.complete_original_field_utf8);need(Object.keys(observed).length===247&&changes.every(r=>!(r.path in observed)),"all observed247 original SOURCE inputs untouched");
 const source=JSON.parse(extra[X.old3991_source_contract.blob_sha]),fixed=pins(source);need(fixed.length===219&&changes.every(r=>fixed.every(p=>p.path!==r.path)),"all219 fixed3991 SOURCE paths untouched");
 for(const key of ["old3991_common","old3991_prepare","old3991_build","old3991_consumer"])need(!extra[X[key].blob_sha].includes('["complete_parent_native_lineage"]'),"historical native metadata not SOURCE read "+key);
 need(extra[X.old3991_lineage.blob_sha].includes("returned = original.run(directory)")&&!old.old_parent_checker.includes(".run("),"3991 historical checker still executed; no third3940 producer execution");
 return{schema:"heptatorch.two-layer-imports-repair.finite-review.v1",status:"PASS_FINITE_SOURCE_ONLY",checks,check_count:checks.length,
 complete_production:R.rows.map(({complete_edits,...r})=>({...r,edit_count:complete_edits.length,complete_inverse_verified:true})),
 workflow_before:w0,workflow_after:w,maximum_run_characters:Math.max(...w.runs.map(r=>r.characters)),complete_original_counter_models:models,
 future_CPython_controls:39,actual_CPython_controls_executed:false,actual_complete_HIA_SOURCE_executed:false,actual_native:false,actual_Torch:false,
 original_actual_failure:"PRESERVED_FAILED",existing3991_reporting_successor_required:true};
 }
 return{review};
}