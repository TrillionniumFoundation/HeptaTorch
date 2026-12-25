return async function reviewRateLimitSuccessor(IO,H,options){
"use strict";
let count=0;const checks=[],whole=[];
const need=(v,n)=>{count++;if(!v)throw Error("Rate successor: "+n);checks.push(n);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function read(p){const r=await IO.read(p);need(typeof r==="string"&&same(H.identity(r),p3(p)),"whole "+p.path);whole.push(p);return r;}
function literal(raw,edits,inverse=false){for(const e of inverse?[...edits].reverse():edits){const from=inverse?e.after:e.before,to=inverse?e.before:e.after;need(typeof from==="string"&&from.length>0&&raw.split(from).length===2,"one complete literal "+e.label+(inverse?" inverse":""));raw=raw.replace(from,to);}return raw;}
function patch(value,operations,inverse=false){const out=JSON.parse(JSON.stringify(value));for(const op of inverse?[...operations].reverse():operations){let parent=out;for(const k of op.path.slice(0,-1)){need(parent&&typeof parent==="object"&&k in parent,"JSON parent "+op.path.join("/"));parent=parent[k];}const key=op.path.at(-1),fromPresent=inverse?op.after_present!==false:op.before_present!==false,toPresent=inverse?op.before_present!==false:op.after_present!==false,from=inverse?op.after:op.before,to=inverse?op.before:op.after;
need((key in parent)===fromPresent&&(!fromPresent||same(parent[key],from)),"whole JSON preimage "+op.path.join("/"));if(toPresent)parent[key]=to;else delete parent[key];}return out;}
function def(raw,name,indent=0){const lines=raw.split("\n"),prefix=" ".repeat(indent)+"def "+name+"(";const first=lines.findIndex(x=>x.startsWith(prefix));need(first>=0,"definition "+name);let end=first+1;for(;end<lines.length;end++){const line=lines[end];if(line.trim()&&line.length-line.trimStart().length<=indent&&!line.trimStart().startsWith("#"))break;}return lines.slice(first,end).join("\n");}
const Draw=await read(options.derivation),D=JSON.parse(Draw);
need(D.schema==="heptatorch.fixed-power-artifact-evidence-recovery.rate-limit-successor.v1","precise rate successor domain");
const before={},after={};
for(const role of ["program","request","workflow"]){before[role]=await read(D.before.complete_physical_aliases[role]);need(same(p3(D.before.complete_physical_aliases[role]),p3(D.before[role])),"complete original alias "+role);after[role]=await read(D.after[role]);}
need(D.complete_program_literal_edits.length===4&&literal(before.program,D.complete_program_literal_edits)===after.program&&literal(after.program,D.complete_program_literal_edits,true)===before.program,"whole program four-literal forward/inverse");
const bq=JSON.parse(before.request),aq=JSON.parse(after.request),bw=JSON.parse(before.workflow),aw=JSON.parse(after.workflow);
need(D.complete_request_JSON_leaf_operations.length===9&&JSON.stringify(patch(bq,D.complete_request_JSON_leaf_operations),null,2)+"\n"===after.request&&JSON.stringify(patch(aq,D.complete_request_JSON_leaf_operations,true),null,2)+"\n"===before.request,"whole request nine-leaf forward/inverse");
need(D.complete_workflow_JSON_leaf_operations.length===3&&JSON.stringify(patch(bw,D.complete_workflow_JSON_leaf_operations),null,2)+"\n"===after.workflow&&JSON.stringify(patch(aw,D.complete_workflow_JSON_leaf_operations,true),null,2)+"\n"===before.workflow,"whole YAML three-leaf forward/inverse");
const oldRun=bw.jobs["recover-power-artifact"].steps[1].run,newRun=aw.jobs["recover-power-artifact"].steps[1].run;
need(D.complete_recovery_shell_literal_edits.length===2&&literal(oldRun,D.complete_recovery_shell_literal_edits)===newRun&&literal(newRun,D.complete_recovery_shell_literal_edits,true)===oldRun,"entire shell two identity literals only");
need(same(aq.program,D.after.program)&&same(aq.artifact,bq.artifact)&&same(aq.target,bq.target)&&same(aq.sources,bq.sources),"fixed original target/artifact/source bodies unchanged");
const limits=aq.transport_limits;
for(const [k,v]of Object.entries(bq.transport_limits))need(["work_seconds","publication_seconds"].includes(k)||limits[k]===v,"old transport limit unchanged "+k);
need(limits.publication_seconds===9000&&limits.work_seconds===12900&&limits.failure_finalize_seconds===60,"authorized new evidence transport clocks only");
need(limits.max_api_rate_retries===5&&limits.secondary_backoff_initial_seconds===60&&limits.secondary_backoff_max_seconds===960&&limits.api_rate_reset_margin_seconds===1,"explicit finite backoff contract");
need(same(limits,D.final_transport_limits),"entire final limits table");
const embedded=after.program.split("\n").find(x=>x.startsWith("LIMITS = json.loads("));need(same(JSON.parse(JSON.parse(embedded.slice("LIMITS = json.loads(".length,-1))),limits),"program/request entire LIMITS agree");

need(after.program.includes("import email.utils\n")&&after.program.includes("self.api_not_before = 0.0"),"only standard HTTP date parser and quota state added");
const unchanged={};
for(const [name,indent]of [["storage_response",4],["download_once",4],["api_json",4],["pace_git",4],["restore_original_rosters",0],["seed_selection",0],["publish_originals",0],["bootstrap",0],["run_recovery",0],["stable_inputs",0],["safe_failure",0]]){
const b=def(before.program,name,indent),a=def(after.program,name,indent);need(a===b,"complete unchanged "+name);unchanged[name]=H.identity(a);
}
const methods={};for(const name of ["wait_api","observe_api_limits","rate_retry_delay","api_response"])methods[name]=def(after.program,name,4);
const has=(r,t,label)=>need(r.includes(t),label);
has(methods.wait_api,"seconds < self.clock.remaining()","server wait fits current stage/global remainder");
has(methods.wait_api,"time.sleep(seconds)","wait exact server-derived delay");
need(methods.wait_api.split("self.clock.check()").length===3,"deadline checks before and after wait");
has(methods.observe_api_limits,'"X-RateLimit-Remaining"',"remaining quota read");
has(methods.observe_api_limits,'"X-RateLimit-Reset"',"reset epoch read");
has(methods.observe_api_limits,'values.get("remaining") == 0',"proactive exhausted-window wait");
has(methods.observe_api_limits,'values["reset"] + LIMITS["api_rate_reset_margin_seconds"] - time.time()',"actual reset plus margin respected");
has(methods.rate_retry_delay,'response.headers.get("Retry-After")',"Retry-After read");
has(methods.rate_retry_delay,"email.utils.parsedate_to_datetime(retry_header)","HTTP-date Retry-After supported");
has(methods.rate_retry_delay,"date.tzinfo is not None","aware HTTP date required");
has(methods.rate_retry_delay,'response.status == 429 or response.status == 403',"only403/429 rate classification");
has(methods.rate_retry_delay,"(primary or secondary_message or retry_header is not None)","403 requires rate signal");
has(methods.rate_retry_delay,'"ordinary_authentication_or_permission_error_is_not_retried"',"ordinary forbidden/auth error does not retry");
has(methods.rate_retry_delay,'attempt < LIMITS["max_api_rate_retries"]',"finite retry count");
has(methods.rate_retry_delay,'LIMITS["secondary_backoff_initial_seconds"] * (2 ** attempt)',"successive secondary exponential backoff");
has(methods.rate_retry_delay,"delay = max(retry_after, reset_delay, backoff)","never shorten server Retry-After/reset");
has(methods.api_response,'for attempt in range(LIMITS["max_api_rate_retries"] + 1):',"initial request plus at most5 retries");
need(methods.api_response.indexOf("body = None if payload is None else encode(payload)")<methods.api_response.indexOf("for attempt in range"),"same immutable payload prepared outside retry loop");
has(methods.api_response,"urllib.request.Request(url, data=body, headers=headers, method=method)","same URL/method/body/headers on retry");
has(methods.api_response,'method == "POST" and path == blob_base',"original POST-only immutable write gate");
has(methods.api_response,'parsed.hostname == "api.github.com"',"same exact authenticated host");
has(methods.api_response,"except urllib.error.HTTPError as error:","only HTTP status is intercepted");
has(methods.api_response,"if response.status not in (403, 429):\n                    return response, record","other statuses returned to original strict gate");
has(methods.api_response,"except BaseException:\n                response.close()\n                raise","exception closes response and propagates");
has(methods.api_response,"self.pace_git()","every repeated Git request retains1.1 pacing");
need((after.program.match(/"Authorization": "Bearer " \+ self\.token/g)||[]).length===1,"one original Authorization construction");
has(after.program,'self.download_body_requests == 1',"one ZIP body remains exact");
has(after.program,'"immutable_POST_then_whole_GET_bytes_and_three_identities"',"no skipped whole Git readback");
const steps=aw.jobs["recover-power-artifact"].steps;
need(same(steps.map(x=>x["timeout-minutes"]),[5,217,1])&&aw.jobs["recover-power-artifact"]["timeout-minutes"]===225,"223/225 transport minutes");
need(120+1800+1800+9000===12720&&12720<=limits.work_seconds&&limits.work_seconds+60===12960&&217*60-12960===60,"phase/work/step arithmetic");
need(same(aw.permissions,bw.permissions)&&same(aw.on,bw.on)&&same(steps[0],bw.jobs["recover-power-artifact"].steps[0])&&same(steps[2],bw.jobs["recover-power-artifact"].steps[2]),"permissions/trigger/five checkout/receipt unchanged");
const table=newRun.split("\n").find(x=>x.startsWith("expected = json.loads("));
need(same(JSON.parse(JSON.parse(table.slice("expected = json.loads(".length,-1))),[D.after.program,D.after.request])&&newRun.includes('--request-sha256 "'+D.after.request.sha256+'"'),"actual preflight/argv final pins");

const selection=JSON.parse(await read(D.fixed_original_sources.selection));
const rolePins=selection.recorded_roles.filter(x=>x.identity).map(x=>x.identity);
const rows={roles403:rolePins,roles403plus3:[...rolePins,...selection.extra_outer_process_files.map(x=>x.identity)]};
for(const [name,pins]of Object.entries(rows)){const unique=[...new Map(pins.map(p=>[p.blob_sha,p])).values()],expected=D.known_descriptor_calculation[name];need(pins.length===expected.rows&&unique.length===expected.whole_file_unique_identities&&unique.reduce((n,p)=>n+p.bytes,0)===expected.unique_original_bytes&&unique.reduce((n,p)=>n+Math.max(1,Math.ceil(p.bytes/400000)),0)===expected.raw_per_file_split_parts&&unique.reduce((n,p)=>n+Math.max(1,Math.ceil((Math.ceil(p.bytes/3)*4)/400000)),0)===expected.all_base64_per_file_split_parts,"known complete descriptor budget "+name);}
need(D.validation.prior_entries_remain_CLOSED===true&&D.validation.CPython_execution===false&&D.validation.HTTP_execution===false&&D.validation.ZIP_download===false,"delta-only static boundary");
return{schema:"heptatorch.fixed-power-artifact-evidence-recovery.rate-limit-review.v1",status:"PASS_FINITE_RATE_LIMIT_SOURCE_DELTA",checks:count,checked_conditions:checks,whole_sources:whole,whole_source_count:whole.length,whole_source_bytes:whole.reduce((n,p)=>n+p.bytes,0),
execution:D.after,complete_inverse:{program_literals:4,request_JSON_leaves:9,workflow_JSON_leaves:3,shell_literals:2},unchanged_complete_functions:unchanged,new_method_identities:Object.fromEntries(Object.entries(methods).map(([k,r])=>[k,H.identity(r)])),
budget:D.budget,rate_contract:D.rate_contract,known_descriptor_calculation:D.known_descriptor_calculation,
boundaries:{old_entries_replayed:false,Python_or_HTTP_executed:false,ZIP_downloaded:false,success_fixture_created:false,whole_owner_or_numerical_tests_executed:false,actual_runtime_API_quota_or_size_fit_proven:false,native_numeric_qualification:false},author_is_original_recovery_program_author:true};
};