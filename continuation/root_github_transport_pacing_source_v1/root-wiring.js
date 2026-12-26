async function createPacedRootHelpers(T,load,store,label) {
  if (load("Root:GitHubNetworkLeaseOwner") !== "root" ||
      load("Root:GitHubNetworkPause") !== false) {
    throw Error("Root GitHub network lease is paused or owned elsewhere");
  }
  const source=load("R2957:PacerSource");
  const make=Function(load("R163:Publication:CreateHelpers")+";return createResilientRootHelpers")();
  const baseline=make(T,load,store),id=baseline.H.identity(source.raw);
  if(id.blob_sha!=="50d99361e1371b8ca48a68f10704ef533623cbf5"||id.bytes!==5438||
     id.sha256!=="315788c24e1348a5c36031e8623fc22f90beab10a3675d7563e237f3ed4a333e") {
    throw Error("Exact reviewed pacer SOURCE required");
  }
  const prior=load("Root:GitHubPacingLastMetadata");
  if(prior&&(prior.rate_403_count>0||prior.rate_429_count>0)) {
    throw Error("A new pacer instance is not a rate-limit reset");
  }
  const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  if(prior) {
    const due=Math.max(prior.last_request_start_ms===null?0:prior.last_request_start_ms+1000,
      prior.last_mutation_start_ms===null?0:prior.last_mutation_start_ms+10000);
    while(Date.now()<due) await sleep(Math.min(45000,Math.ceil(due-Date.now())));
  }
  const classes={
    mcp__codex_apps__github_fetch:false,
    mcp__codex_apps__github_fetch_blob:false,
    mcp__codex_apps__github_fetch_workflow_job_logs:false,
    mcp__codex_apps__github_fetch_commit_workflow_runs:false,
    mcp__codex_apps__github_create_blob:true,
    mcp__codex_apps__github_create_tree:true,
    mcp__codex_apps__github_create_commit:true,
    mcp__codex_apps__github_update_ref:true
  };
  const provider=createRootDispatchProvider(T,load,Object.keys(classes));
  const pacer=Function(source.raw+";return createGitHubRequestPacer;")()({
    provider,now:()=>Date.now(),sleep,persistMetadata:m=>{
      store("Root:GitHubPacingLastMetadata",m);
      store(label+":pacing",m);
      if(m.rate_403_count>0||m.rate_429_count>0)store("Root:GitHubNetworkPause",true);
    }
  });
  const paced=Object.create(null);
  for(const [name,mutation]of Object.entries(classes)) {
    if(typeof T[name]!=="function")throw Error("Missing exact GitHub provider tool "+name);
    paced[name]=args=>{
      if(load("Root:GitHubNetworkLeaseOwner")!=="root"||load("Root:GitHubNetworkPause")!==false) {
        throw Error("Root GitHub network lease paused before enqueue");
      }
      return pacer.request(name,args,mutation);
    };
  }
  return {...make(paced,load,store),tools:paced,pacer};
}

function createRootDispatchProvider(T,load,names) {
  const guarded=Object.create(null);
  for(const name of names) {
    const original=T[name];
    if(typeof original!=="function")throw Error("Missing exact GitHub provider tool "+name);
    guarded[name]=args=>{
      if(load("Root:GitHubNetworkLeaseOwner")!=="root"||load("Root:GitHubNetworkPause")!==false) {
        const error=new Error("Root GitHub network lease paused before provider dispatch");
        error.name="RootGitHubDispatchPaused";
        throw error;
      }
      return Reflect.apply(original,T,[args]);
    };
  }
  return guarded;
}
