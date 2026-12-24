# SOURCE33 r45 geometry: bounded dtype rejection

This is an executable source repair and cold-build candidate. Actual CPython execution, HIA compilation, and the four original SOURCE33 regression entries remain pending. Nothing in this package transfers the old executable's qualification.

## Exact observed problem

The original SOURCE33 report records four failed entries. Its graph proof reaches `f64leafview_plain_state_v1`, which calls `r45_f64leafview_geometry`; the unchanged original bounded GuardVM rejects that unadmitted call. Reading the complete current HIA body establishes why a guessed zero delegate would be unsound: the function computes whether dtype equals 4, but continues into the Owner path before using that condition. On a concrete descriptor accepted by the complete current structural predicate, this path reaches `to_view_base_node`, then `terror`, then the attempted `putw(state, 0, 9)`.

The counterexample is a source-level structural witness. It does not claim that the public native View constructor can create that descriptor. The original GuardVM refuses exactly at the state writer; this package never executes the writer or a tensor kernel.

## Minimal HIA change

The complete before and after bodies are retained. One complete prefix replacement adds a comparison and a branch. After the original structural predicate succeeds, dtype 0 through 3 takes the existing zero-return block before the first Owner-field read. Dtype 4 through UINT64_MAX follows the complete original tail unchanged. This is not a claim that every non-F64 dtype now returns early.

The five live prefix values have fresh names and are passed to the new block through five explicit parameters. The original tail uses its original names and bytes. All 53 block-parameter and SSA-definition names are globally unique. The change adds one block and two instructions, adds no function or call, and preserves all ABI signatures and ordered call sites. The source-wide expectations remain 4211 functions, 52 units, and 22154 external calls.

Only the aggregate, `scan3920v1_01`, and manifest change in the complete 70-file source tree. The 14 client files stay byte-identical. The old native-image expectation and changed-unit object expectation are removed from the candidate manifest and explicitly retained as historical information. The new image is accepted only through actual cold builds and complete readback.

## Executable proof boundary

`apply_repair.py` reads and validates all source70/client14 bytes and nine-field physical facts using the original complete custody helpers. It retains the fixed builder and its 14 limits. It also loads the exact original `command_routes.py` parser and requires its complete 4211 function bodies to equal the fixed builder's parse.

`geometry_proof.py` then loads the whole unchanged original `bounded_guard.py`. The main proof uses that original GuardVM for four complete symbolic partitions: both structural return outcomes, and rank intervals 0–4 and 5–UINT64_MAX, with dtype interval 0–3. It adds 32 concrete boundary witnesses. The complete read-only structural closure is checked against 21 fixed whole-function identities; its actual return sites establish the zero-or-one result partition. Structural traps or failure to terminate are not replaced with successful results.

The symbolic node covers the complete uint64 interval through the unchanged original `G.Symbol` defaults. No global 65535 bound is assumed for a current runtime state; the zero-or-one structural return partition remains conditional on a normal return.

For dtype 4–UINT64_MAX, the original GuardVM proves the inserted comparison false over the entire interval, and the complete original tail and explicit incoming-value correspondence are checked byte-for-byte.

The concrete precondition witness needs unsigned division and remainder used by the complete actual structural predicate. A separately named, fully derived G variant adds only exact concrete u64 division/remainder with a nonzero denominator. That variant is used only to establish this concrete precondition. The primary interval proof and the attempted-writer refusal use unchanged original G. Every derived byte and its full reverse literal are included in the actual proof report.

Ten refusal controls check missing and changed actual bodies, the unrepaired function, changed branches, late descriptor reads after a bypassed dtype boundary, a real writer inserted into the read-only closure, a writer declared as a reader, unresolved comparisons, and a changed original G. The two bypass controls expect the actual first failure: the strict reader rejects descriptor offset 64 before execution can reach Owner.

## Commands and output

Run after the fixed current r46 recovery has produced the complete `source70`, `hardsigmoid-client14`, and toolchain:

```sh
python3.12 -I -B -S continuation/source33_r45_geometry_postcondition_v1/apply_repair.py \
  --repository "$REPOSITORY" \
  --input "$REPOSITORY/continuation/source33_r45_geometry_postcondition_v1/input.json" \
  --input-sha256 6ff10106d1ba41988d5c81e4369823daf83f036f1cb40301ede7d05ea737640f \
  --source "$RESTORE/source70" \
  --client "$RESTORE/hardsigmoid-client14" \
  --output "$REPAIR"
```

All roots are absolute; `REPAIR` is a fresh external directory. The output is `candidate/`, `client14/`, and complete `REPORT.json`. The success status is `PASS_COMPLETE_SOURCE70_R45_GEOMETRY_AND_ORIGINAL_G_ONLY`.

The independent cold runner is `native-workflow-v1/qualify_two_cold.py`, fixed in the input as `programs.regression`. Its CLI is:

```sh
python3.12 -I -B -S continuation/source33_r45_geometry_postcondition_v1/native-workflow-v1/qualify_two_cold.py run \
  --repository "$REPOSITORY" \
  --input "$REPOSITORY/continuation/source33_r45_geometry_postcondition_v1/input.json" \
  --input-sha256 6ff10106d1ba41988d5c81e4369823daf83f036f1cb40301ede7d05ea737640f \
  --repair "$REPAIR" \
  --compiler "$RESTORE/toolchain/stack-module-compiler" \
  --linker "$RESTORE/toolchain/stack-linker-session" \
  --output "$COLD"
```

It reruns the complete candidate/source proof, uses two fresh cold directories, keeps the original 330-second child supervision, checks 53 compiler/linker processes per cold and all 14 limits, and reads all 56 products. The 51 unchanged objects keep their original identities; the complete products from both builds must agree. It does not require or reuse the old 4f3598 image identity.

## Explicit remaining gate

The current SOURCE33 `lemmas.py` (9525 bytes, SHA256 33dbbd8255d8d7a5fc71a9f536238ae819282cc44fd6ec313b93af19aa86d092) and `api.py` (12494 bytes, SHA256 300d6d2333e4c20b8f2dbff7262cd83a6a4ac2708e544554672dcc9510ac165d) have not been recovered. The older 9056-byte lemma module supplies only the fully retained read-only checker, explicitly identified as ancestry. It does not stand in for either missing current module. The four original SOURCE33 entries therefore remain pending, independently of this repair's own actual source proof and cold-build results.

The original author validation is retained as history: 103 hosted JavaScript assertions over complete literals, whole-unit inverses, SSA scopes, and dependencies. Root then checked the exact one-literal node-domain correction in both directions, independently matched its whole-file identity, inspected the original symbolic defaults, and propagated the complete dependency pins. Actual CPython and native results must come from the workflow.
