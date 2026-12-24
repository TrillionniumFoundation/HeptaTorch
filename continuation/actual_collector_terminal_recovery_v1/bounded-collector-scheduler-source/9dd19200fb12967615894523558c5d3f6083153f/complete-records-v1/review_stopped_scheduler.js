function reviewStoppedScheduler(H, terminal, D, contractRaw, tail, context) {
 const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function need(ok,label){if(!ok)throw Error("stopped bounded scheduler review: "+label);checks.push(label);}
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const equal=(a,b)=>same(canonical(a),canonical(b));
 const ids=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const records=new Map();
 for(const row of D.rows){need(!records.has(row.role),"one complete raw role "+row.role);
  need(equal(H.identity(row.raw),row.identity)&&equal(row.identity,row.declared_identity),"complete original raw body "+row.role);
  records.set(row.role,row);}
 need(D.indexes.length===0&&D.missing.length===0,"all stopped files are complete, with no INDEX or missing role");
 need(records.size===258,"exact258 complete stopped output records");
 need(equal(H.identity(terminal),context.terminal_identity),"entire fixed actual terminal");
 const used=new Set();
 function raw(role){need(records.has(role),"whole required output "+role);used.add(role);return records.get(role).raw;}
 function json(role){const s=raw(role),v=JSON.parse(s);function numbers(x){if(typeof x==="number")need(Number.isSafeInteger(x),"exact integer JSON metadata "+role);else if(Array.isArray(x))x.forEach(numbers);else if(x&&typeof x==="object")Object.values(x).forEach(numbers);}numbers(v);return v;}
 function exact(role,value){need(raw(role)===JSON.stringify(value)+"\n","whole original compact JSON "+role);}
 const report=json("controls--report.json"),C=JSON.parse(contractRaw);
 need(JSON.stringify(report,null,2)+"\n"===raw("controls--report.json"),"whole canonical main report, without duplicate keys or rounded integers");
 need(report.schema==="heptatorch.native130.bounded-collector-scheduler-SOURCE.v1"&&report.status==="PASS_ACTUAL_BASH_BOUNDED_SCHEDULER_SOURCE_ONLY","actual main SOURCE result");
 need(equal(report.contract,H.identity(contractRaw))&&equal(H.identity(tail),ids(C.tail)),"entire declared current contract and executed tail");
 need(report.scenario_count===9&&report.complete_fixture_invocations===63&&report.complete_original_collector_function_bytes===26701&&report.actual_Bash_syntax===true&&report.exact_original_output_schemas_preserved===true,"all actual SOURCE counts");
 for(const name of ["actual_original_native_collectors_executed","actual_native","actual_Torch","timeout_root_cause_proven","full_PyTorch_qualification"])need(report[name]===false,"SOURCE scope remains limited "+name);
 need(equal(report.original_process_deadlines,C.original_deadlines),"all original native deadlines unchanged");
 need(equal(report.complete_fixed_files,[C.original_coordinator,C.candidate,C.tail].map(pin=>({pin,identity:ids(pin)}))),"every fixed whole original/coordinator/tail identity");
 need(raw("controls--syntax.stdout")===""&&raw("controls--syntax.stderr")==="","actual Bash syntax check emitted no errors");
 need(raw("source.stderr")==="","actual whole SOURCE stderr is empty");
 exact("source-exit.json",{schema:"heptatorch.bounded-scheduler.source-exit.v1",exit_code:0,pin_exit_code:0,source_invoked:true,source_only:true,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false});
 need(equal(json("source.stdout"),{actual_native:false,fixture_invocations:63,scenarios:9,source_only:true,status:report.status}),"whole actual SOURCE stdout counts");
 const keys=["core_mean","core_typed","public_mean_tensor","public_mean_functional","public_interfaces","f32_mean100","arg164_scalar29"];
 need(equal(C.collector_keys,keys)&&C.max_parallel_collectors===2,"all seven original keys and bounded2 contract");
 const scenarios=[["all-zero",keys.map(()=>0)],...keys.map((key,i)=>["failure-"+key,keys.map((_,j)=>i===j?17:0)]),["all-nonzero",keys.map((_,i)=>11+i)]];
 need(equal(report.actual_Bash_fixture_scenarios.map(r=>r.name),scenarios.map(([name])=>name)),"complete ordered nine actual scenarios");
 const summaries=[];
 const stamp=s=>{need(/^[1-9][0-9]*\.[0-9]{6}$/.test(s),"exact microsecond Bash clock text");const[a,b]=s.split(".");return BigInt(a)*1000000n+BigInt(b);};
 let commonPrefix=null;
 for(let si=0;si<scenarios.length;si++){
  const [name,exits]=scenarios[si],p="controls--"+name+"--",launch=p+"scope--collector-launch--",schedule=p+"scope--collector-schedule--";
  const fixture=raw(p+"exact-tail-fixture.sh");
  let expected="#!/usr/bin/env bash\nset -euo pipefail\n";
  for(let i=0;i<keys.length;i++)expected+="run_"+keys[i]+"() {\n  printf \"start\\t%s\\n\" \"$EPOCHREALTIME\"\n  printf \"fixture-"+keys[i]+"\\n\" >&2\n  sleep 0.06\n  printf \"finish\\t%s\\n\" \"$EPOCHREALTIME\"\n  return "+exits[i]+"\n}\n";
  expected+=tail;need(fixture===expected,"entire actual fixture and original3254-byte tail "+name);
  need(raw(p+"stdout.raw")===""&&raw(p+"stderr.raw")==="","all child streams separately retained "+name);
  const plan={schema:"heptatorch.public4019-unified-native.bounded-schedule.v1",max_parallel_collectors:2,collector_invocations:7,finite_suite_families:7,planned_native_children:14,planned_reference_children:7,cold_builds:2,original_outer_seconds:3600,original_cleanup_seconds:30,original_seal_seconds:60,original_child_seconds:600,postvalidation_deadline_seconds_where_present:300,original_step_minutes:75,all_original_calls_preserved:true,resource_contention_cause_proven:false,full_PyTorch_qualification:false};
  exact(schedule+"plan.json",plan);
  const events=raw(schedule+"events.tsv").trimEnd().split("\n").map(l=>l.split("\t"));
  need(events.length===14&&events.every(row=>row.length===5),"all seven launches and seven waits "+name);
  const pending=new Map(),launched=[],reaped=[],eventBounds=new Map();let peak=0;
  for(const [kind,key,pid,time,code]of events){
   need(keys.includes(key)&&/^[1-9][0-9]*$/.test(pid),"event key and PID "+name+"/"+key);const at=stamp(time);
   if(kind==="launched"){need(!launched.includes(key)&&!pending.has(key)&&code==="-","exactly once launch "+name+"/"+key);pending.set(key,pid);launched.push(key);eventBounds.set(key,{launched:at});peak=Math.max(peak,pending.size);need(pending.size<=2,"maximum two outstanding processes "+name);}
   else {need(kind==="reaped"&&pending.get(key)===pid&&code===String(exits[keys.indexOf(key)]),"complete matching original wait status "+name+"/"+key);pending.delete(key);reaped.push(key);eventBounds.get(key).reaped=at;need(at>=eventBounds.get(key).launched,"wait follows launch "+name+"/"+key);}
  }
  need(pending.size===0&&equal(launched,keys)&&equal(reaped,keys)&&peak===2,"every collector reaped despite earlier failure "+name);
  const intervals=[];let minDuration=null,maxDuration=0n;
  for(let i=0;i<keys.length;i++){
   const key=keys[i],code=exits[i];
   exact(launch+key+".exit.json",{schema:"heptatorch.public4019-unified-native.collector-launch.v1",key,status:code===0?"RETURNED_ZERO":"RETURNED_NONZERO",exit_code:code,original_outer_seconds:3600,original_cleanup_seconds:30,original_seal_seconds:60,original_child_seconds:600,postvalidation_deadline_seconds_where_present:300,raw_original_streams_preserved:true,historical_pass_transferred:false,full_PyTorch_qualification:false});
   need(raw(launch+key+".stderr")==="fixture-"+key+"\n","whole original per-child stderr "+name+"/"+key);
   const stdout=raw(launch+key+".stdout"),lines=stdout.trimEnd().split("\n");
   need(lines.length===2&&stdout===lines.join("\n")+"\n"&&lines[0].startsWith("start\t")&&lines[1].startsWith("finish\t"),"whole two-line original per-child stdout "+name+"/"+key);
   const a=stamp(lines[0].slice(6)),b=stamp(lines[1].slice(7));
   need(b>a&&eventBounds.get(key).reaped>=b,"actual child finishes before parent wait completes "+name+"/"+key);
   const duration=b-a;minDuration=minDuration===null||duration<minDuration?duration:minDuration;maxDuration=duration>maxDuration?duration:maxDuration;
   intervals.push([a,1],[b,-1]);
  }
  let active=0,peakIntervals=0;
  intervals.sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:a[1]-b[1]);
  for(const [time,d]of intervals){active+=d;need(active>=0&&active<=2,"actual child wall-clock intervals bounded "+name);peakIntervals=Math.max(peakIntervals,active);}
  need(active===0,"all actual intervals ended "+name);
  exact(schedule+"complete.json",{schema:"heptatorch.public4019-unified-native.bounded-schedule-complete.v1",max_parallel_collectors:2,launched:7,reaped:7,all_seven_returned:true,historical_pass_transferred:false,full_PyTorch_qualification:false});
  const final=json(launch+"complete-launch-status.json"),suffix="/hia-bounded-scheduler-source-"+context.run+"-"+context.attempt+"/controls/"+name+"/scope/native";
  need(typeof final.build_directory==="string"&&final.build_directory.startsWith("/")&&final.build_directory.endsWith(suffix)&&!final.build_directory.includes("/../"),"same exact actual run and attempt scope "+name);
  const prefix=final.build_directory.slice(0,-suffix.length);if(commonPrefix===null)commonPrefix=prefix;need(prefix===commonPrefix,"one actual runner temporary root");
  exact(launch+"complete-launch-status.json",{schema:"heptatorch.public4019-unified-native.seven-calls.v1",all_returned_zero:exits.every(x=>x===0),collector_invocations:7,finite_suite_families:7,planned_native_children:14,planned_reference_children:7,build_directory:final.build_directory,cold_builds:2,historical_pass_transferred:false,full_PyTorch_qualification:false});
  const result={name,status:"PASS",original_exit_codes:exits,actual_Bash_exit:exits.some(x=>x!==0)?1:0,peak_outstanding_collectors:peak,complete_original_output_files:22,complete_scheduler_output_files:3,script_identity:H.identity(fixture)};
  need(equal(result,report.actual_Bash_fixture_scenarios[si]),"entire source scenario matches all original raw files "+name);
  summaries.push({...result,peak_actual_child_intervals:peakIntervals,minimum_fixture_duration_microseconds:minDuration.toString(),maximum_fixture_duration_microseconds:maxDuration.toString()});
 }
 need(used.size===records.size&&[...records.keys()].every(k=>used.has(k)),"every258 original body consumed, with no unexplained output");
 return {schema:"heptatorch.root.actual-bounded-scheduler-full-output-review.v1",status:"PASS_ALL_ACTUAL_STOPPED_BASH_SOURCE_OUTPUTS",run:context.run,job:context.job,head:context.head,attempt:context.attempt,terminal_identity:context.terminal_identity,complete_record_count:records.size,complete_record_bytes:D.rows.reduce((n,r)=>n+r.identity.bytes,0),source_report_identity:H.identity(records.get("controls--report.json").raw),checks,check_count:checks.length,scenarios:summaries,original_collector_prefix_bytes:26701,exact_executed_tail_identity:H.identity(tail),actual_Bash_fixture_invocations:63,actual_Bash_scenarios:9,actual_native_collectors:false,actual_native:false,actual_Torch:false,timeout_contention_root_cause_proven:false,full_PyTorch_qualification:false};
}