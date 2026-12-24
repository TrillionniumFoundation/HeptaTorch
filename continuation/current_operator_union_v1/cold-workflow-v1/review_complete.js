async function reviewCurrentOperatorUnionCold(IO,H,E){
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const checks=[],versions=new Map(),code={},routeResults=[],jsonResults=[];
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function whole(p){need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"typed whole pin:"+p.path);const k=p.path+"@"+p.blob_sha;if(versions.has(k))return versions.get(k).raw;const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),pin3(p)),"whole three identities:"+k);versions.set(k,{pin:p,raw});return raw;}
 const functions=raw=>{const heads=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[\s(:]/gm)],stop=raw.indexOf('\nif __name__');const out={};for(let i=0;i<heads.length;i++){const h=heads[i];let e=i+1<heads.length?heads[i+1].index:raw.length;if(stop>h.index&&stop<e)e=stop;need(!Object.prototype.hasOwnProperty.call(out,h[1]),"unique full definition:"+h[1]);const region=raw.slice(h.index,e);out[h[1]]={region,body:region.trimEnd()+"\n"};}return out;};
 const occurrences=(s,x)=>s.split(x).length-1;
 const D=JSON.parse(await whole(E.derivation));
 need(D.schema==="heptatorch.current-operator-union.two-cold.complete-derivation.v1"&&D.code_routes.length===4&&D.json_routes.length===2,"exact four program/two input derivations");
 let literals=0,unchanged=0;
 for(const r of D.code_routes){const before=await whole(r.before),after=await whole(r.after);let forward=before;
  for(const g of r.complete_literal_groups){need(typeof g.before==="string"&&g.before.length>0&&typeof g.after==="string"&&g.after.length>0&&g.before!==g.after&&Number.isInteger(g.occurrences)&&g.occurrences>0,"nonempty exact literal:"+r.role+":"+g.region);need(occurrences(forward,g.before)===g.occurrences,"forward occurrence:"+r.role+":"+g.region);forward=forward.split(g.before).join(g.after);literals++;}
  need(forward===after,"complete forward file:"+r.role);let reverse=after;
  for(const g of [...r.complete_literal_groups].reverse()){need(occurrences(reverse,g.after)===g.occurrences,"reverse occurrence:"+r.role+":"+g.region);reverse=reverse.split(g.after).join(g.before);}
  need(reverse===before,"complete reverse file:"+r.role);
  const old=functions(before),now=functions(after),names=r.complete_original_functions.map(x=>x.name);
  need(same(Object.keys(old),names),"every original whole definition:"+r.role);
  const observed=[];
  for(const f of r.complete_original_functions){need(now[f.name]&&same(H.identity(old[f.name].body),f.before)&&same(H.identity(now[f.name].body),f.after),"full function pin:"+r.role+":"+f.name);need((old[f.name].body===now[f.name].body)===f.complete_body_unchanged&&(old[f.name].region===now[f.name].region)===f.full_region_unchanged,"function exact preservation flag:"+r.role+":"+f.name);if(f.complete_body_unchanged){unchanged++;observed.push(f.name);}}
  const added=Object.keys(now).filter(n=>!Object.prototype.hasOwnProperty.call(old,n));need(same(added,r.added_functions.map(x=>x.name)),"only declared additional definitions:"+r.role);
  for(const f of r.added_functions)need(same(H.identity(now[f.name].body),f.identity),"whole new definition:"+r.role+":"+f.name);
  code[r.role]={before,after,old,now};routeResults.push({role:r.role,before:r.before,after:r.after,literal_groups:r.complete_literal_groups.length,unchanged_complete_functions:observed,added_complete_functions:added});
 }
 need(literals===35&&unchanged===27,"complete35 literals and27 unchanged functions");
 let operations=0;
 for(const r of D.json_routes){const beforeRaw=await whole(r.before),afterRaw=await whole(r.after),before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),current=JSON.parse(beforeRaw);
  function apply(value,op,back){let p=value;for(const name of op.path.slice(0,-1)){need(p&&typeof p==="object"&&Object.prototype.hasOwnProperty.call(p,name),"JSON parent exists");p=p[name];}const k=op.path[op.path.length-1],from=back?"after":"before",to=back?"before":"after";need(Object.prototype.hasOwnProperty.call(p,k)===op[from+"_present"],"exact JSON presence:"+r.role+":"+op.path.join("/")+":"+from);if(op[from+"_present"])need(same(p[k],op[from]),"whole JSON previous value:"+r.role+":"+op.path.join("/"));if(op[to+"_present"])p[k]=JSON.parse(JSON.stringify(op[to]));else delete p[k];}
  for(const op of r.complete_field_operations){apply(current,op,false);operations++;}
  need(same(current,after),"complete JSON forward:"+r.role);
  for(const op of [...r.complete_field_operations].reverse())apply(current,op,true);
  need(same(current,before),"complete JSON inverse:"+r.role);
  jsonResults.push({role:r.role,before:r.before,after:r.after,whole_field_operations:r.complete_field_operations.length});
 }
 need(operations===31,"exact31 whole JSON field operations");
 const W=JSON.parse(await whole(D.operative.workflow_input)),J=JSON.parse(await whole(D.operative.cold_input));
 const oldW=JSON.parse(await whole(D.source_basis.original_source_workflow)),I=JSON.parse(await whole(W.core_input)),C=JSON.parse(await whole(E.original_contract));
 const registry=(value,label,count,python,bytes)=>{const paths=value.files.map(p=>p.path);need(paths.length===new Set(paths).size&&same(paths,[...paths].sort()),label+" exact unique sorted paths");need(value.file_count===count&&paths.length===count&&value.python_count===python&&paths.filter(p=>p.endsWith(".py")).length===python&&value.full_file_bytes===bytes&&value.files.reduce((n,p)=>n+p.bytes,0)===bytes,label+" full census");return new Map(value.files.map(p=>[p.path,p]));};
 const wm=registry(W,"W",267,139,15370605),jm=registry(J,"J",263,136,15238468);
 need(I.files.length===243&&I.files.filter(p=>p.path.endsWith(".py")).length===120,"original union243/120");
 for(const p of W.files)await whole(p);
 for(const p of oldW.files)need(same(wm.get(p.path),p),"every original261 SOURCE pin retained:"+p.path);
 for(const p of J.files)need(same(wm.get(p.path),p),"each J pin in W:"+p.path);
 for(const p of I.files)need(same(jm.get(p.path),p),"each original union input in J:"+p.path);
 for(const p of Object.values(W.programs))need(same(wm.get(p.path),p),"W program complete same identity:"+p.path);
 for(const p of Object.values(J.programs))need(same(jm.get(p.path),p),"J program complete same identity:"+p.path);
 need(same(wm.get(W.cold_input.path),W.cold_input)&&same(W.cold_input,D.operative.cold_input),"whole cold input binding");
 need(same(J.source_input,W.core_input)&&same(J.programs.apply,W.core_program)&&same(J.programs.cold,W.programs.cold)&&same(J.source_workflow_input,W.source_phase_workflow_input),"same actual source/cold adapters");
 need(same(W.source_gate,oldW.source_gate)&&same(W.standalone_read_contract,oldW.standalone_read_contract),"all original SOURCE gates and fresh read contract unchanged");
 need(same(W.recovery_input,oldW.recovery_input)&&same(W.recovery_programs,oldW.recovery_programs)&&same(W.recovery_program_files,oldW.recovery_program_files),"all original recovery pins unchanged");
 need(same(W.retained_files,oldW.retained_files)&&W.retained_files.length===68&&W.retained_files.filter(p=>p.path.endsWith(".py")).length===1&&W.retained_commit===oldW.retained_commit&&W.retained_tree===oldW.retained_tree,"fixed retained68 identities and commit");
 need(Object.keys(C.limits).length===14&&C.counts.units===52&&C.counts.cold_processes===53&&C.counts.external_calls===22154&&Object.keys(C.products).length===56,"whole original14 limits/52/53/56/22154");
 need(same(I.runtime_counts,{functions:4211,blocks:43201,instructions:198514})&&same(J.runtime_counts,I.runtime_counts)&&same(W.source_gate.runtime_counts,I.runtime_counts),"exact current union counts");
 need(same(I.final_runtime,D.actual_cold_contract.source_runtime)&&same(I.metadata_support.owner,D.actual_cold_contract.Owner)&&same(I.metadata_support.builder,D.actual_cold_contract.builder)&&same(I.manifest,D.actual_cold_contract.manifest),"965/4d/75f/809c full identity contract");
 need(J.cold_count===2&&J.processes_each===53&&J.products_each===56&&J.external_source_call_sites===22179&&J.unchanged_object_count===48&&same(J.changed_owner_units,["scan3920v1_01","scan3920v1_08","scan3920v1_13","owners"]),"two current builds/physical22179/original48");
 need(J.builder_seconds===330&&J.tool_seconds===120&&J.complete_report_bytes===64*2**20&&J.process_receipt_bytes===4*2**20&&J.output_tree_bytes===2**30,"original cold per-stage/output bounds");
 need(same(W.deadlines_seconds,{recovery:2040,apply:600,read:600,cold:2040})&&same(W.phase_order,["recovery","apply","read","cold"]),"all original per-phase deadlines and order");
 need(W.source_execution_only===false&&W.compilation_only===true&&W.native_numeric_qualification===false&&J.numeric_qualification===false,"compile-only authority explicit");
 const sourcePrefix=code.Runner.before.slice(code.Runner.before.indexOf('        pin = W["recovery_programs"]["recover"]'),code.Runner.before.indexOf('        require(set(report["phases"])'));
 need(sourcePrefix.length>1000&&code.Runner.after.includes(sourcePrefix),"original actual recovery/run600/read600 CLI chain retained whole");
 const q=code.Cold.now,r=code.Runner.now,pf=code.Preflight.now;
 const contains=(body,strings,label)=>{for(const s of strings)need(body.includes(s),label+":"+s);};
 contains(q.source_state.body,["U.recovered_source(A, custody, R, scope)","U.read_source(A, custody, R, root, scope, original_W, I)","R.stopped(A, custody, S, directory, argv, 600","metadata_pin, 64 << 20","hia_pin, 64 << 20","limit=4 << 20",'"operator-union-cold"','repair / "metadata-stage/client14"','C["after_client14"]','A.whole_tree(custody, candidate','return C, candidate, client, source_report, pin'],"whole same-job source admission");
 need(!q.source_state.body.includes("verify_candidate(")&&!r.read_cold.body.includes("run_or_read("),"pure stopped readers do not rerun model");
 contains(q.verify_cold.body,['len(B["processes"]) == 53','len(units) == len(B["units"]) == 52','C["products"][name + ".o"]','len(products) == 56','h[1] == 4','relocations += h[5] // 24','source_report["external_call_sites"] < 32768','custody.stable()'],"whole preserved physical verifier");
 contains(q.compare_builds.body,['== 48','== 56','== 52','custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b)','== 22179'],"both whole cold comparison");
 contains(q.main.body,['for label in STAGES:','330, output, {0}, True','source_state(A, custody, root, I, repair, J)','A.put_complete_report(output / "REPORT.json"','report["actual_HIA_compilation"] = None','status="FAIL_ACTUAL_CURRENT_OPERATOR_UNION_COLD_PRESERVED"'],"whole cold run/retention");
 contains(q.read_complete.body,['for saved, label in zip(report["cold_builds"], STAGES):','argv, 330, stored, {0}, True','limit=64 << 20','all106_processes_stopped=True','all112_product_instances_read=True','physical_relocations_each=22179','A.same(custody.files[path], fact)'],"whole stopped cold reader");
 contains(r.read_cold.body,['Q.read_complete(A, custody, root, J, I, scope / "cold", R, S)','saved["value"]["status"]','"cold-process/runner.stdout"','A.same(A.decode(custody.read'],"parent/child full return and stdout contract");
 contains(r.main.body,['scope / "complete-cold-readback.json"','A.same(read_cold(A, custody, S, R, root, scope, W, I), cold)','complete_same_job_two_cold=False, physical_relocation_verification=False','observed is None or type(observed) is bool','scope / "cold-qualification-summary.json"','actual_HIA_execution=False, actual_Torch=False, native_numeric_qualification=False'],"parent failure and complete repeated readback");
 contains(pf.observe_files.body,['compile(','value["files"]','value["full_file_bytes"]'],"actual prior whole Python compiler");
 const originalRoles=oldW.console.roles,roles=W.console.roles;
 need(originalRoles.length===34&&roles.length===50&&new Set(roles.map(r=>r[0])).size===50&&new Set(roles.map(r=>r[1])).size===50,"all50 unique complete console roles");
 const originalNames=new Set(originalRoles.map(x=>x[0]));
 need(same(roles.filter(x=>originalNames.has(x[0])),originalRoles),"all original34 console roles same relative order");
 need(same(roles.slice(0,5).map(x=>x[0]),["cold-qualification-summary","cold-process-stderr","cold-process-json","cold-process-stdout","cold-report"]),"new small summary and failure stream priority");
 need(W.console.one_shared_budget_bytes===2*2**20&&same(W.programs.original_emitter,oldW.programs.original_emitter)&&W.console.all_full_original_files_retained===true,"single original2MiB framing and full artifacts");
 contains(code.Emitter.after,['len(roles) == 50','E.LIMIT == 2 * 1024 * 1024'],"emitter exact role/budget contract");
 const wf=await whole(D.workflow.after),originalWF=await whole(D.workflow.before),builderRaw=await whole(D.workflow.builder);
 const build=Function(builderRaw+";return "+D.workflow.function)();
 need(build(originalWF,W,D.operative.workflow_input,D.operative.preflight,D.workflow.after.path)===wf,"entire generated workflow byte equality");
 const blocks=[...wf.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]*\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(l=>l.trim().replace(/^\//,"")));
 need(blocks.length===2&&same(blocks[0],[...W.files.map(p=>p.path),D.operative.workflow_input.path,D.workflow.after.path].sort())&&blocks[0].length===269&&new Set(blocks[0]).size===269,"all269 current checkout paths exact");
 need(same(blocks[1],W.retained_files.map(p=>p.path))&&blocks[1].length===68&&new Set(blocks[1]).size===68,"all68 retained checkout paths exact");
 need(wf.includes("runs-on: ubuntu-24.04\n")&&wf.includes("  operator-union-cold:\n")&&wf.includes("timeout-minutes: 110")&&wf.includes("timeout-minutes: 100"),"explicit x86 single new job and complete combined envelope");
 need(occurrences(wf,D.operative.workflow_input.sha256)===3&&occurrences(wf,D.operative.preflight.sha256)===1,"all workflow input/preflight SHA bindings");
 need(wf.indexOf("verify_python.py")<wf.lastIndexOf("run_two_cold.py")&&wf.includes("compression-level: 0")&&wf.includes("retention-days: 30")&&wf.includes("always() && steps.scope.outcome"),"prior actual compile and failure artifact retention");
 const inputs=[...versions.values()].map(v=>v.pin).sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.current-operator-union.two-cold.hosted-review.v1",status:"PASS_COMPLETE_FIXED_CANDIDATE_REPLAY_ONLY",checks:checks.length,check_labels:checks,complete_input_versions:inputs,whole_input_versions:inputs.length,whole_input_bytes:inputs.reduce((n,p)=>n+p.bytes,0),complete_code_routes:routeResults,complete_json_routes:jsonResults,complete_literal_groups:literals,complete_json_field_operations:operations,whole_unchanged_functions:unchanged,runtime:{files:267,Python:139,bytes:15370605,cold_files:263,cold_Python:136,cold_bytes:15238468,original_SOURCE_files:261,retained_files:68,retained_Python:1,preflight_Python_total:140,current_checkout:269},source_contract:D.same_job_source,cold_contract:D.actual_cold_contract,budgets:D.budgets,workflow:D.workflow.after,operative:D.operative,qualification:{actual_CPython:false,actual_HIA_compilation:false,actual_native_numeric:false,actual_Torch:false,full_PyTorch:false,retained_binary_or_archive_bodies_reassembled_here:false,full_generated965_runtime_reassembled_here:false,old_image_qualification_transferred:false},authority:{immutable_review_only:true,refs_written:false,CI_started:false,Actions_logs_artifacts_or_storage_requested:false}};
}