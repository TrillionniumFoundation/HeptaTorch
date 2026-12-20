function createSqrtComponentFocusedPeerReplay(U,T,G) {
  "use strict";
  return async function replaySqrtComponentFocusedPeer(input,readBlobRawString,captureCompleteRaw) {
    const checks=[],complete_read_roster=[],bodies={};
    const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error("sqrt focused replay: "+label);};
    const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)});
    const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    const capture=(stage,raw)=>{need(typeof captureCompleteRaw==="function","full capture callback available "+stage);need(captureCompleteRaw(stage,raw)===undefined,"synchronous full capture "+stage);};
    need(input.schema==="heptatorch.sqrt-component.focused-peer-input-map.v1","exact fixed source input schema");
    const requests=[];
    const add=(label,pin)=>{requests.push({label,pin});};
    for(const row of input.direct)add("direct:"+row.key,row.pin);
    for(const b of input.bounded){add("manifest:"+b.key,b.manifest);for(const p of b.complete_parts)add("piece:"+b.key+":"+p.ordinal,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});}
    for(const m of input.original_modules)add("module:"+m.blob_sha,{blob_sha:m.blob_sha,bytes:m.bytes,sha256:m.sha256});
    for(const [role,pin] of Object.entries(input.reviewers))add("reviewer:"+role,pin);
    for(const [role,pin] of Object.entries(input.expected))add("expected:"+role,pin);
    for(const [role,pin] of Object.entries(input.history))add("history:"+role,pin);
    for(const [role,pin] of Object.entries(input.helpers))add("helper:"+role,pin);
    for(const row of requests)complete_read_roster.push({label:row.label,expected:row.pin,observed:null});
    for(let start=0;start<requests.length;start+=4){
      const group=requests.slice(start,start+4);
      const settled=await Promise.allSettled(group.map(row=>readBlobRawString(row.pin.blob_sha)));
      for(let i=0;i<group.length;i++){
        const row=group[i],outcome=settled[i];
        if(outcome.status!=="fulfilled"){
          const failed=JSON.stringify({schema:"heptatorch.sqrt-component.peer-source-read-failure.v1",request:row,complete_read_roster,complete_checks:checks,throw_type:typeof outcome.reason,throw_string:String(outcome.reason),throw_stack:outcome.reason?.stack??null},null,2)+"\n";
          capture("complete-source-read-failure",failed);throw outcome.reason;
        }
        const raw=outcome.value;need(typeof raw==="string","complete raw string "+row.label);
        const actual=identity(raw);need(same(actual,row.pin),"entire immutable identity "+row.label);
        bodies[row.label]=raw;complete_read_roster[start+i].observed=actual;
      }
    }
    const raw={},complete_input_identities=[];
    for(const row of input.direct){raw[row.key]=bodies["direct:"+row.key];complete_input_identities.push({key:row.key,identity:row.pin});}
    for(const b of input.bounded){
      const m=JSON.parse(bodies["manifest:"+b.key]);
      need(m.separator===""&&same(m.whole,b.whole)&&same(m.complete_parts,b.complete_parts),"complete ordered manifest "+b.key);
      let at=0,whole="";
      for(const [index,p]of b.complete_parts.entries()){
        const part=bodies["piece:"+b.key+":"+p.ordinal];
        need(p.ordinal===index&&p.start===at&&p.end===at+p.bytes&&p.bytes<=800000,"contiguous bounded source piece "+b.key+" "+index);
        whole+=part;at=p.end;
      }
      need(same(identity(whole),b.whole),"full reconstructed source text identity "+b.key);
      raw[b.key]=whole;complete_input_identities.push({key:b.key,identity:b.whole});
    }
    const full={raw,complete_input_identities,complete_modules:input.original_modules.map(pin=>({pin,raw:bodies["module:"+pin.blob_sha]}))};
    for(const [historyKey,target]of [["empty_stride_repair","words"],["profile_projection_failure_repair","core"]]){
      const history=JSON.parse(bodies["history:"+historyKey]);let current=history.complete_before;
      for(const e of history.complete_edits){
        need(current.slice(e.offset,e.offset+e.before.length)===e.before,"whole history forward "+historyKey);
        current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
      }
      need(current===history.complete_after&&current===bodies["reviewer:"+target],"history repaired source exact "+historyKey);
      for(const e of history.complete_edits.slice().reverse()){
        need(current.slice(e.offset,e.offset+e.after.length)===e.after,"whole history inverse "+historyKey);
        current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);
      }
      need(current===history.complete_before,"history complete original restored "+historyKey);
    }
    const results={},rawResults={};
    for(const role of ["core","routes","words"]){
      const source=bodies["reviewer:"+role],fn=new Function("return ("+source+");")();
      const result=role==="core"?fn(full,U,T,G):role==="routes"?fn(full,U,T):fn(JSON.parse(raw.additions));
      const resultRaw=JSON.stringify(result,null,2)+"\n";
      rawResults[role]=resultRaw;capture("complete-"+role+"-result-before-comparison",resultRaw);
      need(resultRaw===bodies["expected:"+role],"complete result byte equality "+role);
      results[role]=result;
    }
    const result={schema:"heptatorch.sqrt-component.focused-independent-peer-replay.v1",status:"PASS_SOURCE_ONLY_NO_ACTUAL_QUALIFICATION",author_Ready:input.author_Ready,real_Square_parent:input.real_Square_parent,complete_read_roster,read_count:complete_read_roster.length,complete_source_bytes:complete_read_roster.reduce((n,r)=>n+r.expected.bytes,0),complete_replay_checks:checks.slice(),review_results:results,result_identities:Object.fromEntries(Object.entries(rawResults).map(([k,v])=>[k,identity(v)])),scope:{source_only:true,actual_native:false,actual_Torch:false,actual_payload:false,actual_job_log:false,actual_START:false,refs:false,actual_Owner_lifecycle:false,full_consumer_integration:false}};
    const resultRaw=JSON.stringify(result,null,2)+"\n";
    capture("complete-peer-replay-result",resultRaw);
    return result;
  };
}