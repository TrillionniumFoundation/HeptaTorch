async function rootReviewGitHubPacer(create) {
  const cases = [];
  let assertions = 0;
  const need = (ok, message) => { assertions++; if (!ok) throw Error(message); };
  const eq = (a, b, message) => need(JSON.stringify(a) === JSON.stringify(b), message);
  const settled = p => p.then(value => ({ value }), error => ({ error }));
  function setup(provider) {
    let time = 0;
    const stamps = [];
    const p = create({provider, now: () => time,
      sleep: async ms => { need(ms > 0 && ms <= 45000, "bounded positive sleep"); time += ms; },
      persistMetadata: m => { need(Object.isFrozen(m), "frozen metadata"); stamps.push(m); }});
    return {p, stamps, now: () => time, advance: ms => { time += ms; }};
  }
  {
    const starts = [], a = {key: "unchanged"}, result = {isError: false, structuredContent: {status: 403}};
    let s;
    const provider = {read(arg) {need(this === provider && arg === a, "provider and args unchanged"); starts.push(s.now()); return result;}};
    s = setup(provider);
    const rs = await Promise.all([s.p.request("read", a, false), s.p.request("read", a, false)]);
    need(rs.every(x => x === result), "successful result identities unchanged");
    eq(starts, [0, 1000], "success payload cannot block next request");
    need(s.p.metadata().rate_403_count === 0, "success status data is not HTTP failure");
    cases.push("successful MCP status data remains successful");
  }
  {
    let s;
    const events = [];
    const provider = {create(a) {events.push([a.kind,a.id,s.now()]); return a;},
      read(a) {events.push(["GET",a.id,s.now()]); return a.id;}};
    s = setup(provider);
    async function preserve(id) {
      const pin = await s.p.request("create", {kind:"BODY",id}, true);
      await s.p.request("create", {kind:"JOURNAL",id:pin.id}, true);
      return s.p.request("read", pin, false);
    }
    const out = await Promise.all([preserve("a"),preserve("b")]);
    eq(out,["a","b"],"both nested chains complete");
    eq(events,[["BODY","a",0],["BODY","b",10000],["JOURNAL","a",20000],
      ["JOURNAL","b",30000],["GET","a",31000],["GET","b",32000]],"single-tool lock and journal ordering");
    need(s.stamps.every(m=>Object.values(m).every(v=>v===null||typeof v==="number")),"metadata contains no args or bodies");
    cases.push("shared metadata and evidence queue preserves callback order");
  }
  for (const code of [403,429]) {
    const failure = {isError:true,structuredContent:{error_data:{status:String(code)}}};
    let calls=0;
    const s=setup({invoke(){calls++;return failure;}});
    const first=settled(s.p.request("invoke",null,true)),next=settled(s.p.request("invoke",null,false));
    const a=await first,b=await next;
    need(a.value===failure,"original rate response unchanged");
    need(b.error?.name==="GitHubPacingBlocked"&&calls===1,"queued request is never dispatched");
    s.advance(7200000);
    const c=await settled(s.p.request("invoke",null,true));
    need(c.error?.name==="GitHubPacingBlocked"&&calls===1,"elapsed time cannot auto-reset a blocked instance");
    cases.push("rate "+code+" stops queued calls without retry");
  }
  {
    const error=Object.assign(new Error("provider failure"),{status:502});
    let calls=0;
    const s=setup({invoke(){calls++;if(calls===1)throw error;return {isError:false};}});
    const a=await settled(s.p.request("invoke",null,true));
    need(a.error===error,"original rejection preserved");
    const b=await s.p.request("invoke",null,true);
    need(b.isError===false&&calls===2,"non-rate failure permits closure metadata");
    need(s.now()===10000,"closure mutation remains paced");
    cases.push("non-rate rejection permits original closure path");
  }
  return {status:"PASS",cases,assertions,real_GitHub_API_calls:0,original_collector_calls:0,ref_writes:0};
}
