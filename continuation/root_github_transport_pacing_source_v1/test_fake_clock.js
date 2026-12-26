async function testGitHubRequestPacer(create) {
  let assertions = 0;
  const results = [];
  const ok = (value, message) => {
    assertions += 1;
    if (!value) throw new Error(message);
  };
  const equal = (a, b, message) => ok(JSON.stringify(a) === JSON.stringify(b), message);
  const outcome = p => Promise.resolve(p).then(
    value => ({ ok: true, value }), error => ({ ok: false, error }));
  function fakeClock(t = 0) {
    return { t, waits: [], now() { return this.t; },
      async sleep(ms) { this.waits.push(ms); this.t += ms; } };
  }
  function build(provider, c, persist) {
    const snapshots = [];
    const p = create({ provider, now: () => c.now(), sleep: ms => c.sleep(ms),
      persistMetadata: persist || (s => snapshots.push(s)) });
    return { p, snapshots };
  }
  async function bounded(promise) {
    let finished = false, value, error;
    promise.then(v => { value = v; finished = true; },
                 e => { error = e; finished = true; });
    for (let i = 0; i < 3000 && !finished; i++) await Promise.resolve();
    ok(finished, "fake-clock task deadlocked");
    if (error) throw error;
    return value;
  }
  async function test(name, fn) {
    const before = assertions;
    await fn();
    results.push({ name, status: "PASS", assertions: assertions - before });
  }
  await test("identity_fifo_and_explicit_classification", async () => {
    const c = fakeClock(), seen = [], a = { secret: "argument" };
    const answers = [{ value: 1 }, { value: 2 }, { value: 3 }];
    const provider = { call(x) {
      ok(this === provider, "provider this changed");
      seen.push([x, c.t]); return answers[seen.length - 1];
    }};
    const { p } = build(provider, c);
    let rejected = false;
    try { p.request("call", a); } catch (_) { rejected = true; }
    ok(rejected && seen.length === 0, "mutation classification was optional");
    const returned = await Promise.all([
      p.request("call", a, false), p.request("call", a, false),
      p.request("call", a, false)]);
    equal(seen.map(x => x[1]), [0, 1000, 2000], "read start spacing");
    ok(seen.every(x => x[0] === a), "argument identity changed");
    ok(returned.every((v, i) => v === answers[i]), "result identity changed");
    ok(p.metadata().provider_start_count === 3, "dispatch count");
  });
  await test("one_shared_mutation_start_gap", async () => {
    const c = fakeClock(), events = [];
    const provider = { call(x) { events.push([x, c.t]); return x; } };
    const { p } = build(provider, c);
    await Promise.all([
      p.request("call", "write-a", true), p.request("call", "read-a", false),
      p.request("call", "write-b", true), p.request("call", "read-b", false),
      p.request("call", "write-c", true)]);
    equal(events.map(x => x[1]), [0, 1000, 10000, 11000, 20000], "write gaps");
    ok(p.metadata().mutation_start_count === 3, "write count");
  });
  await test("provider_completion_serializes_calls", async () => {
    const c = fakeClock(), starts = []; let active = 0, peak = 0;
    const provider = { async call(x) {
      active += 1; peak = Math.max(peak, active); starts.push(c.t);
      if (x === 0) await c.sleep(3500);
      active -= 1; return x;
    }};
    const { p } = build(provider, c);
    await Promise.all([0, 1, 2].map(x => p.request("call", x, false)));
    equal(starts, [0, 3500, 4500], "start gap uses actual elapsed clock");
    ok(peak === 1 && active === 0, "provider calls overlapped");
  });
  await test("sleep_chunk_45000_and_clock_rollback", async () => {
    const c = fakeClock(100000), starts = [];
    const { p } = build({ call() { starts.push(c.t); } }, c);
    await p.request("call", null, false); c.t = 0;
    await p.request("call", null, false);
    equal(c.waits, [45000, 45000, 11000], "sleep chunk limit");
    equal(starts, [100000, 101000], "rollback dispatched too early");
  });
  await test("early_sleep_return_rechecks_clock", async () => {
    const c = fakeClock(), starts = [];
    c.sleep = async function(ms) { this.waits.push(ms); this.t += Math.min(ms, 200); };
    const { p } = build({ call() { starts.push(c.t); } }, c);
    await p.request("call", null, false);
    await p.request("call", null, false);
    equal(starts, [0, 1000], "early sleep woke a request early");
    equal(c.waits, [1000, 800, 600, 400, 200], "remaining wait not recomputed");
  });
  await test("403_original_envelope_and_queued_future_block", async () => {
    const c = fakeClock(), error = { isError: true, structuredContent: {
      error: "GitHub API error 403: private-body", error_data: { status: "403" } } };
    let calls = 0;
    const { p } = build({ call() { calls += 1; return error; } }, c);
    const first = outcome(p.request("call", {}, false));
    const queued = outcome(p.request("call", {}, true));
    const a = await first, b = await queued;
    ok(a.ok && a.value === error, "403 envelope replaced");
    ok(!b.ok && b.error.name === "GitHubPacingBlocked", "queued call escaped block");
    c.t += 3600000;
    const later = await outcome(p.request("call", {}, false));
    ok(!later.ok && later.error.name === "GitHubPacingBlocked", "automatic reset");
    ok(calls === 1 && p.metadata().rate_403_count === 1, "403 retry or wrong count");
    ok(p.metadata().suppressed_count === 2, "suppressed calls not counted");
  });
  await test("403_429_rejection_identity_and_no_retry", async () => {
    for (const status of [403, 429]) {
      const c = fakeClock(), error = Object.assign(new Error("rate"),
        { status, isError: false });
      let calls = 0;
      const { p } = build({ async call() { calls += 1; throw error; } }, c);
      const first = outcome(p.request("call", null, true));
      const next = outcome(p.request("call", null, false));
      const a = await first, b = await next;
      ok(!a.ok && a.error === error, "original rejection identity changed");
      ok(!b.ok && b.error.name === "GitHubPacingBlocked", "rate queue not blocked");
      ok(calls === 1 && p.metadata()[status === 403 ? "rate_403_count" :
        "rate_429_count"] === 1, "rate rejection repeated");
    }
  });
  await test("non_rate_errors_allow_closure_metadata", async () => {
    for (const throws of [false, true]) {
      const c = fakeClock(), seen = [];
      const error = throws ? Object.assign(new Error("server"), { status: 502 }) :
        { isError: true, structuredContent: { error_data: { status: "500" } } };
      const provider = { call(x) {
        seen.push([x, c.t]);
        if (x === "original") { if (throws) throw error; return error; }
        return "closure-saved";
      }};
      const { p } = build(provider, c);
      const original = await outcome(p.request("call", "original", true));
      ok(throws ? original.error === error : original.value === error,
         "non-rate result changed");
      ok(await p.request("call", "closure", true) === "closure-saved",
         "non-rate failure blocked closure metadata");
      equal(seen, [["original", 0], ["closure", 10000]], "non-rate retry or gap");
    }
  });
  await test("success_body_is_not_an_error_envelope", async () => {
    const bodies = [
      { isError: false,
        content: [{ type: "text", text: "GitHub API error 403: original source text" }],
        structuredContent: { content: '{"status":429}', payload: { status: 403 } } },
      { isError: false, structuredContent: { status: 403 } },
      { isError: false, structuredContent: { error: "GitHub API error 403: data" } },
      { isError: false, structuredContent: { message: "GitHub API error 429: data" } }
    ];
    for (const body of bodies) {
      const c = fakeClock(), starts = [];
      const { p } = build({ call() { starts.push(c.t); return body; } }, c);
      const returned = await Promise.all([
        p.request("call", null, false), p.request("call", null, false)]);
      ok(returned[0] === body, "successful MCP result identity changed");
      ok(returned[1] === body, "successful data blocked the queued call");
      equal(starts, [0, 1000], "queued successful call missing or early");
      ok(p.metadata().rate_403_count === 0 && p.metadata().rate_429_count === 0,
         "successful structuredContent was treated as a provider error");
    }
  });
  await test("create_onSeal_journal_get_uses_single_tool_lock", async () => {
    const c = fakeClock(), events = [];
    const provider = {
      create(x) { events.push([x.kind, x.id, c.t]); return { id: x.id }; },
      fetch(x) { events.push(["GET", x.id, c.t]); return { raw: x.id }; }
    };
    const { p } = build(provider, c);
    async function onSeal(pin) {
      await p.request("create", { kind: "JOURNAL", id: pin.id }, true);
    }
    async function preserve(id) {
      const pin = await p.request("create", { kind: "CREATE", id }, true);
      await onSeal(pin);
      return p.request("fetch", pin, false);
    }
    const returned = await bounded(Promise.all([preserve("a"), preserve("b")]));
    equal(events, [["CREATE", "a", 0], ["CREATE", "b", 10000],
      ["JOURNAL", "a", 20000], ["JOURNAL", "b", 30000],
      ["GET", "a", 31000], ["GET", "b", 32000]], "nested caller ordering");
    equal(returned, [{ raw: "a" }, { raw: "b" }], "nested caller did not complete");
    ok(p.metadata().provider_start_count === 6, "outer chain dispatched as one tool");
  });
  await test("metadata_only_and_sink_failure_keeps_result", async () => {
    const c = fakeClock(), snapshots = [], secret = { raw: "SECRET_RESPONSE" };
    let sinkCalls = 0;
    const { p } = build({ call() { return secret; } }, c, s => {
      sinkCalls += 1;
      if (sinkCalls === 2) throw new Error("local metadata sink");
      snapshots.push(s);
    });
    ok(await p.request("call", { raw: "SECRET_ARGUMENT" }, true) === secret,
       "metadata sink changed provider result");
    ok(p.metadata().metadata_failure_count === 1, "sink error was hidden");
    ok(snapshots.every(s => Object.isFrozen(s) &&
       Object.values(s).every(v => v === null || typeof v === "number")),
       "persisted non-count/timestamp metadata");
    ok(!JSON.stringify(snapshots).includes("SECRET"), "persisted raw evidence");
  });
  await test("sleep_failure_no_dispatch_no_retry_closure_allowed", async () => {
    const c = fakeClock(), events = [], error = new Error("fake sleep failure");
    const { p } = build({ call(x) { events.push(x); return x; } }, c);
    await p.request("call", "first", false);
    c.sleep = async () => { throw error; };
    const failed = await outcome(p.request("call", "must-not-run", false));
    ok(!failed.ok && failed.error === error, "sleep rejection changed");
    c.t = 2000;
    ok(await p.request("call", "closure", true) === "closure", "closure blocked");
    equal(events, ["first", "closure"], "failed wait dispatched or retried");
    ok(p.metadata().local_rejected_count === 1, "local rejection count");
  });
  return { schema: "github-request-pacer.fake-clock-tests.v1", status: "PASS",
    tests: results.length, assertions, results, real_provider_calls: 0,
    original_entry_calls: 0, GitHub_API_calls: 0, ref_writes: 0 };
}
