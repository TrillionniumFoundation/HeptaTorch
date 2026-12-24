async function runCompletedJobCaptureControls(H,make){
const checks=[];
const need=(x,m)=>{if(!x)throw Error(m);};
const refused=async(fn,s,needle)=>{let e=null;try{await fn(s);}catch(x){e=String(x);}need(e?.includes(needle),"expected "+needle);};
async function scenario(name,change,action){
 const mem=new Map(),s={run:101,job:201,head:"a".repeat(40),workflow_path:".github/workflows/synthetic.yml",job_name:"synthetic-completed",prefix:"synthetic/201/"},other={...s,job:202,prefix:"synthetic/202/"};
 const state={run:{id:101,head_sha:s.head,path:s.workflow_path,status:"in_progress",run_attempt:1,conclusion:null},jobs:[{id:201,run_attempt:1,head_sha:s.head,run_id:101,name:s.job_name,status:"completed",conclusion:"success",steps:[]},{id:202,run_attempt:1,head_sha:s.head,run_id:101,name:s.job_name,status:"completed",conclusion:"success",steps:[]}],fetches:0,failSave:false,failFetch:false};
 const mockIO={put:async(path,raw)=>{if(state.failSave&&path.endsWith("complete-tool-response.json"))throw Error("synthetic interrupted retention");return{path,...H.identity(raw)};},json:async(path,x)=>({path,...H.identity(JSON.stringify(x,null,2)+"\n")})};
 const mockG={getJSON:async path=>path.includes("/jobs?")?{jobs:state.jobs}:state.run};
 const fetch=async()=>{state.fetches++;if(state.failFetch)throw Error("synthetic transport failure");return{structuredContent:{content:"synthetic stopped complete terminal\n"}};};
 if(change)change(mem,state,s,other);
 const fn=make(H,mockIO,mockG,fetch,k=>mem.get(k),(k,v)=>mem.set(k,v),[s,other]);
 await action(fn,s,other,state,mem);
 checks.push({name,passed:true,synthetic_fetches:state.fetches});
}
await scenario("completed job while sibling/run unfinished",null,async(fn,s,o,t)=>{const r=await fn(s);need(r.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"&&t.fetches===1,"positive");});
await scenario("same job reused without second GET",null,async(fn,s,o,t)=>{await fn(s);const r=await fn(s);need(r.reused===true&&t.fetches===1,"reuse");});
await scenario("two declared sibling jobs each exactly one GET",null,async(fn,s,o,t)=>{await fn(s);await fn(o);need(t.fetches===2,"siblings");});
await scenario("unfinished job refused",(_,t)=>t.jobs[0].status="queued",async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
await scenario("changed head refused",(_,t)=>t.run.head_sha="b".repeat(40),async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
await scenario("undeclared job refused",null,async(fn,s,o,t)=>{await refused(fn,{...s,job:203},"unregistered");need(t.fetches===0,"zero");});
await scenario("legacy closed run refused",m=>m.set("R92:LogGETStops",[101]),async(fn,s,o,t)=>{await refused(fn,s,"closed legacy");need(t.fetches===0,"zero");});
await scenario("transport failure retained without retry",(_,t)=>t.failFetch=true,async(fn,s,o,t)=>{const r=await fn(s);need(r.status==="TRANSPORT_STOP_NO_QUALIFICATION","failure");await fn(s);need(t.fetches===1,"one");});
await scenario("interrupted retention after GET does not retry",(_,t)=>t.failSave=true,async(fn,s,o,t)=>{await refused(fn,s,"synthetic interrupted retention");await refused(fn,s,"existing durable job intent");need(t.fetches===1,"one");});
await scenario("wrong run ID refused",(_,t)=>t.run.id=999,async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
await scenario("mismatched job attempt refused",(_,t)=>t.jobs[0].run_attempt=2,async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
await scenario("restored intent without stop refuses retry",m=>m.set("R309:JobCaptureIntent:101:201",{path:"synthetic/201/capture-intent.json"}),async(fn,s,o,t)=>{await refused(fn,s,"existing durable job intent");need(t.fetches===0,"zero");});
await scenario("completed source job while downstream run queued",(_,t)=>{t.run.status="queued";t.jobs[1].status="queued";},async(fn,s,o,t,m)=>{const r=await fn(s),v=m.get("R309:JobCapture:101:201");need(t.fetches===1&&r.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"&&v.observed_run_status==="queued"&&v.original_run_conclusion===null&&v.qualification_claimed===false,"queued completed source remains unqualified");});
await scenario("queued source job in queued run refused",(_,t)=>{t.run.status="queued";t.jobs[0].status="queued";},async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
await scenario("unknown run state still refused",(_,t)=>t.run.status="unknown-synthetic",async(fn,s,o,t)=>{await refused(fn,s,"exact terminal");need(t.fetches===0,"zero");});
return {schema:"heptatorch.completed-job-capture.synthetic-controls.v3",checks,check_count:checks.length,actual_GitHub_log_GETs:0,legacy_budget_mutations:0,serial_root_invocations_required:true};
}
