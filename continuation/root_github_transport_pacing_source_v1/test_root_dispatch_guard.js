async function testRootDispatchGuard(createPacer,createGuard) {
  let assertions=0;
  const cases=[];
  const need=(ok,message)=>{assertions++;if(!ok)throw Error(message);};
  const settle=p=>p.then(value=>({value}),error=>({error}));
  function state(){let owner="root",pause=false;return {
    load:key=>key==="Root:GitHubNetworkLeaseOwner"?owner:key==="Root:GitHubNetworkPause"?pause:undefined,
    pause:()=>{pause=true;}, transfer:()=>{owner="peer";}};}
  {
    const s=state(),arg={pin:"unchanged"},value={isError:false};
    let release,starts=0,time=0;
    const original={read(input){need(this===original&&input===arg,"exact underlying this and argument");starts++;
      return new Promise(resolve=>{release=()=>resolve(value);});}};
    const provider=createGuard(original,s.load,["read"]);
    const p=createPacer({provider,now:()=>time,sleep:async ms=>{time+=ms;},persistMetadata:()=>{}});
    const first=settle(p.request("read",arg,false)),second=settle(p.request("read",arg,false));
    for(let n=0;n<4&&!release;n++)await Promise.resolve();
    need(typeof release==="function","first request dispatched");
    s.pause();release();
    const a=await first,b=await second;
    need(a.value===value,"in-flight provider result preserved");
    need(b.error?.name==="RootGitHubDispatchPaused"&&starts===1,"queued request stops before underlying provider");
    need(p.metadata().rate_403_count===0&&p.metadata().rate_429_count===0,"local pause is not HTTP failure");
    cases.push("external pause during first request stops queued dispatch");
  }
  {
    const s=state();let time=0,starts=0,sleeps=0;
    const original={write(arg){starts++;return arg;}},provider=createGuard(original,s.load,["write"]);
    const p=createPacer({provider,now:()=>time,sleep:async ms=>{need(ms===10000,"mutation gap remains fixed");time+=ms;sleeps++;s.transfer();},persistMetadata:()=>{}});
    const first={sequence:1},second={sequence:2};
    need(await p.request("write",first,true)===first,"first mutation result unchanged");
    const stopped=await settle(p.request("write",second,true));
    need(stopped.error?.name==="RootGitHubDispatchPaused"&&starts===1&&sleeps===1,"lease rechecked after sleep");
    cases.push("lease change during pacing sleep prevents dispatch");
  }
  {
    const s=state();let starts=0;
    const original={read(){starts++;}},provider=createGuard(original,s.load,["read"]);
    const p=createPacer({provider,now:()=>0,sleep:async()=>{},persistMetadata:()=>{}});
    const stopped=settle(p.request("read",null,false));s.pause();
    need((await stopped).error?.name==="RootGitHubDispatchPaused"&&starts===0,"pause before first microtask prevents provider call");
    cases.push("pause after enqueue before first dispatch prevents call");
  }
  {
    const s=state(),arg={nested:{same:true}},result={isError:false},error=new Error("provider rejected");
    let calls=0;
    const original={read(input){need(this===original&&input===arg,"exact this and object passthrough");calls++;
      if(calls===1)return result;if(calls===2)throw error;return Promise.reject(error);}};
    const provider=createGuard(original,s.load,["read"]);
    need(provider.read(arg)===result,"synchronous result identical");
    let thrown;try{provider.read(arg);}catch(e){thrown=e;}
    need(thrown===error,"synchronous exception identical");
    need((await settle(provider.read(arg))).error===error,"asynchronous rejection identical");
    need(Object.keys(provider).join(",")==="read","only explicit provider methods exposed");
    cases.push("provider arguments results errors and this preserved");
  }
  return {status:"PASS",cases,assertions,real_GitHub_API_calls:0,original_collector_calls:0,ref_writes:0,
    scope:"Local fake provider and fake clock only; pacer provider counters include local guarded dispatch attempts."};
}
