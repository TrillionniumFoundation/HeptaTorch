# Tensor.sqrt component: focused independent source review

This package reviews the three unchanged sqrt component candidates in author Ready f3d2db49458ad10b65181d343661ef8daef76123 against the actual Square parent 60f9b939a655307a00fe84bac2ac17e4fd583602. No confirmed component source blocker was found in the reviewed scope. This result is SOURCE-only; it does not admit a native image, execute Torch, qualify runtime ownership, or cover the later full consumer integration.

## What was checked

The full candidate API, profile, fixture, parent versions, baseline fixture, additions, complete composition, and complete selected HIA source cut were read. The composition's eight exact edits were applied forward and reversed to the complete original texts. The 79 original direct class methods are unchanged; Tensor.sqrt and Runtime._sqrt bring the count to 81. NativeError contributes one method, Tensor grows from 35 to 36, and Runtime from 43 to 44. The nested _decode.pairs function is separate. These are source parsing checks; CPython AST execution was not performed.

The 72 prior case objects and original eight baseline cases remain intact. The component adds eight cases, 91 actions, 46 captures, and 15 explicit grad actions. The full candidate has 80 cases, 1,036 actions, 558 captures, 191 grad actions, 83 same-gradient actions, and 91 backward actions. The capture total consists of 556 case captures and two inherited lifecycle captures. All eight native refusal cases remain unchanged; three host refusal cases are appended. Numeric negative-zero tokens are counted lexically: 102 original plus 12 appended equals 114; quoted strings are excluded.

## Native route and numerical order

The checked dispatcher sends public request 3, operation 11 through the existing unary chain to the F32 sqrtf implementation for the admitted rank-0 through rank-4 domain. The Python method only requests that operation, adopts the returned handle, and uses the existing metadata/error cleanup path. It adds no Python numerical or gradient implementation and does not widen the matmul or retain-grad provenance domain.

The kind-11 autograd record retains its graph parent and saves the rounded forward output's storage and version at descriptor offset 296. The checked backward body reads that output word, computes mulf(0x40000000, output), and then divf(upstream, denominator), before original gradient accumulation. It does not recompute sqrt(input), exchange the two divisions, or replace this order with a reciprocal identity.

The forward source returns the original signed-zero word before its negative-input check, handles NaNs and infinities in explicit branches, and uses the original integer-root and packf machinery for finite positive inputs. Those branches were read as source. Runtime/Torch agreement for nonfinite values, and backward at zero input, remain unqualified by this component peer.

## Saved state and handle lifetime

The complete original Saved version and freed predicates, descriptor release order, and first-write gradient word path were checked. The canonical getter is preserved for kind 11: the selected matmul getter requires kind 25, so the new method does not introduce a repeated-getter acquire/drop balance. Public wrapper removal and retained graph/Saved references remain distinct.

The appended chained fixture computes x -> y.sqrt -> z.sqrt -> sum and removes the public y wrapper before backward. Source review checks the recorded retention/release paths and the fixture's expected words. It does not claim that a native GC or private-memory observation was executed. The original gradient-adoption path copies or adopts first incoming words without an invented initial +0 addition, while the existing merge path keeps its original signed-zero-aware addition.

## Evidence and limits

There are 996 core source checks, 476 route/Saved checks, and 504 focused fixture-word checks: 1,976 substantive checks in total. All 279 selected complete body identities were checked. Seventeen complete original modules totaling 3,502,639 bytes independently bind 115 selected function bodies at their recorded byte offsets. The route review checks 111 direct call edges and six additional complete lifetime bodies. This does not claim independent reading of all 42 author modules or a full transitive call-closure proof.

The eight new fixture cases were independently checked with a small data-only exact-rational binary32 nearest-even model and a rational-midpoint sqrt model. Twenty-nine complete backward element traces are saved. This is a finite expected-word consistency check, not HIA/Python/Torch execution or an Owner qualification. The previous 72 cases were preserved rather than rerun.

The fresh replay reads 44 complete immutable source/evidence objects totaling 7,646,759 bytes and passes 116 identity/replay checks. All three generated review results are captured in full before comparison and match their frozen expected texts exactly. The final 478,149-byte result has SHA256 6368afc58c743d5178c1faaba2b34ca6b7b6e399852ddbb36e042405d618a8d4 and Git blob 29057a0c8511f456eee831599c67416cf9f2c269.

## Preserved reviewer mistakes

Two independent reviewer drafts rejected source metadata incorrectly. The word checker first required concrete strides for an empty fixture that deliberately has expected strides null. The profile projector first omitted three legitimate sqrt metadata additions. Complete original failure records, complete before/after reviewer texts, and exact inverses are retained in history/. Production was unchanged. Neither first draft returned a complete result; a later successful result is not represented as that failed invocation's output.

## Replay

Read input.json, replay.js, the three helper files, and all pinned objects through a read-only raw-string callback. For the source-cut and composition aggregates, use the manifests' two ordered pieces; do not substitute a whole-object fetch. The replay implements the reconstruction and checks contiguous offsets, complete SHA256, and complete Git blob identities.

```javascript
const U = new Function(identityRaw)();
const T = new Function('return (' + utf8Raw + ');')()();
const G = new Function('return (' + gitRaw + ');')()(T);
const replay = new Function('return (' + replayRaw + ');')()(U, T, G);
const result = await replay(JSON.parse(inputRaw), readBlobRawString,
  (stage, completeRaw) => { captures.set(stage, completeRaw); });
const raw = JSON.stringify(result, null, 2) + '\n';
```

The capture callback is synchronous and returns undefined. Retain each complete capture before checking equality. The read roster is allocated before asynchronous reads; the checks are appended in fixed request order after each settled batch. The final output must equal fresh-result.json byte for byte. No actual receiver, START, job-log API, archive payload, ZIP decoder, native process, Torch process, or ref writer is called.

## Publication

All package files are immutable evidence. Ready.json and the body roster identify the complete handoff and its source scope. Root remains the only publisher of branch refs. The original author package and its pending independent-peer field are not rewritten.
