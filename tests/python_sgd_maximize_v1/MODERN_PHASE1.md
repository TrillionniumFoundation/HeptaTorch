# Advertised-runtime SGD integration: phase 1

This qualification runs the modern public SGD frontend against the canonical
phase-1 HIA image:

```text
c22c747bb74a1b13c10c42a3715e83ab57e3673e97a91c8befa24f8e41279934
```

The image advertises capability word `2003`. The exact tested frontend is
the 17-module snapshot in `evidence/modern-client-v4`; its manifest and every
module are retained in the execution archive. The later shared frontend and
`modern-client-v5` add selection, expansion and partition-group dispatch.
Those additions are outside this phase-1 result.

## Results and scope

| Matrix | Result | Complete successful-run native frames |
| --- | ---: | ---: |
| Independent exact-byte F32/F64 SGD differential | 266/266 | 31,376 |
| Native rejection, strided lifetime and concurrency controls | 20/20 | 1,051 |
| Original optimizer regressions with explicit successors | 25/25 | 807 |
| Owned gradient-reference and closure lifecycle | 12/12 | 1,046 |
| Capability, namespace and public integration controls | 24/24 | 458 |
| Total | 347/347 | 34,738 |

The numerical matrix covers minimization and maximization, signed zeros,
NaN signs and payloads, finite random bit patterns, mixed parameter groups,
gradient aliases and graphs, exact binary64 learning rates, large strided
leaf views, state configuration and transaction rollback. No tensor
arithmetic runs in Python. Every traced process exits with clean EOF and
zero exit status, with complete frame accounting and unchanged executable,
runner and client identities.

The restored independent Torch `2.15.0+cpu` wheel has SHA-256
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
The reference uses the recorded wheel build commit and AVX2 dispatch. Its
266 case plans and every semantic observation are exactly equal to the
initial archived reference. The runner fingerprint changes to recognize
the canonical scalar64 opcode during deliberate fault injection; no
original numerical expectation was replaced. See
`evidence/reference-repeat-v2.json`.

## Capability and ownership behavior

Discovery sends the read-only `(61000, 1)` packet directly through the
transport, including when Python is inside `no_grad`. It does not send a
gradient-mode command before determining whether that namespace exists.
The result is cached, and callers receive independent dictionaries. Native
status 4 records an unadvertised legacy profile with unknown feature values;
other discovery errors propagate without being cached as support.

Public `maximize=True` requires explicitly advertised owned gradient results
and the appropriate arithmetic capability: `f32_sgd_fused` for F32 or
`f64_sgd_scalar64` for F64. Invalid or missing capabilities reject all
parameter groups before querying a gradient or mutating native state.
F32 minimization retains its existing command-9 admission.

Advertised F64 scalar64 SGD uses command `61130`. Peer command `60130`
continues to control native gradient mode. Only the two exact, recorded
legacy scalar64 image identities may select the old scalar64 `60130`
entry; other unadvertised images cannot guess its meaning. The legacy
identity-mapping checks do not execute or qualify the older runtime.

On a uniform-owned runtime, every raw gradient query acquires a reference.
Successful optimizer updates release those query references in their
mutation frame. Rejected frames roll those releases back, so the client
releases the outstanding leases before returning the error. The lifetime
controls prove that released gradient handles become invalid, including
after preflight failure, native rollback and repeated cached getters.

The 24 integration controls also exercise mixed F32/F64 preflight,
nondefault memory-format rejection on a simulated unsupported profile,
preservation of the original default memory commands, modern channels-last
layout, F32 `no_grad` restoration after a real native rejection, closures
that enable gradient recording inside an outer `no_grad`, exact native
status-12/status-13 error mappings, and a warning callback that waits for a
thread using the same session. The warning runs outside both protected
locks and fires once.

Some controls deliberately replace only cached capability metadata or a
discovery response. They are labeled in their reports. All tensor work
still executes in the selected real native process; these fault controls
do not establish numerical support or reference semantics on an older
physical runtime.

## Explicit original-regression successor

The initial original-regression attempt passed 24 of 25 cases. Its atomicity
fixture required the exact frame `[update, update]`, which predates owned
gradient-query results. The modern valid frame contains two additional
reference releases. The complete failed attempt and its unchanged old
runner remain in the archive.

The declared fourth successor requires exactly two original parameter
updates followed by exactly two releases of their acquired gradient
handles. It substitutes an invalid handle into the second update, verifies
that the first update and every version roll back, requires one exact
cleanup frame without an update retry, preserves both gradient bindings,
and confirms recovery in the same session. This yields 25/25 with 21
original cases unchanged and four explicitly mapped cases. The initial
arithmetic archive still records its original 22 unchanged cases and three
successors.

## F64 gradient-mode hold remains open

The phase-1 image implements the native mode-control protocol, but F64
multiplication inside `no_grad` still returns a tracked nonleaf. The same
operation in the pinned Torch reference returns an untracked leaf. F32
matches in the retained comparison. This is a real native semantic gap and
is excluded from the SGD qualification; the `native_grad_mode` protocol
feature is not a claim of complete dtype coverage.

The native and independent reference observations, exact probe source and
native wire trace are retained, with a visible open-hold record in
`evidence/joint-phase1-f64-no-grad-hold.json`. General F64 `no_grad`, new
selection/group paths, the full optimizer contract and the full PyTorch
rewrite remain unqualified by this stage.

## Evidence and replay

`evidence/joint-phase1-records.json` pins the complete archive, counts and
scope. `evidence/joint-phase1-execution-records.tar.gz` contains all numerical
observations, raw requests and responses, transport records, exact client
modules, exact runners and their support files, the independent reference,
oracle installation records, the failed obsolete fixture attempt, and the
F64 gradient-mode hold. Every member was read back and verified by byte
length and SHA-256 before publication. Adjacent JSON files expose concise
reports and the hashes of their complete archived reports.

Materialize an isolated replay tree with its original runners, support,
17-module client and complete independent oracle before running a fresh
phase-1 matrix:

```bash
python3 -I -S -B tests/python_sgd_maximize_v1/prepare_phase1_replay.py \
  --output /absolute/path/to/new-phase1-replay
```

Use the normal matrix commands from `README.md` inside that replay tree,
with its `reference/reference.json`, `bindings/python` and the exact phase-1
image. The added gate runner uses:

```bash
python3 -I -S -B tests/python_sgd_maximize_v1/gates.py \
  --binary /absolute/path/to/phase1-heptatorch \
  --expected-sha256 c22c747bb74a1b13c10c42a3715e83ab57e3673e97a91c8befa24f8e41279934 \
  --expected-feature-bits 2003 \
  --bindings /absolute/path/to/modern-client-v4 \
  --output /absolute/path/to/new-gate-results
```

All output directories must be new. Later source changes require their own
frozen client and fresh qualification; these results do not transfer merely
because a new image advertises the same features.
