async function reviewHeavisideSourceReportBound(IO,H,E){
const checks=[],cache=new Map(),files=new Map();
const need=(x,m)=>{if(!x)throw Error(m);checks.push(m);};
const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
const same=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function read(p){
 need(p&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed whole pin "+p.path);
 let raw=cache.get(p.blob_sha);
 if(raw===undefined){
  if(p.blob_sha===E.original_wheel.blob_sha){
   const m=JSON.parse(await read(E.wheel_parts));
   need(same(m.logical_original,E.original_wheel)&&m.parts.length===4,"complete original wheel transport");
   const parts=[];for(const q of m.parts)parts.push(await read(q));raw=parts.join("");
  }else raw=await IO.read(p);
  cache.set(p.blob_sha,raw);
 }
 need(same(H.identity(raw),pin3(p)),"whole three identities "+p.path);
 files.set(p.path+"@"+p.blob_sha,p);return raw;
}
function regions(raw){
 const m=[...raw.matchAll(/^(def|class) ([A-Za-z_]\w*)[(:]/gm)];
 return Object.fromEntries(m.map((r,i)=>{let end=i+1<m.length?m[i+1].index:raw.indexOf("\nif __name__",r.index);if(end<0)end=raw.length;return[r[2],raw.slice(r.index,end).trimEnd()+"\n"];}));
}
function constant(raw,name){const m=raw.match(new RegExp("^"+name+" = (\\{[^\\n]*\\})$","m"));if(!m)throw Error(name);return JSON.parse(m[1]);}
const D=JSON.parse(await read(E.derivation)),before={},after={},jsonOld={},jsonNew={};
need(D.code_routes.length===6&&D.code_routes.reduce((s,r)=>s+r.complete_literal_groups.length,0)===18,"six code routes18 complete literals");
need(D.json_routes.length===2&&D.json_routes.reduce((s,r)=>s+r.complete_field_operations.length,0)===8,"two JSON routes8 full field operations");
for(const r of D.code_routes){
 const b=await read(r.before),a=await read(r.after);let v=b;
 for(const e of r.complete_literal_groups){
  need(typeof e.before==="string"&&e.before&&typeof e.after==="string"&&e.after&&e.before!==e.after&&Number.isSafeInteger(e.occurrences)&&e.occurrences>0,"literal shape "+r.role);
  need(v.split(e.before).length-1===e.occurrences,"forward literal count "+r.role);v=v.split(e.before).join(e.after);
 }
 need(v===a,"whole forward "+r.role);
 for(const e of r.complete_literal_groups.slice().reverse()){need(v.split(e.after).length-1===e.occurrences,"inverse literal count "+r.role);v=v.split(e.after).join(e.before);}
 need(v===b,"whole inverse "+r.role);before[r.role]=b;after[r.role]=a;
 const br=regions(b),ar=regions(a);need(Object.keys(br).length===r.original_complete_definitions.length,"all original definition regions "+r.role);
 for(const x of r.original_complete_definitions)need(same(H.identity(br[x.name]),x.before)&&same(H.identity(ar[x.name]),x.after)&&(br[x.name]===ar[x.name])===x.whole_bytes_equal,"whole region "+r.role+"."+x.name);
 for(const x of r.added_complete_definitions)need(!br[x.name]&&same(H.identity(ar[x.name]),x.identity),"whole added region "+r.role+"."+x.name);
}
for(const r of D.json_routes){
 const b=JSON.parse(await read(r.before)),a=JSON.parse(await read(r.after));let v=JSON.parse(JSON.stringify(b));
 for(const e of r.complete_field_operations){need(e.path.length===1&&typeof e.path[0]==="string","whole JSON field path");const k=e.path[0];need(Object.hasOwn(v,k)===e.before_present&&(!e.before_present||same(v[k],e.before)),"whole JSON before "+r.role+"."+k);if(e.after_present)v[k]=e.after;else delete v[k];}
 need(same(v,a),"whole JSON forward "+r.role);
 for(const e of r.complete_field_operations.slice().reverse()){const k=e.path[0];need(Object.hasOwn(v,k)===e.after_present&&(!e.after_present||same(v[k],e.after)),"whole JSON inverse before "+r.role+"."+k);if(e.before_present)v[k]=e.before;else delete v[k];}
 need(same(v,b),"whole JSON inverse "+r.role);jsonOld[r.role]=b;jsonNew[r.role]=a;
}
const W=jsonNew.WorkflowInput,BW=jsonOld.WorkflowInput,J=jsonNew.ColdInput,BJ=jsonOld.ColdInput;
need(W.file_count===175&&W.files.length===175&&W.python_count===94&&W.full_file_bytes===9578301,"runtime175/94/9578301");
need(new Set(W.files.map(p=>p.path)).size===175&&same(W.files.map(p=>p.path),W.files.map(p=>p.path).sort())&&W.files.filter(p=>p.path.endsWith(".py")).length===94&&W.files.reduce((s,p)=>s+p.bytes,0)===W.full_file_bytes,"entire unique sorted runtime census");
need(same(W.files.map(p=>p.path),BW.files.map(p=>p.path))&&W.files.filter((p,i)=>!same(p,BW.files[i])).length===5,"all original175 paths/order and only five changed runtime identities");
for(const p of W.files)await read(p);
const map=new Map(W.files.map(p=>[p.path,p]));
const bound=p=>need(same(map.get(p.path),p),"complete runtime edge "+p.path);
for(const p of Object.values(W.programs))bound(p);
for(const k of["cold_input","core_input","core_program","execution_input","recovery_input"])bound(W[k]);
for(const p of J.files)bound(p);
for(const p of Object.values(J.programs))bound(p);bound(J.source_input);
need(J.file_count===129&&J.files.length===129&&J.python_count===61&&J.files.filter(p=>p.path.endsWith(".py")).length===61&&J.full_file_bytes===6548976&&J.files.reduce((s,p)=>s+p.bytes,0)===J.full_file_bytes&&same(J.files.map(p=>p.path),BJ.files.map(p=>p.path)),"complete original129/61 cold closure and6548976 current bytes");
for(const k of Object.keys(BW).filter(k=>!["files","full_file_bytes","cold_input","programs"].includes(k)))need(same(W[k],BW[k]),"whole unchanged workflow field "+k);
need(same(J.source_input,BJ.source_input)&&same(J.programs.apply,BJ.programs.apply)&&same(J.programs.supervisor,BJ.programs.supervisor),"original SOURCE and process producer unchanged");
need(J.complete_source_report_bytes===67108864&&W.budgets.selected_complete_report_bytes===67108864&&W.budgets.unchanged_generic_custody_bytes===33554432,"explicit existing SOURCE64/generic32 boundary");
need(same(W.core_program,D.unchanged.source_program)&&same(W.core_input,D.unchanged.source_input)&&same(W.execution_input,D.unchanged.execution_input),"HIA/client/SOURCE and finite235 execution inputs unchanged");
const Ar=regions(await read(W.core_program)),Rr=regions(await read(W.programs.phase_reader)),Qr=regions(after.Q),Qold=regions(before.Q),Br=regions(after.B);
need(Ar.Custody.includes("def read(self, path, expected=None, limit=32 << 20)")&&Ar.put.includes("check.read(path, identity(raw)) == raw"),"unmodified producer and generic32MiB write/readback");
need(Rr.read_json.startsWith("def read_json(A, custody, path, limit=64 << 20):")&&Rr.read_json.includes("custody.read(path, limit=limit)"),"original full report reader64MiB contract");
need(after.Q.includes("SOURCE_REPORT_LIMIT_BYTES = 64 << 20")&&Qr.source_report_limit.includes("type(size) is int and 0 <= size <= SOURCE_REPORT_LIMIT_BYTES"),"strict typed complete report gate");
const oldLine='    report_raw = custody.read(repair / "REPORT.json", limit=4 << 20)\n';
const newLine='    report_path = repair / "REPORT.json"\n    report_raw = custody.read(report_path,\n        limit=source_report_limit(A, report_path.stat().st_size))\n';
need(Qr.source_state===Qold.source_state.replace(oldLine,newLine),"only SOURCE report read site changes in whole source_state");
for(const n of Object.keys(Qold).filter(n=>!["bootstrap","source_state"].includes(n)))need(Qr[n]===Qold[n],"whole original cold helper retained "+n);
need(Qr.run_process.includes('directory / "runner.json", limit=4 << 20')&&Qr.verify_cold.includes('directory / "build.json", limit=4 << 20'),"all original4MiB process/build receipt gates preserved");
need(Br.native_admission.includes('Q.source_report_limit(A, original["fact"]["bytes"])')&&!Br.native_admission.includes('original["fact"], 4 << 20'),"both actual mis-typed SOURCE consumers repaired");
need(Br.read_source.includes('expected = A.verify_candidate')&&Br.native_admission.includes('== A.encode(original["value"])')&&Br.read_source.includes('summary = A.decode(custody.read(scope / "apply-process/runner.stdout", limit=64 << 20))'),"full SOURCE recomputation, stdout identity and original native whole-byte equality preserved");
const C=Br.source_report_contract_controls;
for(const s of['A.Custody.read.__defaults__ == (None, 32 << 20)','R.read_json.__defaults__ == (64 << 20,)','("zero-descriptor", 0)','("receipt-bound-descriptor", 4 << 20)','("above-receipt-bound-descriptor", (4 << 20) + 1)','("actual-report-descriptor", pin["bytes"])','("complete-report-bound-descriptor", REPORT_LIMIT_BYTES)','("false-size", False)','("true-size", True)','("null-size", None)','("floating-size", 1.0)','("string-size", "1")','("negative-size", -1)','("above-complete-report-bound", REPORT_LIMIT_BYTES + 1)','raw = custody.read(path, pin, Q.source_report_limit(A, pin["bytes"]))','old = custody.read(path, pin, 4 << 20)','len(rows) == 14','descriptor_controls_are_not_physical64MiB_file_tests=True'])need(C.includes(s),"exact new SOURCE boundary "+s);
need(after.F.includes('report["source_report_boundary_controls"] = source["complete_report_boundary_controls"]')&&after.F.includes('source_report_boundary_controls=report.get("source_report_boundary_controls")'),"all14 observations visible in original first console summary");
need(same(constant(after.F,"SUPPORT"),W.programs.support)&&same(constant(after.Phase,"SUPPORT"),W.programs.support),"current full support pins propagated");
const wp=D.json_routes.find(r=>r.role==="WorkflowInput").after,yp=D.code_routes.find(r=>r.role==="Workflow").after;
need(same(constant(after.Preflight,"EXPECTED_INPUT"),wp)&&after.Preflight.includes('W["full_file_bytes"] == 9578301')&&!after.Preflight.includes("9571845"),"new preflight exact input and byte constant");
const sparse=[...after.Workflow.matchAll(/^          sparse-checkout: \|\n((?:            [^\n]*\n)+)/gm)].map(m=>m[1].trimEnd().split("\n").map(s=>s.slice(12)));
const paths=[...W.files.map(p=>"/"+p.path),"/"+wp.path,"/"+yp.path].sort(),retained=W.retained_files.map(p=>"/"+p.path);
need(sparse.length===4&&sparse[0].length===177&&sparse[1].length===68&&same(sparse[0],paths)&&same(sparse[2],paths)&&same(sparse[1],retained)&&same(sparse[3],retained),"exact177/68 current and retained paths for both jobs");
const inline=[...after.Workflow.matchAll(/<<'PY'\n([\s\S]*?)^          PY$/gm)].map(m=>m[1].split("\n").map(s=>s.startsWith("          ")?s.slice(10):s).join("\n"));
need(inline.length===2&&inline.every(s=>s===after.Preflight),"two full inline preflights equal standalone");
need(after.Workflow.split(wp.sha256).length-1===6&&!after.Workflow.includes(D.json_routes.find(r=>r.role==="WorkflowInput").before.sha256),"all six inputSHA workflow references updated");
need(same(before.Workflow.match(/^ *timeout-minutes:.*$/gm),after.Workflow.match(/^ *timeout-minutes:.*$/gm))&&same(before.Workflow.match(/^      - name:.*$/gm),after.Workflow.match(/^      - name:.*$/gm)),"all original workflow step order and timeouts preserved");
need(same(W.console,BW.console)&&W.console.role_counts.source===29&&W.console.role_counts.native===181&&W.console.one_shared_budget_bytes===2097152,"original29/181 roles and shared2MiB console");
need((await read(W.programs.emit)).includes('ROLE_COUNTS = {"source":29,"native":181}'),"unchanged actual emitter counts");
const er=[];for(const p of D.whole_causal_evidence)er.push(await read(p));
const cold=JSON.parse(er[0]),stdout=JSON.parse(er[1]);
need(cold.status==="FAIL_ACTUAL_JOINT_HEAVISIDE_COLD_PRESERVED"&&cold.actual_HIA_compilation===false&&cold.error.message==="complete file exceeds fixed byte bound"&&cold.error.traceback.includes('custody.read(repair / "REPORT.json", limit=4 << 20)'),"whole original actual pre-cold failure retained");
need(stdout.report.bytes===5316621&&stdout.report.bytes>4194304&&stdout.report.bytes<33554432&&same(stdout.report,D.actual_report_identity_from_complete_stdout),"whole producer stdout demonstrates original bound mismatch");
need(er[2].includes('"role": "core-source-report"')&&er[2].includes(stdout.report.blob_sha)&&D.original_report_is_INDEX_ONLY===true&&D.actual_report_body_available_to_this_review===false,"whole original INDEX_ONLY record without invented body read");
await read(D.root_complete_finding);
return{schema:"heptatorch.i64-heaviside.complete-source-report-bound.hosted-review.v1",status:"PASS_COMPLETE_DERIVATION_AND_EXPLICIT_REPORT_CONTRACT_ONLY",checks:checks.length,complete_checks:checks,complete_inputs:[...files.values()].sort((a,b)=>(a.path+"@"+a.blob_sha)<(b.path+"@"+b.blob_sha)?-1:(a.path+"@"+a.blob_sha)>(b.path+"@"+b.blob_sha)?1:0),complete_input_versions:files.size,whole_input_bytes:[...files.values()].reduce((s,p)=>s+p.bytes,0),complete_code_routes:6,complete_literal_groups:18,complete_JSON_routes:2,complete_JSON_field_operations:8,runtime_files:175,runtime_Python:94,runtime_full_bytes:9578301,cold_files:129,cold_Python:61,cold_full_bytes:6548976,complete_report_bound:67108864,ordinary_custody_bound:33554432,process_receipt_bound:4194304,shared_console_bound:2097152,planned_source_controls:14,historical_full_SOURCE_report_body_read:false,new_actual_CPython:false,new_actual_Torch:false,new_actual_HIA:false,native_numeric_qualification:false,refs_written:false,CI_started:false,Actions_logs_artifacts_or_storage_requested:false};
}
