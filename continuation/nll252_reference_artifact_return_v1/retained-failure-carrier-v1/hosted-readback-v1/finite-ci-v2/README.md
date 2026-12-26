# Retained carrier HOSTED: twelve pure JavaScript fixtures, v2 CI SOURCE

This is an inactive CI candidate. It is bound exclusively to the corrected finite-tests-v2 package. The author has not invoked its fixture, Node runner, Python preflight, workflow, producer, HOSTED reader or any actual entry.

## Observed failure and correction

The original 348f fixture failed during test10 in a separately recorded root-hosted V8 call. The strict decoder rejected a forged __exact_decimal_integer__ key in a sample that the fixture had expected to accept. The complete returned exception is pinned by 9a7e9bb544734d36065b015451d37fc07bb9e054; its CLOSED closure is c9c6ca908ed8b2f89a9583101bd9cca04ecb5bc4. That call produced no result object, method list or test count. No earlier-case PASS count is inferred, and the old invocation is never replayed.

The v2 fixture changes one complete literal region: valid negative-zero and unsafe-integer literals remain a positive case; the forged reserved marker object is an explicit rejection case. The strict decoder, production reader, producer and old fixture stay unchanged. The other eleven case bodies and all twelve method names remain byte-identical.

## Fixed runtime and workflow

- Canonical candidate: .github/workflows/hia-nll252-retained-hosted-finite.yml. Root owns activation and the current branch/ref lease.
- Workflow: HIA NLL252 retained carrier HOSTED finite tests; job: retained-hosted-finite.
- Runtime: eleven complete files, 399032 bytes. Nine fixture SOURCE inputs total363626 bytes; the corrected fixture is30532 bytes and its input4874 bytes.
- Runtime inventory is one Python SOURCE file and four JavaScript SOURCE files. These are inventory counts, not claims that the production Python file or HOSTED factory executes.
- Checkout selects thirteen paths: the eleven runtime files, fixed roster, and canonical workflow. The roster is separately hash-verified.
- Checkout uses the unchanged action commit d234913e924b03b670ac6a65944fa780b9fd59b5, exact github.sha, fetch-depth1, and persist-credentials false.
- Push and job guards restrict the continuation branch. Concurrency includes ref and commit and does not cancel earlier work. Permissions are contents:read.

## Commands and limits

| Step | Work limit | Cleanup grace |
| --- | ---: | ---: |
| CPython3.12 isolated SOURCE preflight |30s|5s|
| Whole Node version observation |5s|2s|
| Twelve pure JavaScript fixtures |120s|10s|

The job bound remains six minutes. The command limits and grace sum to172 seconds; checkout/scheduler overhead and actual runtime fit have not been measured.

The Python preflight preserves the parent's complete physical verifier: canonical repository paths, regular singly-linked files, O_NOFOLLOW, unchanged inode/device/size/nanosecond stamps across open/read/close, full UTF8 round trip, and complete Git SHA1/byte/SHA256 identities. It then binds the exact v2 roster and399032-byte inventory.

The complete Node runner is embedded in the workflow, so it does not add a twelfth runtime file. It imports only literal node:fs, node:path and node:crypto built-ins. It independently re-reads the roster and all eleven whole files under the same physical/hash rules, then constructs the exact fixed fixture function. Only H identity primitives, the full pinned input string, and the exact nine complete SOURCE strings are passed to the fixture. No IO or network capability is passed. NODE_OPTIONS and NODE_PATH are unset.

## Original output and failure handling

Preflight emits its complete eleven-field JSON result. Node version output is retained whole. When the fixture returns, the runner emits the entire twenty-two-field JSON value before accepting it, followed by every whole method row under RETAINED_HOSTED_FINITE_METHOD. The runner requires the exact twelve ordered method names, complete PASS rows, zero failure/error/skip/expected-failure/unexpected-success counters, the full SOURCE inventory, and all no-production/no-native boundaries.

If the fixture throws before returning, the complete available exception stack is written to stderr and the process exits1. It does not fabricate a result or partial PASS rows. Bash fail-fast and timeout exit statuses remain unmasked; there are no output filters, success overrides, artifact downloads/uploads or production tokens.

## Complete derivation and review

complete-source-derivation.json contains the parent's full9781-byte workflow, this candidate's complete bytes, all nine unique literal changes with full inverses, the entire embedded Node runner, protected preflight source, runtime pins, exact output contracts and author checks. The standalone embedded-runner identity is a logical source-region identity, not a separately created Git blob.

Root and a new independent reviewer must inspect the exact v2 fixture and CI source before canonical activation. The earlier HOSTED SOURCE peer does not qualify this correction or this CI. A later actual GitHub run must obtain its own genuine target and exact registration; no target or log/entry reservation is created by this package.

All old actual calls remain CLOSED. No storage, native, numerical or full PyTorch acceptance is granted by this SOURCE candidate.
