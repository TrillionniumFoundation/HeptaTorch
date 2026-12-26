function createGitHubRequestPacer(options) {
  "use strict";
  const { provider, now, sleep, persistMetadata } = options;
  if (!provider || typeof now !== "function" || typeof sleep !== "function" ||
      typeof persistMetadata !== "function") {
    throw new TypeError("Explicit provider, clock, sleep and metadata sink required");
  }
  const START_GAP_MS = 1000, MUTATION_GAP_MS = 10000, MAX_SLEEP_MS = 45000;
  const m = {
    submitted_count: 0, provider_start_count: 0, mutation_start_count: 0,
    provider_resolved_count: 0, provider_rejected_count: 0,
    local_rejected_count: 0, suppressed_count: 0,
    rate_403_count: 0, rate_429_count: 0, metadata_failure_count: 0,
    last_request_start_ms: null, last_mutation_start_ms: null,
    blocked_request_start_ms: null
  };
  let tail = Promise.resolve();
  const metadata = () => Object.freeze({ ...m });
  function publish() {
    // Synchronous local metadata sink only; never enqueue provider calls here.
    try { persistMetadata(metadata()); }
    catch (_) { m.metadata_failure_count += 1; }
  }
  function clock() {
    const t = now();
    if (!Number.isFinite(t) || t < 0) throw new RangeError("Invalid clock");
    return t;
  }
  function own(v, key) {
    if (!v || (typeof v !== "object" && typeof v !== "function")) return undefined;
    const d = Object.getOwnPropertyDescriptor(v, key);
    return d && Object.prototype.hasOwnProperty.call(d, "value") ? d.value : undefined;
  }
  function rateCode(v, rejected) {
    const code = x => x === 403 || x === "403" ? 403 :
                      x === 429 || x === "429" ? 429 : 0;
    const messageCode = x => {
      const hit = typeof x === "string" && /^GitHub API error (403|429)(?=:|\s|$)/.exec(x);
      return hit ? Number(hit[1]) : 0;
    };
    function envelope(e) {
      if (!e || typeof e !== "object") return 0;
      for (const key of ["status", "statusCode", "http_status"]) {
        const n = code(own(e, key)); if (n) return n;
      }
      const data = own(e, "error_data");
      const n = code(own(data, "status")) || messageCode(own(e, "error")) ||
                messageCode(own(e, "message"));
      if (n) return n;
      const response = own(e, "response");
      if (own(e, "isError") === true || typeof own(e, "message") === "string") {
        return code(own(response, "status"));
      }
      return 0;
    }
    try {
      if (!rejected && own(v, "isError") === false) return 0;
      let n = envelope(v) || envelope(own(v, "structuredContent")) || messageCode(v);
      if (n) return n;
      const content = own(v, "content");
      if (own(v, "isError") === true && Array.isArray(content)) {
        for (const part of content) {
          if (own(part, "type") === "text") {
            n = messageCode(own(part, "text")); if (n) return n;
          }
        }
      }
      return 0;
    } catch (_) {
      return 0; // Inspection must not replace the original provider result.
    }
  }
  const blocked = () => m.rate_403_count + m.rate_429_count > 0;
  function markRate(v, rejected) {
    const n = rateCode(v, rejected);
    if (n) {
      m[n === 403 ? "rate_403_count" : "rate_429_count"] += 1;
      m.blocked_request_start_ms = m.last_request_start_ms;
    }
  }
  function blockedError() {
    const e = new Error("GitHub provider blocked; explicit root review required");
    e.name = "GitHubPacingBlocked";
    return e;
  }
  async function perform(fn, args, mutation) {
    if (blocked()) {
      m.suppressed_count += 1; publish(); throw blockedError();
    }
    let dispatched = false;
    try {
      let started;
      for (;;) {
        const t = clock();
        const due = Math.max(
          m.last_request_start_ms === null ? t : m.last_request_start_ms + START_GAP_MS,
          mutation && m.last_mutation_start_ms !== null ?
            m.last_mutation_start_ms + MUTATION_GAP_MS : t
        );
        if (t >= due) { started = t; break; }
        await sleep(Math.min(MAX_SLEEP_MS, Math.ceil(due - t)));
      }
      m.last_request_start_ms = started;
      m.provider_start_count += 1;
      if (mutation) {
        m.last_mutation_start_ms = started;
        m.mutation_start_count += 1;
      }
      dispatched = true;
      // This is one raw tool call, never an outer CREATE/journal/GET chain.
      // No callback or await between the final clock sample and dispatch.
      const returned = Reflect.apply(fn, provider, [args]);
      publish();
      const result = await returned;
      m.provider_resolved_count += 1;
      markRate(result, false); publish();
      return result;
    } catch (error) {
      if (dispatched) {
        m.provider_rejected_count += 1; markRate(error, true);
      } else {
        m.local_rejected_count += 1;
      }
      publish();
      throw error;
    }
  }
  function request(name, args, mutation) {
    if (typeof name !== "string" || typeof mutation !== "boolean") {
      throw new TypeError("Exact method name and explicit mutation boolean required");
    }
    const fn = provider[name];
    if (typeof fn !== "function") throw new TypeError("Unknown provider method");
    m.submitted_count += 1; publish();
    const result = tail.then(() => perform(fn, args, mutation));
    // The queue tail retains no provider response or rejection body.
    tail = result.then(() => undefined, () => undefined);
    return result;
  }
  publish();
  return Object.freeze({ request, metadata });
}
